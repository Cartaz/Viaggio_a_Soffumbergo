extends Node3D
## Synthetic test ground, explicitly unrelated to the real Faedis–Valle road.

var recovery_message := ""
var vehicle: LaboratoryVehicle
var camera: Camera3D
var hud: Label
var exercise: LabExercise
var exercise_buttons: Array[Button] = []
var trial_title: Label
var camera_view := 0
var camera_mode := 0
var camera_snap := true
var doors_open := false
var hatch_open := false
var controls_panel: PanelContainer


func _ready() -> void:
	_setup_inputs()
	var environment := WorldEnvironment.new()
	var settings := Environment.new()
	settings.background_mode = Environment.BG_COLOR
	settings.background_color = Color("a6d0dd")
	settings.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	settings.ambient_light_color = Color("e1e8f2")
	settings.ambient_light_energy = 0.5
	var reflection_sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color("6086b5")
	sky_material.sky_horizon_color = Color("dce6ee")
	sky_material.ground_horizon_color = Color("aeb2aa")
	sky_material.ground_bottom_color = Color("55594c")
	reflection_sky.sky_material = sky_material
	settings.sky = reflection_sky
	settings.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	environment.environment = settings
	add_child(environment)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -25, 0)
	sun.light_color = Color("fff9f2")
	sun.light_energy = 0.95
	sun.shadow_enabled = true
	add_child(sun)
	# Constant-radius visual reference: no artificial cornering or invisible rails.
	for i in range(64):
		var angle := TAU * float(i) / 64.0
		var marker := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(0.16, 0.015, 0.65)
		marker.mesh = box
		marker.position = Vector3(32 + 20 * cos(angle), 0.025, 20 * sin(angle))
		marker.rotation.y = -angle
		add_child(marker)
	var ramp := _ground(Vector3(6, 0.3, 12), Vector3(-15, 1.0, -18), Color("bfab7c"))
	ramp.rotation.x = deg_to_rad(-8.0)
	camera = Camera3D.new()
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	camera.fov = 62
	camera.position = Vector3(10, 8, 21)
	add_child(camera)
	camera.current = true
	var canvas := CanvasLayer.new()
	add_child(canvas)
	var panel := PanelContainer.new()
	controls_panel = panel
	panel.position = Vector2(28, 28)
	panel.custom_minimum_size = Vector2(590, 0)
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.045, 0.085, 0.085, 0.94)
	style.corner_radius_top_left = 16
	style.corner_radius_top_right = 16
	style.corner_radius_bottom_left = 16
	style.corner_radius_bottom_right = 16
	style.content_margin_left = 24
	style.content_margin_right = 24
	style.content_margin_top = 22
	style.content_margin_bottom = 22
	panel.add_theme_stylebox_override("panel", style)
	canvas.add_child(panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 8)
	panel.add_child(column)
	var heading := Label.new()
	heading.text = "VIAGGIO A SOFFUMBERGO"
	heading.add_theme_font_size_override("font_size", 28)
	column.add_child(heading)
	var subtitle := Label.new()
	subtitle.text = "LABORATORIO DI GUIDA · YARIS HYBRID ROSSA"
	subtitle.add_theme_font_size_override("font_size", 16)
	subtitle.modulate = Color("d7c696")
	column.add_child(subtitle)
	column.add_child(HSeparator.new())
	for index in range(LabExercise.NAMES.size()):
		var button := Button.new()
		button.text = "%d   %s" % [index + 1, LabExercise.NAMES[index]]
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.custom_minimum_size.y = 40
		button.add_theme_font_size_override("font_size", 20)
		button.focus_mode = Control.FOCUS_NONE
		button.pressed.connect(_select_exercise.bind(index, false))
		column.add_child(button)
		exercise_buttons.append(button)
	trial_title = Label.new()
	trial_title.add_theme_font_size_override("font_size", 22)
	trial_title.modulate = Color("e1c080")
	column.add_child(trial_title)
	hud = Label.new()
	hud.add_theme_font_size_override("font_size", 18)
	hud.add_theme_color_override("font_color", Color("ffffff"))
	column.add_child(hud)
	var help := Label.new()
	help.text = (
		"1–8: scegli · R: ripeti · F11: schermo intero\n"
		+ "WASD/frecce: prendi il controllo · Spazio: freno\n"
		+ "V: auto / Bernie / Bianca · C: vista auto\n"
		+ "O: quattro portiere da fermo · Esc: esci"
	)
	help.add_theme_font_size_override("font_size", 16)
	help.modulate = Color("bdd0c9")
	column.add_child(help)
	var initial := 0
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--view="):
			camera_view = clampi(int(argument.trim_prefix("--view=")), 0, 2)
		if argument.begins_with("--exercise="):
			initial = clampi(int(argument.trim_prefix("--exercise=")), 0, 7)
	_select_exercise(initial)


