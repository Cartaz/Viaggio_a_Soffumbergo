class_name LabExercise
extends Node3D
## Shared real-physics exercises for interactive lab and acceptance runs.
## Geometry is synthetic. Tilted initial poses and the brake impulse are declared fixtures.

const NAMES := [
	"Guida libera",
	"Salita 8°",
	"Cerchio progressivo",
	"Frenata asciutto",
	"Frenata scivoloso",
	"Recupero da due ruote",
	"Ribaltamento per gravità",
	"Curva e recupero"
]
const DURATIONS := [0.0, 15.0, 38.0, 12.0, 12.0, 12.0, 12.0, 38.0]
const CIRCLE_CENTER := Vector3(32, 0, 0)
const CIRCLE_RADIUS := 20.0

var exercise := 0
var automatic := true
var record_telemetry := true
var vehicle: LaboratoryVehicle
var ticks := 0
var finished := false
var start_position := Vector3.ZERO
var brake_origin := Vector3.ZERO
var max_speed := 0.0
var max_rise := 0.0
var min_up := 1.0
var max_grip := 0.0
var max_two_wheel_seconds := 0.0
var two_wheel_seconds := 0.0
var lift_speed := -1.0
var tip_speed := -1.0
var brake_start_speed := 0.0
var stop_distance := -1.0
var radial_error_sum := 0.0
var radial_samples := 0
var initial_impulse_applied := false


func _ready() -> void:
	var ground := StaticBody3D.new()
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(400, 0.4, 400)
	collision.shape = shape
	collision.position.y = -0.2
	ground.add_child(collision)
	if exercise == 1:
		ground.rotation.x = deg_to_rad(8.0)
	var visual := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = shape.size
	visual.mesh = mesh
	visual.position = collision.position
	var material := StandardMaterial3D.new()
	material.albedo_color = Color("78916d") if exercise == 1 else Color("616c69")
	material.roughness = 1.0
	visual.material_override = material
	ground.add_child(visual)
	add_child(ground)
	vehicle = LaboratoryVehicle.new()
	vehicle.telemetry_enabled = record_telemetry
	vehicle.position = Vector3(0, 0.2, 8)
	if exercise == 1:
		vehicle.rotation.x = ground.rotation.x
		vehicle.position = ground.basis * Vector3(0, 0.2, 8)
	elif exercise in [2, 7]:
		vehicle.position = CIRCLE_CENTER + Vector3(-CIRCLE_RADIUS, 0.2, 0)
	elif exercise in [5, 6]:
		vehicle.rotation.z = deg_to_rad(20.0 if exercise == 5 else 45.0)
		vehicle.position.y = 0.76 * sin(absf(vehicle.rotation.z)) + 0.12
	if exercise == 4:
		var config: Dictionary = JSON.parse_string(
			FileAccess.get_file_as_string("res://data/config/vehicle_lab.json")
		)
		config.tire.mu = 0.25
		vehicle.configuration_override = config
	add_child(vehicle)
	start_position = vehicle.position
	brake_origin = vehicle.position
	# Controllers run after the body's physics callback, never from render updates.
	process_physics_priority = 10


func _physics_process(delta: float) -> void:
	if finished or not automatic or exercise == 0:
		return
	ticks += 1
	var seconds := float(ticks) / Engine.physics_ticks_per_second
	_collect(seconds, delta)
	vehicle.throttle = 0.0
	vehicle.steering_target = 0.0
	vehicle.braking = 0.0
	match exercise:
		1:
			vehicle.braking = 1.0 if seconds < 3.0 or seconds >= 9.0 else 0.0
			vehicle.throttle = 0.9 if seconds >= 3.0 and seconds < 9.0 else 0.0
		2, 7:
			if exercise == 7 and lift_speed > 0.0:
				# A driver response using ONLY the normal controls: release steering,
				# brake and let forces determine whether the car can recover.
				vehicle.braking = 1.0
			else:
				_circle_driver(seconds)
		3, 4:
			vehicle.braking = 1.0
			if seconds >= 3.0 and not initial_impulse_applied:
				initial_impulse_applied = true
				brake_origin = vehicle.global_position
				vehicle.apply_central_impulse(-vehicle.global_basis.z * vehicle.mass * 8.0)
			elif initial_impulse_applied and brake_start_speed == 0.0:
				brake_start_speed = vehicle.linear_velocity.length()
			if seconds > 3.2 and stop_distance < 0.0 and vehicle.linear_velocity.length() < 0.1:
				stop_distance = brake_origin.z - vehicle.global_position.z
		5, 6:
			vehicle.braking = 1.0
	if seconds >= DURATIONS[exercise]:
		finished = true
		vehicle.throttle = 0.0
		vehicle.braking = 1.0


