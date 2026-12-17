extends SceneTree
## Verify imported rest axes and actual vertex weights, including glTF conversion.

var failures: Array[String] = []
var checks := 0


func check(condition: bool, label: String) -> void:
	checks += 1
	if not condition:
		failures.append(label)
		push_error(label)


func _initialize() -> void:
	call_deferred("inspect_asset")


func inspect_asset() -> void:
	var model = load("res://godot/assets/characters/soffumbergo_mouse.glb").instantiate()
	root.add_child(model)
	var skeleton: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	var hand_rig: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string("res://data/config/mouse_hand_rig.json")
	)
	var canonical: Dictionary = hand_rig.canonical
	var axes := skeleton.get_bone_global_rest(skeleton.find_bone("body")).basis
	check(skeleton.get_bone_count() == 46, "Imported rig must contain 46 bones including digits")
	for i in range(skeleton.get_bone_count()):
		var label := skeleton.get_bone_name(i)
		var reference: Dictionary = canonical[label]
		var columns: Array = reference.basis_columns
		var wanted := (
			Basis(
				FitLayout.vector(columns[0]),
				FitLayout.vector(columns[1]),
				FitLayout.vector(columns[2])
			)
			* axes
		)
		var rest := skeleton.get_bone_global_rest(i)
		check(
			rest.origin.distance_to(FitLayout.vector(reference.origin)) < 0.00001,
			label + " rest position"
		)
		check(
			(
				(
					rest.basis.x.distance_to(wanted.x)
					+ rest.basis.y.distance_to(wanted.y)
					+ rest.basis.z.distance_to(wanted.z)
				)
				< 0.0001
			),
			label + " rest axes disagree with runtime skin correction"
		)
	var vertex_count := 0
	var max_weight_error := 0.0
	var meshes: Array[Node] = model.find_children("*", "MeshInstance3D", true, false)
	for instance in meshes:
		check(not "incisor" in instance.name.to_lower(), "Teeth must not be present")
		check(instance.skin != null, "Unbound character mesh: " + instance.name)
		for surface in range(instance.mesh.get_surface_count()):
			var arrays: Array = instance.mesh.surface_get_arrays(surface)
			var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
			var joints: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
			if "paw" in instance.name.to_lower():
				inspect_laterality(instance.name, vertices, canonical)
			if "exposed" in instance.name.to_lower():
				var center_x := 0.061 if vertices[0].x > 0 else -0.061
				var outside := 0
				for vertex in vertices:
					var aperture := (
						pow((vertex.x - center_x) / 0.0315, 2) + pow((vertex.y - 0.331) / 0.0375, 2)
					)
					if aperture > 1.0001:
						outside += 1
				check(outside == 0, "Sclera extends outside the eyelid aperture")
			check(weights.size() == vertices.size() * 4, "Expected four influences per vertex")
			var invalid := 0
			for vertex in range(vertices.size()):
				var total := 0.0
				for influence in range(4):
					var index := vertex * 4 + influence
					total += weights[index]
					if weights[index] < 0 or joints[index] >= instance.skin.get_bind_count():
						invalid += 1
				max_weight_error = maxf(max_weight_error, absf(total - 1.0))
			check(invalid == 0, "Invalid skin influence: " + instance.name)
			vertex_count += vertices.size()
	check(max_weight_error < 0.0001, "Skin weights are not normalized")
	var report := {
		"passed": failures.is_empty(),
		"checks": checks,
		"failures": failures,
		"vertices": vertex_count,
		"meshes": meshes.size(),
		"bones": skeleton.get_bone_count(),
		"max_weight_sum_error": max_weight_error,
		"scope":
		"Imported mesh binding and rest axes; visual likeness remains a review of rendered views"
	}
	var output := FileAccess.open("res://reports/mouse_asset_validation.json", FileAccess.WRITE)
	output.store_string(JSON.stringify(report, "\t") + "\n")
	print("MOUSE ASSET BENCH: ", JSON.stringify(report))
	quit(0 if failures.is_empty() else 1)


func inspect_laterality(label: String, vertices: PackedVector3Array, canonical: Dictionary) -> void:
	var limb := "fore_" if "fore_" in label else "hind_"
	limb += "left" if "left" in label else "right"
	var side := -1.0 if "left" in label else 1.0
	var wrist := FitLayout.vector(canonical[limb + "_paw"].origin)
	var medial := 0.0
	var lateral := 0.0
	var medial_toe := INF
	var lateral_toe := INF
	for vertex in vertices:
		var x := (vertex.x - wrist.x) * side
		medial = maxf(medial, -x)
		lateral = maxf(lateral, x)
		if x < 0:
			medial_toe = minf(medial_toe, vertex.z)
		else:
			lateral_toe = minf(lateral_toe, vertex.z)
	if "fore_" in limb:
		check(medial > lateral + 0.012, "Hand thumb geometry is on the wrong side")
	else:
		check(medial_toe < lateral_toe - 0.006, "Foot hallux geometry is on the wrong side")