func _select_exercise(index: int, invalidated := false) -> void:
	if is_instance_valid(exercise):
		remove_child(exercise)
		exercise.queue_free()
	exercise = LabExercise.new()
	exercise.exercise = index
	exercise.automatic = index != 0
	add_child(exercise)
	vehicle = exercise.vehicle
	doors_open = false
	hatch_open = false
	camera_snap = true
	vehicle.invalidated = invalidated
	for i in range(exercise_buttons.size()):
		exercise_buttons[i].modulate = Color("efd3a0") if i == index else Color.WHITE
	camera.position = vehicle.global_position + Vector3(10, 8, 13)


func _physics_process(_delta: float) -> void:
	var outside_pad := absf(vehicle.position.x) > 190 or absf(vehicle.position.z) > 190
	var floor_y := 0.0
	if exercise.exercise == 1:
		floor_y = -tan(deg_to_rad(8.0)) * vehicle.position.z
	if not exercise.automatic and (outside_pad or vehicle.position.y < floor_y - 4):
		_select_exercise(exercise.exercise, true)
		recovery_message = "Fuori dal piazzale: prova ripristinata"
		return
	if Input.is_action_just_pressed("camera_view"):
		camera_view = (camera_view + 1) % 3
		camera_snap = true
	if Input.is_action_just_pressed("reset_lab"):
		_select_exercise(exercise.exercise, true)
		return
	var manual := (
		Input.is_action_pressed("accelerate")
		or Input.is_action_pressed("reverse")
		or Input.is_action_pressed("left")
		or Input.is_action_pressed("right")
		or Input.is_action_pressed("brake")
	)
	if manual:
		exercise.automatic = false
	if exercise.automatic:
		return
	vehicle.throttle = (
		Input.get_action_strength("accelerate") - Input.get_action_strength("reverse")
	)
	vehicle.braking = Input.get_action_strength("brake")
	vehicle.steering_target = Input.get_axis("left", "right")


func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var key: int = event.physical_keycode if event.physical_keycode else event.keycode
		if key >= KEY_1 and key <= KEY_8:
			_select_exercise(key - KEY_1)
	if event.is_action_pressed("cycle_car_camera"):
		camera_mode = (camera_mode + 1) % 3
		camera_view = 0
		camera_snap = true
	elif event.is_action_pressed("toggle_lab_doors"):
		if doors_open or vehicle.linear_velocity.length() < 0.2:
			doors_open = not doors_open
			for wheel_id in YarisVisual.WHEEL_IDS:
				vehicle.yaris_visual.set_door_open(wheel_id, 1.0 if doors_open else 0.0)
	elif event.is_action_pressed("toggle_lab_hatch"):
		if vehicle.yaris_visual.find_child("Hatch", true, false) == null:
			return
		if hatch_open or vehicle.linear_velocity.length() < 0.2:
			hatch_open = not hatch_open
			vehicle.yaris_visual.set_hatch_open(1.0 if hatch_open else 0.0)
	if event.is_action_pressed("fullscreen_lab"):
		var fullscreen := (
			DisplayServer.window_get_mode()
			in [
				DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN
			]
		)
		DisplayServer.window_set_mode(
			(
				DisplayServer.WINDOW_MODE_WINDOWED
				if fullscreen
				else DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN
			)
		)
	if event.is_action_pressed("exit_lab"):
		get_tree().quit()


