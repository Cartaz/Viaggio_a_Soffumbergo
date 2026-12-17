extends Node3D
## Visual fitting stage. No physical occupants are added to the vehicle aggregate.

var layout: Dictionary
var driver: MouseCharacter
var passenger: MouseCharacter
var walker: MouseCharacter
var camera: Camera3D
var shell: Node3D
var controls: Node3D
var wheel: Node3D
var status: Label
var steering_slider: HSlider
var throttle_slider: HSlider
var brake_slider: HSlider
var automatic := true
var skeleton_visible := false
var phase := 0.0
var steering := 0.0
var throttle := 0.0
var braking := 0.0
var selected_view := 1
var pedal_visuals: Array[Dictionary] = []


func _ready() -> void:
	layout = FitLayout.load_layout()
	_build_environment()
	_build_car()
	driver = MouseCharacter.new()
	driver.coat_color = Color("79838d")
	driver.position = FitLayout.vector(layout.driver_root_m)
	add_child(driver)
	passenger = MouseCharacter.new()
	passenger.coat_color = Color("c6cbd0")
	passenger.position = FitLayout.vector(layout.passenger_root_m)
	add_child(passenger)
	walker = MouseCharacter.new()
	walker.position = Vector3(2.8, 0.235 * float(driver.rig.uniform_scale), 0)
	add_child(walker)
	camera = Camera3D.new()
	camera.fov = 45
	camera.current = true
	add_child(camera)
	_build_interface()
	_select_view(1)
	update_fit(0.0, 0.0, 0.0)


func _build_environment() -> void:
	var world := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("7f8b8d")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("cedbea")
	environment.ambient_light_energy = 0.4
	world.environment = environment
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-43, -150, 0)
	sun.light_color = Color("fff2d9")
	sun.light_energy = 0.9
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 18.0
	sun.shadow_bias = 0.25
	sun.shadow_normal_bias = 1.5
	sun.shadow_opacity = 0.6
	add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-25, 40, 0)
	fill.light_color = Color("d2e2ff")
	fill.light_energy = 0.3
	add_child(fill)
	RigVisuals.box(
		self, Vector3(18, 0.05, 18), Vector3(0, -0.05, 0), RigVisuals.material(Color("697b77"))
	)


func _build_car() -> void:
	var red := RigVisuals.material(Color("a92f35"), 0.4)
	var wood := RigVisuals.material(Color("9c7547"))
	var cloth := RigVisuals.material(Color("303c3b"))
	var metal := RigVisuals.material(Color("768f8e"), 0.45)
	shell = Node3D.new()
	add_child(shell)
	RigVisuals.box(self, Vector3(1.60, 0.06, 3.60), Vector3(0, 0.32, 0), cloth)
	RigVisuals.box(shell, Vector3(1.745, 0.42, 1.10), Vector3(0, 0.69, -1.38), red)
	RigVisuals.box(shell, Vector3(1.745, 0.40, 0.88), Vector3(0, 0.69, 1.40), red)
	for side in [-1, 1]:
		RigVisuals.box(shell, Vector3(0.08, 0.22, 2.2), Vector3(side * 0.82, 0.49, 0), red)
		RigVisuals.rod(
			shell, Vector3(side * 0.72, 0.72, -1), Vector3(side * 0.65, 1.465, -0.72), 0.035, red
		)
		RigVisuals.rod(
			shell, Vector3(side * 0.65, 1.465, -0.72), Vector3(side * 0.65, 1.465, 0.9), 0.035, red
		)
		for axle in [-1, 1]:
			RigVisuals.rod(
				shell,
				Vector3(side * 0.76 - 0.095, 0.31, axle * 1.28),
				Vector3(side * 0.76 + 0.095, 0.31, axle * 1.28),
				0.31,
				cloth
			)
	var seat_top := float(layout.seat_factory_top_m) + float(layout.seat_raise_m)
	RigVisuals.box(self, Vector3(0.48, 0.10, 0.28), Vector3(-0.34, seat_top - 0.05, 0.25), cloth)
	RigVisuals.box(self, Vector3(0.48, 0.30, 0.08), Vector3(-0.34, seat_top + 0.13, 0.42), cloth)
	RigVisuals.box(self, Vector3(0.40, 0.08, 0.50), Vector3(-0.34, 0.40, 0.25), metal)
	RigVisuals.rod(self, Vector3(0, 0.35, 0), Vector3(0, 6.1, 0), 0.09, wood)
	RigVisuals.box(self, Vector3(1.20, 0.12, 1.20), Vector3(0, 5.6, 0), wood)
	for side in [-1, 1]:
		RigVisuals.rod(
			self, Vector3(side * 0.56, 5.66, -0.56), Vector3(side * 0.56, 5.98, -0.56), 0.025, wood
		)
		RigVisuals.rod(
			self, Vector3(side * 0.56, 5.66, 0.56), Vector3(side * 0.56, 5.98, 0.56), 0.025, wood
		)
		RigVisuals.rod(
			self, Vector3(side * 0.56, 5.98, -0.56), Vector3(side * 0.56, 5.98, 0.56), 0.025, wood
		)
		RigVisuals.rod(
			self, Vector3(-0.56, 5.98, side * 0.56), Vector3(0.56, 5.98, side * 0.56), 0.025, wood
		)
	wheel = Node3D.new()
	wheel.position = FitLayout.vector(layout.wheel_center_m)
	add_child(wheel)
	var radius := float(layout.wheel_radius_m)
	var rim := MeshInstance3D.new()
	var torus := TorusMesh.new()
	torus.inner_radius = radius - 0.014
	torus.outer_radius = radius + 0.014
	torus.rings = 96
	torus.ring_segments = 24
	rim.mesh = torus
	rim.rotation.x = PI * 0.5
	rim.material_override = cloth
	wheel.add_child(rim)
	RigVisuals.rod(wheel, Vector3(-radius, 0, 0), Vector3(radius, 0, 0), 0.009, metal)
	RigVisuals.rod(self, wheel.position, Vector3(-0.34, 0.65, -0.85), 0.018, metal)
	controls = Node3D.new()
	add_child(controls)


