class_name LaboratoryVehicle
extends RigidBody3D
## Four single-ray contacts, rigid mast and locked passenger proxies.
## Hybrid Yaris and round pirate rig visuals; rigid aggregate, no ESC or elastic mast.

const YARIS_SCENE = preload("res://godot/scenes/yaris_game_visual.tscn")

const PIRATE_RIG_SCENE = preload("res://art/rig/pirate/pirate_mast_coffa.glb")

const BERNIE_MODEL = preload("res://godot/assets/characters/bernie.glb")
const BIANCA_MODEL = preload("res://godot/assets/characters/bianca.glb")

const Powertrain = preload("res://godot/scripts/yaris_powertrain.gd")

var performance: Dictionary
var stock_reference := false
var wheel_collision_mask := 1
var support_normal := Vector3.UP
var support_velocity_sum := Vector3.ZERO
var reset_transform := Transform3D(Basis.IDENTITY, Vector3(0, 0.2, 8))
var config: Dictionary
var configuration_override: Dictionary = {}
var telemetry_enabled := true
var properties: Dictionary
var throttle := 0.0
var braking := 0.0
var steering_target := 0.0
var steering := 0.0
var wheel_loads := PackedFloat32Array([0.0, 0.0, 0.0, 0.0])
var wheel_lengths := PackedFloat32Array([0.31, 0.31, 0.31, 0.31])
var wheel_anchors: Array[Vector3] = []
var wheels: Array[Node3D] = []
var yaris_visual: YarisVisual
var diagnostic_contact_count := 0
var wheel_grip_usage := PackedFloat32Array([0.0, 0.0, 0.0, 0.0])
var reset_requested := false
var invalidated := false
var telemetry: FileAccess
var elapsed := 0.0
var sample_clock := 0.0
var physics_frames := 0
var driver: PhysicsOccupant
var lookout: PhysicsOccupant
var steering_wheel: Node3D
var driver_grips: Array[Node3D] = []
var pedal_pivots: Array[Node3D] = []
var lookout_grips: Array[Node3D] = []
var driver_acceleration := Vector3.UP * 9.81
var lookout_acceleration := Vector3.UP * 9.81
var previous_linear := Vector3.ZERO
var previous_angular := Vector3.ZERO
var motion_initialized := false


func _ready() -> void:
	config = JSON.parse_string(FileAccess.get_file_as_string("res://data/config/vehicle_lab.json"))
	if not configuration_override.is_empty():
		config = configuration_override.duplicate(true)
	performance = (
		JSON
		. parse_string(FileAccess.get_file_as_string("res://data/config/yaris_performance.json"))
		. model
	)
	config.aero.rolling_coefficient = performance.rolling_coefficient
	properties = MassProperties.calculate(config.components)
	mass = properties.mass
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = properties.com
	inertia = properties.diagonal
	linear_damp = 0.0
	angular_damp = 0.0
	linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	continuous_cd = true
	contact_monitor = true
	max_contacts_reported = 16
	var half_track := float(config.body.track_m) * 0.5
	var half_base := float(config.body.wheelbase_m) * 0.5
	var hardpoint := float(config.suspension.hardpoint_y_m)
	wheel_anchors = [
		Vector3(-half_track, hardpoint, -half_base),
		Vector3(half_track, hardpoint, -half_base),
		Vector3(-half_track, hardpoint, half_base),
		Vector3(half_track, hardpoint, half_base)
	]
	_build_proxies()
	# Single aggregate: proxy meshes have no separate rigid bodies or added mass.
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(1.68, 0.75, 3.8)
	shape.shape = box
	shape.position.y = 0.70
	add_child(shape)
	var mast_collision := CollisionShape3D.new()
	mast_collision.name = "MastCollision"
	var mast_shape := CylinderShape3D.new()
	mast_shape.radius = 0.1155
	mast_shape.height = 6.316865
	mast_collision.shape = mast_shape
	mast_collision.position.y = 3.391568
	add_child(mast_collision)
	var nest_collision := CollisionShape3D.new()
	nest_collision.name = "NestCollision"
	var nest_shape := CylinderShape3D.new()
	nest_shape.radius = 0.64
	nest_shape.height = 0.3
	nest_collision.shape = nest_shape
	nest_collision.position.y = 5.6
	add_child(nest_collision)
	if telemetry_enabled:
		_open_telemetry()
	print("LAB ONLY — mass/COM: ", mass, " kg / ", center_of_mass)
	print("Full design tensor: ", properties.tensor, "; Godot approximation: diagonal")


