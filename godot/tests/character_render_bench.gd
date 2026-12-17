extends SceneTree
## Real GPU measurement plus five fixed-camera inspection images.


func _initialize() -> void:
	call_deferred("run_bench")


func run_bench() -> void:
	var scene: PackedScene = load("res://godot/scenes/character_fit.tscn")
	var lab = scene.instantiate()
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
	for value in intervals:
		total += value
	lab.set_process(false)
	lab.phase = 1.0
	lab._process(0.0)
	DirAccess.make_dir_recursive_absolute("res://captures/characters")
	var sizes: Array[String] = []
	for index in range(5):
		lab._select_view(index)
		await process_frame
		await RenderingServer.frame_post_draw
		var capture := root.get_texture().get_image()
		sizes.append(str(capture.get_size()))
		capture.save_png("res://captures/characters/view_%d.png" % index)
	lab._select_view(1)
	lab._show_skeleton(true)
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://captures/characters/skeleton.png")
	var report := {
		"engine": Engine.get_version_info().string,
		"gpu": RenderingServer.get_video_adapter_name(),
		"scope": "Three sculpted skinned characters and synthetic fitting bench only",
		"frames": intervals.size(),
		"mean_fps": 1000.0 * intervals.size() / total,
		"p95_ms": intervals[569],
		"p99_ms": intervals[593],
		"max_ms": intervals.back(),
		"capture_sizes": sizes,
		"uniform_scale": lab.driver.rig.uniform_scale,
		"passed": sizes.count("(3840, 2160)") == 5
	}
	var output := FileAccess.open(
		"res://reports/character_render_validation.json", FileAccess.WRITE
	)
	output.store_string(JSON.stringify(report, "\t") + "\n")
	output.close()
	print("CHARACTER RENDER BENCH: ", JSON.stringify(report))
	quit(0 if report.passed else 1)
