extends SceneTree
## Uncluttered views of the actual animated game asset, for proportion review.


func _initialize() -> void:
	call_deferred("capture")


func capture() -> void:
	var lab = load("res://godot/scenes/character_fit.tscn").instantiate()
	root.add_child(lab)
	current_scene = lab
	lab.automatic = false
	lab.set_process(false)
	lab.update_fit(0.0, 0.0, 0.0)
	for canvas in lab.find_children("*", "CanvasLayer", true, false):
		canvas.hide()
	lab.shell.hide()
	var folder := "res://captures/characters/review"
	if OS.get_cmdline_user_args().has("--no-shadows"):
		folder += "/no_shadows"
		for light in lab.find_children("*", "DirectionalLight3D", true, false):
			light.shadow_enabled = false
	DirAccess.make_dir_recursive_absolute(folder)
	var views := [
		["front", Vector3(2.8, 0.47, -1.55), Vector3(2.8, 0.41, 0)],
		["three_quarter", Vector3(3.55, 0.65, -1.4), Vector3(2.8, 0.41, 0)],
		["profile", Vector3(4.3, 0.48, 0), Vector3(2.8, 0.41, 0)],
		["driver", Vector3(-1.3, 1.30, -1.45), Vector3(-0.34, 1.03, 0.02)],
		["eyelids", Vector3(3.13, 0.68, -0.75), Vector3(2.8, 0.61, -0.10)],
		["hands", Vector3(-0.12, 1.16, -0.66), Vector3(-0.34, 1.015, -0.125)],
		["feet", Vector3(-0.10, 0.82, -0.53), Vector3(-0.34, 0.68, -0.04)],
		["tail", Vector3(-0.6, 6.12, 1.0), Vector3(0.10, 5.79, 0.44)],
		["passenger", Vector3(1.30, 6.46, -1.15), Vector3(0.30, 6.12, 0.18)]
	]
	for view in views:
		lab.camera.position = view[1]
		lab.camera.look_at(view[2], Vector3.UP)
		lab.camera.h_offset = 0.0
		for i in range(15):
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(folder + "/%s.png" % view[0])
	for turn in [-0.35, 0.35]:
		lab.update_fit(turn, 1.0, 1.0)
		lab.camera.position = Vector3(-0.12, 1.16, -0.66)
		lab.camera.look_at(Vector3(-0.34, 0.975, -0.160), Vector3.UP)
		for i in range(15):
			await process_frame
		await RenderingServer.frame_post_draw
		var suffix := "left" if turn < 0 else "right"
		root.get_texture().get_image().save_png(folder + "/steering_%s.png" % suffix)
	print("CHARACTER REVIEW: eleven views captured")
	quit()
