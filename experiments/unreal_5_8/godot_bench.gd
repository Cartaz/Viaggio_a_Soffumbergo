extends SceneTree
## External harness: does not modify or subclass the production force solver.
const Vehicle = preload("res://godot/scripts/vehicle_lab.gd")
const Guard = preload("res://final_vehicle_guard.gd")
var options := {"test":"T1", "load":"full", "hz":"120", "out":"", "profiles":"", "render":"0", "fps":"0", "duration":"0", "run_id":"", "preset":"A", "scenery":"0", "benchmark":"0", "width":"1920", "height":"1080"}
var car
var file: FileAccess
var keys: Array
var duration := 0.0
var elapsed := 0.0
var clock_sample := 0.0
var prior_v := Vector3.ZERO
var frames: Array = []
var frames_file: FileAccess
var row_count := 0
var test_id := ""
var screenshot_done := false
var assembly: Dictionary
var contacts: PackedInt32Array = [0,0,0,0]
var rendered := false
var started_usec := 0
var last_render_usec := 0
var finished := false

func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--") and arg.contains("="):
			var pair := arg.trim_prefix("--").split("=",true,1)
			options[pair[0]] = pair[1]
	Engine.physics_ticks_per_second = int(options.hz)
	Engine.max_physics_steps_per_frame = 32
	rendered = options.render == "1"
	if rendered:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_size(Vector2i(int(options.width),int(options.height)))
		if options.benchmark == "1":
			root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
			root.content_scale_size = Vector2i(int(options.width),int(options.height))
			root.scaling_3d_scale = 1.0
			root.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		Engine.max_fps = int(options.fps)
	call_deferred("run")

func canonical(v: Vector3) -> Vector3:
	return Vector3(-v.z,-v.x,v.y)