func update_fit(wheel_angle: float, accelerator: float, brake: float) -> void:
	steering = wheel_angle
	throttle = accelerator
	braking = brake
	driver.pose(
		deg_to_rad(float(layout.driver_pitch_degrees)),
		FitLayout.driver_targets(driver, layout, steering, throttle, braking),
		steering * 0.2,
		1.0,
		steering,
		float(layout.wheel_radius_m),
		{
			"hind_left":
			Basis(Vector3.RIGHT, FitLayout.pedal_parts(layout, driver.rig, -1, braking).angle),
			"hind_right":
			Basis(Vector3.RIGHT, FitLayout.pedal_parts(layout, driver.rig, 1, throttle).angle)
		}
	)
	passenger.pose(0.0, passenger.standing_targets(), sin(phase * 0.5) * 0.15)
	walker.pose(0.0, walker.standing_targets(phase * 2.0, automatic), 0.0)
	wheel.rotation.z = -steering
	for index in range(2):
		var side := -1.0 if index == 0 else 1.0
		var amount := braking if side < 0 else throttle
		var mechanism := FitLayout.pedal_parts(layout, driver.rig, side, amount)
		if pedal_visuals.size() <= index:
			_create_pedal_visual(mechanism)
		var visual: Dictionary = pedal_visuals[index]
		_move_link(visual.input_arm, mechanism.pivot_a, mechanism.input)
		_move_link(visual.output_arm, mechanism.pivot_b, mechanism.output)
		_move_link(visual.pushrod, mechanism.coupling_a, mechanism.output)
		visual.input_pad.position = (
			mechanism.input + Basis(Vector3.RIGHT, mechanism.angle) * Vector3(0, 0, -0.025)
		)
		visual.output_pad.position = mechanism.output
		visual.input_pad.rotation.x = mechanism.angle
		visual.output_pad.rotation.x = mechanism.angle


func _create_pedal_visual(mechanism: Dictionary) -> void:
	var metal := RigVisuals.material(Color("869b99"), 0.4)
	var pink := RigVisuals.material(Color("c29b70"))
	var visual := {
		"input_arm": RigVisuals.rod(controls, mechanism.pivot_a, mechanism.input, 0.008, metal),
		"output_arm": RigVisuals.rod(controls, mechanism.pivot_b, mechanism.output, 0.008, metal),
		"pushrod": RigVisuals.rod(controls, mechanism.coupling_a, mechanism.output, 0.006, metal),
		"input_pad": RigVisuals.box(controls, Vector3(0.11, 0.018, 0.16), mechanism.input, pink),
		"output_pad": RigVisuals.box(controls, Vector3(0.08, 0.018, 0.10), mechanism.output, metal)
	}
	RigVisuals.ellipsoid(controls, Vector3.ONE * 0.015, mechanism.pivot_a, pink)
	RigVisuals.ellipsoid(controls, Vector3.ONE * 0.015, mechanism.pivot_b, pink)
	pedal_visuals.append(visual)


func _move_link(node: Node3D, a: Vector3, b: Vector3) -> void:
	node.position = (a + b) * 0.5
	node.basis = FixedLimb.segment_basis(a, b)


func _process(delta: float) -> void:
	if automatic:
		phase += delta
		update_fit(
			sin(phase * 0.8) * float(layout.wheel_max_rotation_rad),
			0.5 + 0.5 * sin(phase),
			0.5 + 0.5 * sin(phase + PI)
		)
	else:
		update_fit(steering_slider.value, throttle_slider.value, brake_slider.value)
	status.text = (
		(
			"Bipedi · Guidatore seduto · Scala %.2f\n"
			+ "Errore presa: %.3f mm · Portata: %s\n"
			+ "Seduta rialzata %.0f cm · Corsa pedali %.0f cm\n"
			+ "Modello scolpito · Superficie deformabile\n"
			+ "Sagoma, abiti e masse ancora da finalizzare"
		)
		% [
			float(driver.rig.uniform_scale),
			driver.max_reach_error * float(driver.rig.uniform_scale) * 1000.0,
			"raggiungibile" if driver.all_reachable else "FUORI PORTATA",
			float(layout.seat_raise_m) * 100.0,
			float(driver.rig.mechanics.pedal_extension_travel_m) * 100.0
		]
	)


