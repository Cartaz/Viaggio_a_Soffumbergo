extends SceneTree
## Repeatable smoke test of actual Jolt dynamics. Not a calibrated handling test.

const VehicleScript = preload("res://godot/scripts/vehicle_lab.gd")
var failures: Array[String] = []


func _initialize() -> void:
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--hz="):
			var hz := int(argument.trim_prefix("--hz="))
			if hz not in [60, 120, 240]:
				quit(2)
				return
			Engine.physics_ticks_per_second = hz
	call_deferred("run_bench")


func wait_seconds(seconds: float) -> void:
	for i in range(roundi(seconds * Engine.physics_ticks_per_second)):
		await physics_frame


func verify(condition: bool, message: String) -> void:
	if not condition:
		failures.append(message)
		push_error(message)


func run_bench() -> void:
	var world := Node3D.new()
	root.add_child(world)
	var ground := StaticBody3D.new()
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(400, 0.4, 400)
	collision.shape = shape
	collision.position.y = -0.2
	ground.add_child(collision)
	world.add_child(ground)
	var vehicle = VehicleScript.new()
	vehicle.position.y = 0.2
	world.add_child(vehicle)
	await wait_seconds(8.0)
	var start: Vector3 = vehicle.global_position
	vehicle.throttle = 0.6
	await wait_seconds(3.0)
	var driven_speed: float = vehicle.linear_velocity.length()
	var driven_distance: float = start.z - vehicle.global_position.z
	var lateral_drift := absf(vehicle.global_position.x - start.x)
	verify(driven_speed > 2.0, "Acceleration failed")
	verify(driven_distance > 3.0, "Forward direction failed")
	verify(lateral_drift < 0.5, "Spurious sideways acceleration")
	vehicle.throttle = 0.0
	vehicle.braking = 1.0
	await wait_seconds(3.0)
	var stopped_speed: float = vehicle.linear_velocity.length()
	verify(stopped_speed < 0.1, "Brake did not stop the car")
	verify(vehicle.global_basis.y.dot(Vector3.UP) > 0.99, "Straight drive tipped the car")
	vehicle.braking = 0.0
	vehicle.steering_target = 0.35
	vehicle.throttle = 0.4
	await wait_seconds(3.0)
	var heading: Vector3 = -vehicle.global_basis.z
	var turn_angle := atan2(heading.x, -heading.z)
	verify(turn_angle > 0.05, "Right steering did not turn right")
	verify(vehicle.global_position.is_finite(), "Nonfinite position")
	vehicle.throttle = 0.0
	vehicle.steering_target = 0.0
	vehicle.reset_requested = true
	await wait_seconds(8.0)
	verify(vehicle.invalidated, "Reset did not invalidate the run")
	verify(vehicle.global_position.distance_to(Vector3(0, 0, 8)) < 0.5, "Reset pose failed")
	verify(vehicle.linear_velocity.length() < 0.02, "Reset did not settle")
	print(
		"DRIVING ENGINE BENCH: ",
		JSON.stringify(
			{
				"hz": Engine.physics_ticks_per_second,
				"acceleration_speed_m_s": driven_speed,
				"distance_m": driven_distance,
				"lateral_drift_m": lateral_drift,
				"braked_speed_m_s": stopped_speed,
				"right_turn_angle_rad": turn_angle,
				"failures": failures,
				"passed": failures.is_empty()
			}
		)
	)
	quit(0 if failures.is_empty() else 1)
