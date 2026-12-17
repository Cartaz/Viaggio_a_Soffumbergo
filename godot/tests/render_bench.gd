extends SceneTree
## Real GPU smoke measurement of the synthetic lab, NOT the final environment.


func _initialize() -> void:
	call_deferred("run_bench")


func run_bench() -> void:
	var scene: PackedScene = load("res://godot/scenes/lab.tscn")
	var lab := scene.instantiate()
	root.add_child(lab)
	current_scene = lab
	for i in range(120):
		await process_frame
	var intervals: Array[float] = []
	var last := Time.get_ticks_usec()
	for i in range(600):
		await process_frame
		var now := Time.get_ticks_usec()
		intervals.append(float(now - last) / 1000.0)
		last = now
	intervals.sort()
	var total := 0.0
	for interval in intervals:
		total += interval
	# Inspect actual GPU readback pixels; the texture's logical get_size() is scaled
	# by the window stretch transform in this engine configuration.
	await RenderingServer.frame_post_draw
	var capture := root.get_texture().get_image()
	var resolution := capture.get_size()
	var report := {
		"scope": "Synthetic lab only; no final assets or real route",
		"exercise": lab.exercise.exercise,
		"engine": Engine.get_version_info().string,
		"renderer": RenderingServer.get_current_rendering_method(),
		"gpu": RenderingServer.get_video_adapter_name(),
		"width": resolution.x,
		"height": resolution.y,
		"screen_size": str(DisplayServer.screen_get_size()),
		"window_size": str(DisplayServer.window_get_size()),
		"render_scale": root.scaling_3d_scale,
		"physics_hz": Engine.physics_ticks_per_second,
		"frames": intervals.size(),
		"mean_fps": 1000.0 * intervals.size() / total,
		"p95_ms": intervals[569],
		"p99_ms": intervals[593],
		"max_ms": intervals.back(),
		"vsync": DisplayServer.window_get_vsync_mode()
	}
	DirAccess.make_dir_recursive_absolute("res://captures")
	capture.save_png("res://captures/lab_4k.png")
	var original_mode := DisplayServer.window_get_mode()
	var press := InputEventKey.new()
	press.keycode = KEY_F11
	press.physical_keycode = KEY_F11
	press.pressed = true
	Input.parse_input_event(press)
	await process_frame
	report["fullscreen_input_verified"] = DisplayServer.window_get_mode() != original_mode
	var release := InputEventKey.new()
	release.keycode = KEY_F11
	release.physical_keycode = KEY_F11
	Input.parse_input_event(release)
	Input.parse_input_event(press)
	await process_frame
	Input.parse_input_event(release)
	var output := FileAccess.open("res://reports/render_smoke.json", FileAccess.WRITE)
	output.store_string(JSON.stringify(report, "\t") + "\n")
	output.close()
	print("RENDER SMOKE: ", JSON.stringify(report))
	quit(0 if resolution == Vector2i(3840, 2160) and report.fullscreen_input_verified else 1)