func _open_telemetry() -> void:
	if not DirAccess.dir_exists_absolute("user://telemetry"):
		DirAccess.make_dir_recursive_absolute("user://telemetry")
	var stamp := (
		"%d_%d_%d"
		% [int(Time.get_unix_time_from_system()), OS.get_process_id(), Time.get_ticks_usec()]
	)
	telemetry = FileAccess.open("user://telemetry/lab_" + stamp + ".csv", FileAccess.WRITE)
	if telemetry:
		telemetry.store_csv_line(
			PackedStringArray(
				[
					"time_s",
					"hz",
					"x_m",
					"y_m",
					"z_m",
					"speed_m_s",
					"up_dot",
					"FL_N",
					"FR_N",
					"RL_N",
					"RR_N",
					"reset_invalidated",
					"throttle",
					"braking",
					"steering_rad",
					"grip_FL",
					"grip_FR",
					"grip_RL",
					"grip_RR",
					"angular_speed_rad_s"
				]
			)
		)
	print("Telemetry folder: ", ProjectSettings.globalize_path("user://telemetry"))


func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	if reset_requested:
		state.transform = reset_transform
		state.linear_velocity = Vector3.ZERO
		state.angular_velocity = Vector3.ZERO
		steering = 0.0
		reset_requested = false
		invalidated = true
		motion_initialized = false
		driver.reset_motion()
		lookout.reset_motion()
		reset_physics_interpolation()
		return
	var dt := state.step
	elapsed += dt
	physics_frames += 1
	steering = move_toward(
		steering,
		steering_target * float(config.powertrain.steering_max_rad),
		float(config.powertrain.steering_rate_rad_s) * dt
	)
	var basis := state.transform.basis.orthonormalized()
	var up := basis.y
	_capture_support_motion(state, dt)
	var speed_forward := state.linear_velocity.dot(-basis.z)
	var drive_total := Powertrain.drive_force(speed_forward, throttle, performance)
	diagnostic_contact_count = 0
	support_normal = Vector3.ZERO
	support_velocity_sum = Vector3.ZERO
	for i in range(4):
		_solve_wheel(state, i, drive_total, up, basis)
	if diagnostic_contact_count:
		support_normal = support_normal.normalized()
	state.apply_central_force(Powertrain.drag(state.linear_velocity, performance, stock_reference))
	sample_clock += dt
	if sample_clock >= 0.05:
		sample_clock -= 0.05
		_sample(state)


func _solve_wheel(
	state: PhysicsDirectBodyState3D, index: int, drive: float, up: Vector3, basis: Basis
) -> void:
	var suspension: Dictionary = config.suspension
	var tire: Dictionary = config.tire
	var origin := state.transform * wheel_anchors[index]
	var ray_length := (
		float(suspension.rest_length_m) + float(suspension.droop_m) + float(tire.radius_m)
	)
	var query := PhysicsRayQueryParameters3D.create(origin, origin - up * ray_length)
	query.exclude = [get_rid()]
	query.collision_mask = wheel_collision_mask
	var hit := state.get_space_state().intersect_ray(query)
	wheel_loads[index] = 0.0
	wheel_grip_usage[index] = 0.0
	wheel_lengths[index] = float(suspension.rest_length_m) + float(suspension.droop_m)
	if hit.is_empty():
		return
	var normal: Vector3 = hit.normal
	if normal.dot(up) < 0.2:
		return  # Wall/overturned contact belongs to chassis collision solver.
	var point: Vector3 = hit.position
	var length := maxf(0.0, origin.distance_to(point) - float(tire.radius_m))
	wheel_lengths[index] = length
	var lever := point - state.transform.origin
	var point_velocity := (
		state.linear_velocity + state.angular_velocity.cross(lever - state.center_of_mass)
	)
	var compression := float(suspension.rest_length_m) - length
	var compression_speed := -point_velocity.dot(up)
	var load := WheelForces.spring(compression, compression_speed, suspension)
	if load <= 0.0:
		return
	wheel_loads[index] = load
	diagnostic_contact_count += 1
	support_normal += normal
	support_velocity_sum += point_velocity.slide(normal)
	state.apply_force(normal * load, lever)
	var forward := -basis.z
	if index < 2:
		forward = forward.rotated(up, -steering)
	forward = (forward - normal * forward.dot(normal)).normalized()
	var lateral := forward.cross(normal).normalized()
	var vx := point_velocity.dot(forward)
	var vy := point_velocity.dot(lateral)
	var regularization := float(tire.low_speed_regularization_m_s)
	var slip := atan2(vy, maxf(absf(vx), regularization))
	var lateral_force := -float(tire.corner_stiffness_n_rad) * slip
	# Local implicit damping at the contact point. Explicit low-speed corner stiffness
	# excites a yaw limit cycle at 60 Hz; include translation AND rotational mobility.
	# This tends to the original constitutive law as the timestep tends to zero.
	var angular_lever := (lever - state.center_of_mass).cross(lateral)
	var inverse_effective_mass := (
		state.inverse_mass + angular_lever.dot(state.inverse_inertia_tensor * angular_lever)
	)
	var corner_damping := float(tire.corner_stiffness_n_rad) / maxf(absf(vx), regularization)
	lateral_force /= 1.0 + state.step * corner_damping * inverse_effective_mass
	# Smooth regularization through zero; brake/rolling force oppose contact velocity.
	var longitudinal_force := drive * 0.5 if index < 2 else 0.0
	if absf(throttle) < 0.001 and braking < 0.001:
		longitudinal_force -= (
			float(performance.lift_off_force_n) * 0.25 * clampf(vx / 1.0, -1.0, 1.0)
		)
	longitudinal_force -= (
		Powertrain.brake_force(
			vx, state.total_gravity.dot(forward), mass, state.step, braking,
			float(config.powertrain.brake_force_total_n), longitudinal_force
		)
	)
	longitudinal_force -= (
		float(config.aero.rolling_coefficient) * load * clampf(vx / 0.5, -1.0, 1.0)
	)
	var forces := WheelForces.combined(longitudinal_force, lateral_force, load, float(tire.mu))
	wheel_grip_usage[index] = forces.length() / maxf(load * float(tire.mu), 0.001)
	state.apply_force(forward * forces.x + lateral * forces.y, lever)