func _circle_driver(seconds: float) -> void:
	var radial := vehicle.global_position - CIRCLE_CENTER
	radial.y = 0.0
	var radius := maxf(radial.length(), 0.01)
	var tangent := Vector3(-radial.z, 0, radial.x).normalized()
	var direction := (
		(tangent - radial.normalized() * clampf((radius - CIRCLE_RADIUS) * 0.3, -0.6, 0.6))
		. normalized()
	)
	var forward := -vehicle.global_basis.z
	forward.y = 0.0
	var error := forward.normalized().signed_angle_to(direction, Vector3.UP)
	var feedforward := (
		atan(float(vehicle.config.body.wheelbase_m) / CIRCLE_RADIUS)
		/ float(vehicle.config.powertrain.steering_max_rad)
	)
	vehicle.steering_target = clampf(feedforward - error * 1.7, -1.0, 1.0)
	var target_speed := minf(16.0, 3.0 + maxf(0.0, seconds - 6.0) * 0.45)
	var speed := vehicle.linear_velocity.dot(-vehicle.global_basis.z)
	vehicle.throttle = clampf((target_speed - speed) * 0.45, 0.0, 1.0)
	vehicle.braking = clampf((speed - target_speed) * 0.3, 0.0, 1.0)


func _collect(seconds: float, delta: float) -> void:
	var speed := vehicle.linear_velocity.length()
	max_speed = maxf(max_speed, speed)
	max_rise = maxf(max_rise, vehicle.global_position.y - start_position.y)
	var up := vehicle.global_basis.y.dot(Vector3.UP)
	min_up = minf(min_up, up)
	for usage in vehicle.wheel_grip_usage:
		max_grip = maxf(max_grip, usage)
	if vehicle.diagnostic_contact_count == 2:
		two_wheel_seconds += delta
		max_two_wheel_seconds = maxf(max_two_wheel_seconds, two_wheel_seconds)
	else:
		two_wheel_seconds = 0.0
	if exercise in [2, 7] and seconds > 6.0:
		if lift_speed < 0.0 and two_wheel_seconds >= 0.15:
			lift_speed = speed
		if tip_speed < 0.0 and up < 0.35:
			tip_speed = speed
		if lift_speed < 0.0:
			var radial := vehicle.global_position - CIRCLE_CENTER
			radial.y = 0.0
			radial_error_sum += absf(radial.length() - CIRCLE_RADIUS)
			radial_samples += 1


func metrics() -> Dictionary:
	return {
		"exercise": exercise,
		"name": NAMES[exercise],
		"hz": Engine.physics_ticks_per_second,
		"ticks": ticks,
		"finished": finished,
		"max_speed_m_s": max_speed,
		"max_rise_m": max_rise,
		"min_up_dot": min_up,
		"final_up_dot": vehicle.global_basis.y.dot(Vector3.UP),
		"final_speed_m_s": vehicle.linear_velocity.length(),
		"max_grip_usage": max_grip,
		"max_two_wheel_seconds": max_two_wheel_seconds,
		"first_lift_speed_m_s": lift_speed,
		"first_tip_speed_m_s": tip_speed,
		"brake_start_speed_m_s": brake_start_speed,
		"stopping_distance_m": stop_distance,
		"mean_radius_error_m": radial_error_sum / maxi(radial_samples, 1),
		"finite": vehicle.global_position.is_finite() and vehicle.linear_velocity.is_finite()
	}