func _process(delta: float) -> void:
	if not is_instance_valid(vehicle):
		return
	var heading := -vehicle.global_basis.z
	heading.y = 0
	if heading.length_squared() < 0.01:
		heading = Vector3.FORWARD
	heading = heading.normalized()
	var right := heading.cross(Vector3.UP)
	var desired := vehicle.global_position - heading * 6.5 + right * 3.0 + Vector3.UP * 2.7
	var focus := vehicle.global_position + Vector3.UP * 0.8
	var camera_up := Vector3.UP
	camera.fov = 52
	if camera_view == 1:
		focus = vehicle.driver.global_position + vehicle.global_basis * Vector3(0, 0.55, 0)
		desired = focus + vehicle.global_basis * Vector3(0.45, 0.10, -0.34)
		camera.fov = 62
	elif camera_view == 2:
		focus = vehicle.lookout.global_position + vehicle.global_basis * Vector3(0, 0.40, 0)
		desired = focus + vehicle.global_basis * Vector3(1.1, 0.35, -1.2)
		camera.fov = 62
	elif camera_mode == 1:
		desired = vehicle.global_position - heading * 12.0 + right * 5.0 + Vector3.UP * 7.0
		focus = vehicle.global_position + Vector3.UP * 2.8
		camera.fov = 62
	elif camera_mode == 2:
		var eye := vehicle.yaris_visual.find_child("CabinView", true, false) as Node3D
		desired = eye.global_position
		focus = desired - vehicle.global_basis.z * 1.23 - vehicle.global_basis.y * 0.34
		camera_up = vehicle.global_basis.y
		camera.fov = 80
	controls_panel.visible = camera_view == 0 and camera_mode != 2
	if camera_snap or (camera_view == 0 and camera_mode == 2):
		camera.global_position = desired
	else:
		camera.global_position = camera.global_position.lerp(desired, 1.0 - exp(-3.0 * delta))
	camera.look_at(focus, camera_up)
	camera_snap = false
	var loads := vehicle.wheel_loads
	var state := (
		recovery_message if not recovery_message.is_empty() else "MANUALE"
	)
	if exercise.automatic:
		state = "CONCLUSA · R PER RIPETERE" if exercise.finished else "DIMOSTRAZIONE AUTOMATICA"
	trial_title.text = state
	hud.text = (
		(
			"Velocità %.1f km/h · Ruote a terra %d/4\n"
			+ "Carichi FL/FR: %.0f / %.0f N\n"
			+ "Carichi RL/RR: %.0f / %.0f N\n"
			+ "Fisica %d Hz · %d × %d · %d FPS\n"
			+ "Tempo prova %.1f s · Ripristino usato: %s\n"
			+ "20°/45°: pose iniziali dichiarate.\n"
			+ "Frenate: impulso iniziale pari a 8 m/s."
		)
		% [
			vehicle.road_speed_m_s() * 3.6,
			vehicle.diagnostic_contact_count,
			loads[0],
			loads[1],
			loads[2],
			loads[3],
			Engine.physics_ticks_per_second,
			DisplayServer.window_get_size().x,
			DisplayServer.window_get_size().y,
			Engine.get_frames_per_second(),
			float(exercise.ticks) / Engine.physics_ticks_per_second,
			str(vehicle.invalidated)
		]
	)


func _ground(size: Vector3, at: Vector3, color: Color) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = at
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	collision.shape = shape
	body.add_child(collision)
	var visual := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	visual.mesh = box
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 1
	visual.material_override = material
	body.add_child(visual)
	add_child(body)
	return body


func _setup_inputs() -> void:
	var bindings := {
		"accelerate": [KEY_W, KEY_UP],
		"reverse": [KEY_S, KEY_DOWN],
		"left": [KEY_A, KEY_LEFT],
		"right": [KEY_D, KEY_RIGHT],
		"brake": [KEY_SPACE],
		"reset_lab": [KEY_R],
		"camera_view": [KEY_V],
		"cycle_car_camera": [KEY_C],
		"toggle_lab_doors": [KEY_O],
		"toggle_lab_hatch": [KEY_H],
		"fullscreen_lab": [KEY_F11],
		"exit_lab": [KEY_ESCAPE]
	}
	for action in bindings:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for key in bindings[action]:
			var event := InputEventKey.new()
			event.physical_keycode = key
			InputMap.action_add_event(action, event)