func _process(delta: float) -> void:
	if is_instance_valid(yaris_visual):
		yaris_visual.update_running_gear(
			wheel_anchors, wheel_lengths, steering, linear_velocity.dot(-global_basis.z), delta
		)


func _sample(state: PhysicsDirectBodyState3D) -> void:
	if not telemetry:
		return
	var p := state.transform.origin
	telemetry.store_csv_line(
		PackedStringArray(
			[
				str(elapsed),
				str(1.0 / state.step),
				str(p.x),
				str(p.y),
				str(p.z),
				str(state.linear_velocity.length()),
				str(state.transform.basis.y.dot(Vector3.UP)),
				str(wheel_loads[0]),
				str(wheel_loads[1]),
				str(wheel_loads[2]),
				str(wheel_loads[3]),
				str(invalidated),
				str(throttle),
				str(braking),
				str(steering),
				str(wheel_grip_usage[0]),
				str(wheel_grip_usage[1]),
				str(wheel_grip_usage[2]),
				str(wheel_grip_usage[3]),
				str(state.angular_velocity.length())
			]
		)
	)
	if physics_frames % 120 == 0:
		telemetry.flush()


func _build_proxies() -> void:
	yaris_visual = YARIS_SCENE.instantiate() as YarisVisual
	add_child(yaris_visual)
	wheels.assign(yaris_visual.steer_nodes)
	var pirate_rig := PIRATE_RIG_SCENE.instantiate()
	pirate_rig.name = "PirateRig"
	add_child(pirate_rig)
	# Occupant mass remains in the aggregate; deformation rigs add no rigid bodies.
	driver = PhysicsOccupant.new()
	driver.name = "BernieDriver"
	driver.role = "driver"
	driver.position = Vector3(-0.3977, 0.49, -0.20)
	driver.driver_foot_offset = Vector3(0, 0.09, -0.21)
	driver.add_child(BERNIE_MODEL.instantiate())
	add_child(driver)
	lookout = PhysicsOccupant.new()
	lookout.name = "BiancaLookout"
	lookout.position = Vector3(0.22, 5.756, -0.23)
	lookout.add_child(BIANCA_MODEL.instantiate())
	add_child(lookout)
	_build_contact_supports()


func _box(size: Vector3, at: Vector3, color: Color) -> void:
	var mesh := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	mesh.mesh = box
	mesh.position = at
	mesh.material_override = _material(color)
	add_child(mesh)


func _material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.85
	return material


func _capture_support_motion(state: PhysicsDirectBodyState3D, dt: float) -> void:
	var acceleration := Vector3.ZERO
	var angular_acceleration := Vector3.ZERO
	if motion_initialized:
		acceleration = (state.linear_velocity - previous_linear) / dt
		angular_acceleration = (state.angular_velocity - previous_angular) / dt
	previous_linear = state.linear_velocity
	previous_angular = state.angular_velocity
	motion_initialized = true
	var basis := state.transform.basis.orthonormalized()
	var gravity := state.total_gravity
	var driver_offset: Vector3 = basis * (driver.position + Vector3(0, 0.35, 0) - properties.com)
	var lookout_offset: Vector3 = basis * (lookout.position + Vector3(0, 0.45, 0) - properties.com)
	driver_acceleration = point_specific_force(
		acceleration, angular_acceleration, state.angular_velocity, driver_offset, basis, gravity
	)
	lookout_acceleration = point_specific_force(
		acceleration, angular_acceleration, state.angular_velocity, lookout_offset, basis, gravity
	)


