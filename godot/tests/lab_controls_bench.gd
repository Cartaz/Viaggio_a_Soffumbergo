extends SceneTree
## Exercise selector, manual takeover and explicit restart against the real scene.

var failures: Array[String] = []


func _initialize() -> void:
	call_deferred("run_bench")


func check(condition: bool, message: String) -> void:
	if not condition:
		failures.append(message)
		push_error(message)


func key_event(key: Key, pressed: bool) -> void:
	var event := InputEventKey.new()
	event.keycode = key
	event.physical_keycode = key
	event.pressed = pressed
	Input.parse_input_event(event)


func run_bench() -> void:
	var scene: PackedScene = load("res://godot/scenes/lab.tscn")
	var lab = scene.instantiate()
	root.add_child(lab)
	current_scene = lab
	# Native input is accumulated/flushed on rendered frames, not physics ticks.
	# Let the window finish initialization before asserting keyboard delivery.
	for i in range(30):
		await process_frame
	for index in range(8):
		key_event(KEY_1 + index, true)
		key_event(KEY_1 + index, false)
		await process_frame
		await process_frame
		await physics_frame
		await physics_frame
		check(lab.exercise.exercise == index, "Number key selected the wrong exercise")
		check(lab.exercise.vehicle == lab.vehicle, "Vehicle reference did not follow selection")
		var bodies := 0
		for node in lab.exercise.get_children():
			if node is RigidBody3D:
				bodies += 1
		check(bodies == 1, "Selection duplicated the physical vehicle")
	lab.exercise_buttons[2].pressed.emit()
	await physics_frame
	check(lab.exercise.exercise == 2, "Button did not select the circle")
	Input.action_press("accelerate")
	await physics_frame
	await physics_frame
	check(not lab.exercise.automatic, "Manual input did not cancel automatic driver")
	check(lab.vehicle.throttle > 0.0, "Manual accelerator did not reach the vehicle")
	Input.action_release("accelerate")
	key_event(KEY_R, true)
	await process_frame
	await process_frame
	await physics_frame
	await physics_frame
	key_event(KEY_R, false)
	check(lab.exercise.exercise == 2, "Restart selected a different exercise")
	check(lab.exercise.automatic and lab.vehicle.invalidated, "Restart lost invalidation")
	check(lab.exercise.ticks <= 12, "Restart did not reset the exercise clock")
	for i in range(120):
		await physics_frame
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		DirAccess.make_dir_recursive_absolute("res://captures")
		root.get_texture().get_image().save_png("res://captures/lab_exercises_4k.png")
	print(
		"LAB CONTROLS BENCH: ",
		JSON.stringify({"passed": failures.is_empty(), "failures": failures})
	)
	quit(0 if failures.is_empty() else 1)
