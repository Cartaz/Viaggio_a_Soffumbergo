extends SceneTree
## Sample the actual deformed vertices, not just the IK contact centres.

var failures: Array[String] = []
var checks := 0
var minimum_coat_clearance := INF
var minimum_hand_clearance := INF
var minimum_tail_deck_clearance := INF


func _initialize() -> void:
	call_deferred("run_bench")


func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition and not failures.has(message):
		failures.append(message)
		push_error(message)


func sample_skin(instance: MeshInstance3D, actor: MouseCharacter, stride: int) -> Array[Vector3]:
	var samples: Array[Vector3] = []
	var transforms: Array[Transform3D] = []
	for index in range(instance.skin.get_bind_count()):
		var name := instance.skin.get_bind_name(index)
		var bone := (
			actor.skeleton.find_bone(name) if name != &"" else instance.skin.get_bind_bone(index)
		)
		transforms.append(
			(
				actor.skeleton.global_transform
				* actor.skeleton.get_bone_global_pose(bone)
				* instance.skin.get_bind_pose(index)
			)
		)
	for surface in range(instance.mesh.get_surface_count()):
		var arrays := instance.mesh.surface_get_arrays(surface)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var joints: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
		for index in range(0, vertices.size(), stride):
			var position := Vector3.ZERO
			for influence in range(4):
				var slot := index * 4 + influence
				position += (transforms[joints[slot]] * vertices[index]) * weights[slot]
			samples.append(position)
	return samples


func inspect_driver(lab: Node3D) -> void:
	var center := FitLayout.vector(lab.layout.wheel_center_m)
	var radius := float(lab.layout.wheel_radius_m)
	for group in lab.driver.fur_groups:
		var instance := group as MeshInstance3D
		if instance == null or instance.skin == null:
			continue
		var hand := "fore_" in instance.name and "paw" in instance.name
		var clearance := INF
		for point in sample_skin(instance, lab.driver, 12 if hand else 32):
			var offset := point - center
			var distance := (
				Vector2(Vector2(offset.x, offset.y).length() - radius, offset.z).length() - 0.014
			)
			clearance = minf(clearance, distance)
		if hand:
			minimum_hand_clearance = minf(minimum_hand_clearance, clearance)
			check(clearance >= -0.002, "Finger surface penetrates the wheel rim by more than 2 mm")
		else:
			minimum_coat_clearance = minf(minimum_coat_clearance, clearance)
			check(clearance >= 0.003, "Wheel rim intersects coat or face")
	for limb in ["fore_left", "fore_right"]:
		var hand: Dictionary = lab.driver.hand_rig.hands[limb]
		var palm: Transform3D = lab.driver.skeleton.get_bone_global_pose(
			lab.driver.bones[limb + "_paw"]
		)
		var basis: Basis = palm.basis * lab.driver.mesh_axes.inverse()
		var wanted := Basis(Vector3.FORWARD, lab.steering) * Vector3(float(hand.side), 0, 0)
		check(basis.y.dot(wanted) > 0.9999, "Palm orientation stopped following steering")
		for finger in hand.fingers:
			for index in range(2):
				var a: Vector3 = (
					lab
					. driver
					. skeleton
					. get_bone_global_pose(lab.driver.bones[finger.bones[index]])
					. origin
				)
				var b: Vector3 = (
					lab
					. driver
					. skeleton
					. get_bone_global_pose(lab.driver.bones[finger.bones[index + 1]])
					. origin
				)
				check(
					absf(a.distance_to(b) - float(finger.lengths_m[index])) < 0.00001,
					"Finger bone stretched"
				)


func inspect_tail(actor: MouseCharacter, layout: Dictionary) -> void:
	var vertices: PackedVector3Array = actor.tail_visual.mesh.surface_get_arrays(0)[
		Mesh.ARRAY_VERTEX
	]
	for vertex in vertices:
		var world := actor.to_global(vertex)
		minimum_tail_deck_clearance = minf(
			minimum_tail_deck_clearance, world.y - float(layout.deck_top_y_m)
		)
		check(world.y >= float(layout.deck_top_y_m) + 0.002, "Tail crosses coffa deck")
		for x in [-0.56, 0.56]:
			for z in [-0.56, 0.56]:
				check(
					Vector2(world.x - x, world.z - z).length() > 0.028,
					"Tail crosses a railing post"
				)
		check(Vector2(world.x, world.z).length() > 0.10, "Tail crosses mast")
	var points := actor._tail_points()
	var lengths := [0.13, sqrt(0.0189), 0.13, sqrt(0.0117)]
	for index in range(4):
		check(
			absf(points[index].distance_to(points[index + 1]) - lengths[index]) < 0.000001,
			"Tail segment stretched"
		)


func run_bench() -> void:
	var lab = load("res://godot/scenes/character_fit.tscn").instantiate()
	root.add_child(lab)
	current_scene = lab
	lab.automatic = false
	lab.set_process(false)
	for steering in [-0.35, 0.0, 0.35]:
		for throttle in [0.0, 1.0]:
			for brake in [0.0, 1.0]:
				lab.update_fit(steering, throttle, brake)
				inspect_driver(lab)
	inspect_tail(lab.passenger, lab.layout)
	for limb in ["fore_left", "fore_right"]:
		var definition: Dictionary = lab.driver.hand_rig.hands[limb]
		check(
			float(definition.thumb.base_m[0]) * float(definition.side) < 0,
			"Thumb is on lateral side"
		)
	var report := {
		"passed": failures.is_empty(),
		"checks": checks,
		"failures": failures,
		"driver_poses": 12,
		"minimum_coat_wheel_clearance_m": minimum_coat_clearance,
		"minimum_hand_wheel_clearance_m": minimum_hand_clearance,
		"minimum_tail_deck_clearance_m": minimum_tail_deck_clearance,
		"scope":
		"Sampled surfaces at 12 control extremes, finger lengths and tail; not collision physics"
	}
	var output := FileAccess.open(
		"res://reports/character_contacts_validation.json", FileAccess.WRITE
	)
	output.store_string(JSON.stringify(report, "\t") + "\n")
	print("CHARACTER CONTACTS BENCH: ", JSON.stringify(report))
	quit(0 if failures.is_empty() else 1)