func run() -> void:
	var profile: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(options.profiles))[options.test]
	keys = profile.keys
	duration = float(profile.duration_s)
	if float(options.duration)>0:
		duration = float(options.duration)
	test_id = options.test + "_" + options.load + "_" + options.hz + "_" + options.fps
	if options.run_id != "":
		test_id = options.run_id
	var world := Node3D.new()
	root.add_child(world)
	if rendered and options.scenery == "1":
		var scenery = load("res://benchmark_scenery.glb").instantiate()
		scenery.rotation.y = PI/2
		world.add_child(scenery)
	box(world,Vector3(2000,0.4,2000),Vector3(0,-0.2,0),0.0,Color(0.25,0.27,0.29))
	# R20 geometric reference only; actual driven radius must be measured.
	if rendered:
		for i in range(80):
			var angle := float(i)*TAU/80.0
			box(world,Vector3(0.15,0.01,0.3),Vector3(20*cos(angle),0.01,20*sin(angle)),0,Color.YELLOW,false)
	if options.test == "T5":
		box(world,Vector3(8,0.3,20),Vector3(0,1.445,-40),0.16,Color(0.5,0.5,0.5))
		for i in range(6):
			box(world,Vector3(8,0.06,0.3),Vector3(0,0.03,-12-float(i)*1.5),0,Color(0.5,0.4,0.3))
		box(world,Vector3(0.4,0.12,0.4),Vector3(-0.76,0.06,-8),0,Color(0.6,0.4,0.3))
	car = Vehicle.new()
	car.telemetry_enabled = false
	var config: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/config/vehicle_lab.json"))
	if options.load == "low":
		var parts: Array = []
		for part in config.components:
			if part.id in ["car","driver"]:
				parts.append(part)
		config.components = parts
	car.configuration_override = config
	car.position = Vector3(0,0.2,0)
	world.add_child(car)
	assembly = Guard.inspect(car)
	if options.benchmark == "1":
		car.freeze = true
		car.position = Vector3.ZERO
		car.set_process(false)
		car.set_physics_process(false)
		for child in car.find_children("*","Node",true,false):
			child.set_process(false)
			child.set_physics_process(false)
	if not assembly.approved_assembly_loaded:
		push_error("Approved Yaris/rig/mice assembly missing")
		quit(2)
		return
	if options.load == "low":
		car.get_node("MastCollision").set_deferred("disabled",true)
		car.get_node("NestCollision").set_deferred("disabled",true)
		car.get_node("PirateRig").hide()
		car.get_node("BiancaLookout").hide()
	if rendered:
		var light := DirectionalLight3D.new()
		light.rotation_degrees = Vector3(-40,-30,0)
		light.shadow_enabled = true
		world.add_child(light)
		var env := WorldEnvironment.new()
		env.environment = Environment.new()
		env.environment.background_mode = Environment.BG_COLOR
		env.environment.background_color = Color(0.55,0.7,0.8)
		env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.environment.ambient_light_color = Color.WHITE
		env.environment.ambient_light_energy = 0.6
		if options.preset == "B":
			env.environment.ssao_enabled = true
			env.environment.ssil_enabled = true
			env.environment.ssr_enabled = true
		world.add_child(env)
		var camera := Camera3D.new()
		camera.name = "BenchCamera"
		car.add_child(camera)
		camera.position = Vector3(10,7,14)
		camera.look_at(car.global_position+Vector3(0,2.5,0))
		camera.current = true
	DirAccess.make_dir_recursive_absolute(options.out)
	file = FileAccess.open(options.out.path_join(test_id+".csv"),FileAccess.WRITE)
	file.store_csv_line(PackedStringArray(["run_id","time_s","physics_hz","render_fps","x_m","y_m","z_m","qw","qx","qy","qz","vx_m_s","vy_m_s","vz_m_s","wx_rad_s","wy_rad_s","wz_rad_s","ax_m_s2","ay_m_s2","az_m_s2","roll_rad","pitch_rad","yaw_rad","throttle","brake","steering_input","steering_rad","FL_N","FR_N","RL_N","RR_N","FL_compression_m","FR_compression_m","RL_compression_m","RR_compression_m","FL_contact","FR_contact","RL_contact","RR_contact","inverted"]))
	if rendered:
		frames_file = FileAccess.open(options.out.path_join(test_id+"_frames.csv"),FileAccess.WRITE)
		frames_file.store_line("elapsed_s,frame_ms")
	started_usec = Time.get_ticks_usec()
	last_render_usec = started_usec
	physics_frame.connect(step)
	process_frame.connect(render_step)

func box(world: Node3D, size: Vector3, at: Vector3, angle: float, color: Color, collision: bool = true) -> void:
	var body := StaticBody3D.new()
	body.position = at
	body.rotation.x = angle
	if collision:
		var shape := CollisionShape3D.new()
		var primitive := BoxShape3D.new()
		primitive.size = size
		shape.shape = primitive
		body.add_child(shape)
	if rendered:
		var mesh := MeshInstance3D.new()
		var primitive := BoxMesh.new()
		primitive.size = size
		mesh.mesh = primitive
		var material := StandardMaterial3D.new()
		material.albedo_color = color
		mesh.material_override = material
		body.add_child(mesh)
	world.add_child(body)

func input_at(t: float) -> Vector3:
	for i in range(1,keys.size()):
		if t <= float(keys[i][0]):
			var a: Array = keys[i-1]
			var b: Array = keys[i]
			var f := clampf((t-float(a[0]))/(float(b[0])-float(a[0])),0,1)
			return Vector3(float(a[1]),float(a[2]),float(a[3])).lerp(Vector3(float(b[1]),float(b[2]),float(b[3])),f)
	var last: Array = keys[-1]
	return Vector3(float(last[1]),float(last[2]),float(last[3]))