static func point_specific_force(
	acceleration: Vector3,
	alpha: Vector3,
	omega: Vector3,
	offset: Vector3,
	basis: Basis,
	gravity: Vector3
) -> Vector3:
	return (
		basis.inverse()
		* (acceleration + alpha.cross(offset) + omega.cross(omega.cross(offset)) - gravity)
	)


func _physics_process(delta: float) -> void:
	if driver == null:
		return
	steering_wheel.rotation.y = -steering * 0.50
	driver.pedal_inputs = Vector2(absf(throttle), braking)
	pedal_pivots[0].rotation.x = -0.12 * braking
	pedal_pivots[1].rotation.x = -0.12 * absf(throttle)
	var axis := driver.skeleton.global_basis.inverse() * steering_wheel.global_basis.y
	var turn := Basis(axis.normalized(), -steering * 0.50)
	driver.animate_support(
		delta, driver_acceleration, _contact_frames(driver, driver_grips, turn), steering
	)
	lookout.animate_support(
		delta, lookout_acceleration, _contact_frames(lookout, lookout_grips, Basis.IDENTITY), 0.0
	)


func _contact_frames(
	actor: PhysicsOccupant, nodes: Array[Node3D], hand_basis: Basis
) -> Array[Transform3D]:
	var frames: Array[Transform3D] = []
	for node in nodes:
		var frame := actor.skeleton.global_transform.affine_inverse() * node.global_transform
		frame.origin += hand_basis * Vector3(0, 0.040, 0)
		frame.basis = hand_basis
		frames.append(frame)
	return frames


func _build_contact_supports() -> void:
	var mount := Node3D.new()
	mount.name = "SteeringMount"
	mount.position = driver.position + Vector3(0, 0.36, -0.15)
	mount.basis = Basis(Quaternion(Vector3.UP, YarisVisual.STEERING_AXIS.normalized()))
	add_child(mount)
	steering_wheel = Node3D.new()
	steering_wheel.name = "SteeringWheel"
	mount.add_child(steering_wheel)
	# Compact steering extension: the original Toyota wheel remains visible.
	_rod(
		to_local(yaris_visual.steering_wheel.global_position), mount.position, 0.010
	)
	_rod(Vector3(-0.095, 0, 0), Vector3(0.095, 0, 0), 0.007, steering_wheel)
	for side in [-1, 1]:
		_rod(Vector3(side * 0.095, -0.015, 0), Vector3(side * 0.095, 0.015, 0), 0.013, steering_wheel)
	for side in [-1, 1]:
		var grip := Node3D.new()
		grip.position = Vector3(side * 0.095, 0, 0)
		steering_wheel.add_child(grip)
		driver_grips.append(grip)
		var pedal := Node3D.new()
		pedal.position = driver.position + driver.driver_foot_offset + Vector3(side * 0.082, 0, 0)
		add_child(pedal)
		pedal_pivots.append(pedal)
		var stock_pedal := yaris_visual.find_child("BrakePad" if side == -1 else "AcceleratorPad", true, false) as Node3D
		_rod(to_local(stock_pedal.global_position), pedal.position, 0.006)
		var pad := MeshInstance3D.new()
		var pad_mesh := BoxMesh.new()
		pad_mesh.size = Vector3(0.065, 0.025, 0.10)
		pad.mesh = pad_mesh
		pad.material_override = _material(Color("53595c"))
		pad.position = Vector3(0, -0.0105, -0.05)
		pedal.add_child(pad)
		var handhold := Node3D.new()
		handhold.position = lookout.position + Vector3(side * 0.11, 0.470, -0.10)
		add_child(handhold)
		lookout_grips.append(handhold)


func _rod(a: Vector3, b: Vector3, radius: float, parent: Node3D = null) -> void:
	var mesh := MeshInstance3D.new()
	var cylinder := CylinderMesh.new()
	cylinder.top_radius = radius
	cylinder.bottom_radius = radius
	cylinder.height = a.distance_to(b)
	mesh.mesh = cylinder
	mesh.material_override = _material(Color("53595c") if parent == null else Color("292c31"))
	mesh.position = (a + b) * 0.5
	mesh.quaternion = Quaternion(Vector3.UP, (b - a).normalized())
	if parent == null:
		add_child(mesh)
	else:
		parent.add_child(mesh)


func road_speed_m_s() -> float:
	if diagnostic_contact_count > 0:
		return support_velocity_sum.length() / diagnostic_contact_count
	return Powertrain.road_speed(linear_velocity, support_normal, diagnostic_contact_count)