func _select_view(index: int) -> void:
	selected_view = index
	shell.visible = index == 0
	var target := Vector3(-0.34, 1.02, 0.05)
	match index:
		0:
			camera.position = Vector3(9, 7.8, -10)
			target = Vector3(0, 3.0, 0)
		1:
			camera.position = Vector3(-1.15, 1.25, -1.7)
		2:
			camera.position = Vector3(-1.9, 1.10, 0.35)
		3:
			camera.position = Vector3(2.1, 6.6, -2.0)
			target = Vector3(0.30, 6.10, 0.18)
		4:
			camera.position = Vector3(3.45, 0.64, -1.40)
			target = Vector3(2.8, 0.40, 0.0)
	camera.look_at(target, Vector3.UP)
	camera.h_offset = -camera.position.distance_to(target) * 0.22


func _build_interface() -> void:
	var canvas := CanvasLayer.new()
	add_child(canvas)
	var panel := PanelContainer.new()
	panel.position = Vector2(25, 25)
	panel.custom_minimum_size.x = 565
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.045, 0.085, 0.085, 0.96)
	style.content_margin_left = 24
	style.content_margin_right = 24
	style.content_margin_top = 24
	style.content_margin_bottom = 24
	panel.add_theme_stylebox_override("panel", style)
	canvas.add_child(panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	panel.add_child(column)
	var heading := Label.new()
	heading.text = "DUE TOPOLINI, UN’AUTO"
	heading.add_theme_font_size_override("font_size", 28)
	column.add_child(heading)
	var note := Label.new()
	note.text = "BANCO POSE · SCALA CANDIDATA"
	note.modulate = Color("e1c080")
	column.add_child(note)
	var views := [
		"1  Insieme auto e coffa",
		"2  Abitacolo: presa dei comandi",
		"3  Profilo: seduta e rinvii",
		"4  Passeggera sulla coffa",
		"5  In piedi e passo su due zampe"
	]
	for i in range(views.size()):
		var button := Button.new()
		button.text = views[i]
		button.custom_minimum_size.y = 42
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.focus_mode = Control.FOCUS_NONE
		button.pressed.connect(_select_view.bind(i))
		column.add_child(button)
	var toggle := CheckButton.new()
	toggle.text = "Dimostrazione dei comandi"
	toggle.button_pressed = true
	toggle.toggled.connect(func(value: bool): automatic = value)
	column.add_child(toggle)
	var debug := CheckButton.new()
	debug.text = "Mostra scheletro e appoggi"
	debug.toggled.connect(_show_skeleton)
	column.add_child(debug)
	steering_slider = _slider(
		column,
		"Sterzo",
		-float(layout.wheel_max_rotation_rad),
		float(layout.wheel_max_rotation_rad)
	)
	throttle_slider = _slider(column, "Acceleratore", 0, 1)
	brake_slider = _slider(column, "Freno", 0, 1)
	status = Label.new()
	status.add_theme_font_size_override("font_size", 17)
	column.add_child(status)
	var warning := Label.new()
	warning.text = (
		"Posa bipede dai nuovi riferimenti dell’utente.\n"
		+ "Abitacolo e rinvii sono geometrie di studio.\n"
		+ "F11: schermo intero · Esc: esci"
	)
	warning.add_theme_font_size_override("font_size", 16)
	warning.modulate = Color("c8bba2")
	column.add_child(warning)


func _slider(parent: Node, label: String, minimum: float, maximum: float) -> HSlider:
	var title := Label.new()
	title.text = label
	parent.add_child(title)
	var slider := HSlider.new()
	slider.min_value = minimum
	slider.max_value = maximum
	slider.step = 0.001
	slider.custom_minimum_size.y = 20
	slider.drag_started.connect(func(): automatic = false)
	parent.add_child(slider)
	return slider


func _show_skeleton(enabled: bool) -> void:
	skeleton_visible = enabled
	for actor in [driver, passenger, walker]:
		actor.show_skeleton(enabled)


func _unhandled_key_input(event: InputEvent) -> void:
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	var key: int = event.physical_keycode if event.physical_keycode else event.keycode
	if key >= KEY_1 and key <= KEY_5:
		_select_view(key - KEY_1)
	elif key == KEY_ESCAPE:
		get_tree().quit()
	elif key == KEY_F11:
		var full := (
			DisplayServer.window_get_mode()
			in [
				DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN
			]
		)
		DisplayServer.window_set_mode(
			(
				DisplayServer.WINDOW_MODE_WINDOWED
				if full
				else DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN
			)
		)