func step() -> void:
	if finished:
		return
	var dt := 1.0/float(Engine.physics_ticks_per_second)
	var command := input_at(elapsed)
	car.throttle = command.x
	car.braking = command.y
	car.steering_target = command.z
	# Signals observe the completed state from the preceding physics step.
	var p := canonical(car.global_position)
	var v := canonical(car.linear_velocity)
	var w := canonical(car.angular_velocity)
	var acceleration := (v-prior_v)/dt
	prior_v = v
	var c := Basis(Vector3(0,-1,0),Vector3(0,0,1),Vector3(-1,0,0))
	var b: Basis = c*car.global_basis*c.transposed()
	var q := b.get_rotation_quaternion()
	var roll := atan2(b.y.z,b.z.z)
	var pitch := asin(clampf(-b.x.z,-1,1))
	var yaw := atan2(b.x.y,b.x.x)
	clock_sample += dt
	if clock_sample >= 0.05-0.000001:
		clock_sample -= 0.05
		var row: Array = [test_id,elapsed,1.0/dt,Engine.get_frames_per_second() if rendered else 0,p.x,p.y,p.z,q.w,q.x,q.y,q.z,v.x,v.y,v.z,w.x,w.y,w.z,acceleration.x,acceleration.y,acceleration.z,roll,pitch,yaw,command.x,command.y,command.z,car.steering]
		for load in car.wheel_loads:
			row.append(load)
		for length in car.wheel_lengths:
			row.append(float(car.config.suspension.rest_length_m)-length)
		# Positive support is known; a zero-force ray hit is not exposed by production API.
		for load in car.wheel_loads:
			row.append(1 if load > 0 else 0)
		row.append(1 if car.global_basis.y.dot(Vector3.UP)<0 else 0)
		var strings := PackedStringArray()
		for value in row:
			strings.append(str(value))
		file.store_csv_line(strings)
		row_count += 1
	elapsed += dt
	var reached_end := float(Time.get_ticks_usec()-started_usec)/1e6 >= duration if options.benchmark == "1" else elapsed >= duration
	if reached_end:
		finished = true
		file.close()
		if frames_file:
			frames_file.close()
		var metadata := {"run_id":test_id,"status":"executed","physics_hz":Engine.physics_ticks_per_second,"rendered":rendered,"fps_cap":int(options.fps),"physics_steps":car.physics_frames,"simulated_s":elapsed,"wall_s":float(Time.get_ticks_usec()-started_usec)/1e6,"samples":row_count,"assembly":assembly,"mass_kg":car.mass,"com_godot_m":[car.center_of_mass.x,car.center_of_mass.y,car.center_of_mass.z],"contact_semantics":"positive normal support; not raw ray contact","canonical":"right handed X forward Y left Z up; quaternion wxyz; ZYX Euler","sample_phase":"preceding completed state; commands for next step","render_frames":frames.size(),"memory_static_bytes":Performance.get_monitor(Performance.MEMORY_STATIC),"video_memory_bytes":Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)}
		var meta := FileAccess.open(options.out.path_join(test_id+".json"),FileAccess.WRITE)
		metadata["physics_disabled_for_graphics"] = options.benchmark == "1"
		metadata["viewport_px"] = [root.get_texture().get_width(),root.get_texture().get_height()]
		metadata["scaling_3d_scale"] = root.scaling_3d_scale
		meta.store_string(JSON.stringify(metadata,"\t"))
		print("BENCH_COMPLETE ",JSON.stringify(metadata))
		quit(0)

func render_step() -> void:
	if not rendered or finished:
		return
	var now_usec := Time.get_ticks_usec()
	var wall_ms := float(now_usec-last_render_usec)/1000.0
	last_render_usec = now_usec
	if elapsed > 5.0:
		var ms := wall_ms if options.benchmark == "1" else root.get_process_delta_time()*1000.0
		frames.append(ms)
		frames_file.store_line(str(float(Time.get_ticks_usec()-started_usec)/1e6)+","+str(ms))
	var capture_at := 65.0 if options.benchmark == "1" else 8.0
	if elapsed > capture_at and not screenshot_done:
		screenshot_done = true
		capture.call_deferred()

func capture() -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(options.out.path_join(test_id+".png"))
