class_name MouseCharacter
extends Node3D
## Original Blender sculpt with continuous weighted coat, limbs and tail; proportions under review.
## One uniform scale on this root. All bone poses keep orthonormal bases.

const LIMBS := ["fore_left", "fore_right", "hind_left", "hind_right"]
static var palette_meshes: Dictionary = {}
var coat_color := Color("79838d")
var rig: Dictionary
var skeleton: Skeleton3D
var bones: Dictionary = {}
var attachments: Dictionary = {}
var fur_groups: Array[Node3D] = []
var debug_groups: Array[Node3D] = []
var chains: Dictionary = {}
var last_targets: Dictionary = {}
var max_reach_error := 0.0
var all_reachable := true
var mesh_axes := Basis.IDENTITY
var hand_rig: Dictionary
var finger_tips: Dictionary = {}
var tail_visual: MeshInstance3D
var tail_pitch := INF


func _ready() -> void:
	rig = JSON.parse_string(
		FileAccess.get_file_as_string("res://data/config/mouse_rig_legacy.json")
	)
	hand_rig = JSON.parse_string(
		FileAccess.get_file_as_string("res://data/config/mouse_hand_rig.json")
	)
	scale = Vector3.ONE * float(rig.uniform_scale)
	var model: Node3D = load("res://godot/assets/characters/soffumbergo_mouse.glb").instantiate()
	add_child(model)
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	for index in range(skeleton.get_bone_count()):
		var label := skeleton.get_bone_name(index)
		bones[label] = index
		var attachment := BoneAttachment3D.new()
		attachment.bone_name = label
		skeleton.add_child(attachment)
		attachments[label] = attachment
	for node in model.find_children("*", "MeshInstance3D", true, false):
		_apply_palette(node)
		fur_groups.append(node)
		if "Whisker" in node.name:
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for surface in range(node.mesh.get_surface_count()):
			var material = node.mesh.surface_get_material(surface)
			if material is StandardMaterial3D:
				material.cull_mode = BaseMaterial3D.CULL_BACK
	mesh_axes = skeleton.get_bone_global_rest(bones.body).basis
	tail_visual = MeshInstance3D.new()
	tail_visual.material_override = RigVisuals.material(Color("ce957d"))
	add_child(tail_visual)
	fur_groups.append(tail_visual)
	_build_debug()
	pose(0.0, standing_targets())
	show_skeleton(false)


func _apply_palette(instance: MeshInstance3D) -> void:
	var original := instance.mesh
	var coat := false
	for surface in range(original.get_surface_count()):
		var material := original.surface_get_material(surface)
		coat = coat or (material != null and material.resource_name == "Chestnut coat")
	if not coat:
		return
	var key := "%d_%s" % [original.get_instance_id(), coat_color.to_html()]
	if not palette_meshes.has(key):
		var replacement := ArrayMesh.new()
		for surface in range(original.get_surface_count()):
			var arrays := original.surface_get_arrays(surface)
			var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
			for index in range(colors.size()):
				var variation := clampf(colors[index].r / 0.245, 0.8, 1.4)
				colors[index] = Color(variation, variation, variation, colors[index].a)
			arrays[Mesh.ARRAY_COLOR] = colors
			replacement.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			var material: StandardMaterial3D = original.surface_get_material(surface).duplicate()
			material.albedo_color = coat_color
			replacement.surface_set_material(surface, material)
		palette_meshes[key] = replacement
	instance.mesh = palette_meshes[key]


func standing_targets(phase := 0.0, walking := false) -> Dictionary:
	var targets := {}
	for index in range(4):
		var fore := index < 2
		var side := -1.0 if index % 2 == 0 else 1.0
		var angle := phase + (PI if index % 2 else 0.0)
		if fore:
			targets[LIMBS[index]] = Vector3(side * 0.135, 0.045, -0.218)
		else:
			var stride := 0.035 * cos(angle) if walking else 0.0
			var lift := maxf(0.0, sin(angle)) * 0.025 if walking else 0.0
			targets[LIMBS[index]] = Vector3(side * 0.11, -0.22 + lift, -0.025 + stride)
	return targets


func pose(
	pitch: float,
	targets: Dictionary,
	head_turn := 0.0,
	grip := 0.0,
	wheel_turn := 0.0,
	wheel_radius := 0.105,
	paw_frames: Dictionary = {}
) -> void:
	var body_basis := Basis(Vector3.RIGHT, pitch)
	_set_pose(bones.body, Transform3D(body_basis, Vector3.ZERO))
	_set_pose(
		bones.head,
		Transform3D(body_basis * Basis(Vector3.UP, head_turn), body_basis * Vector3(0, 0.28, -0.02))
	)
	max_reach_error = 0.0
	all_reachable = true
	last_targets = targets.duplicate()
	for index in range(4):
		var fore := index < 2
		var side := -1.0 if index % 2 == 0 else 1.0
		var limb: String = LIMBS[index]
		var shoulder := (
			body_basis
			* Vector3(
				side * (0.15 if fore else 0.11), 0.13 if fore else -0.08, -0.065 if fore else 0.035
			)
		)
		var upper := float(rig.segments_m.upper_forelimb if fore else rig.segments_m.upper_hindlimb)
		var lower := float(rig.segments_m.lower_forelimb if fore else rig.segments_m.lower_hindlimb)
		var pole := body_basis * (Vector3(side, -0.2, 0.1) if fore else Vector3.FORWARD)
		var solved := FixedLimb.solve(shoulder, targets[limb], upper, lower, pole)
		chains[limb] = solved
		max_reach_error = maxf(max_reach_error, float(solved.error_m))
		all_reachable = all_reachable and solved.reachable
		_set_pose(
			bones[limb + "_upper"],
			Transform3D(FixedLimb.segment_basis(shoulder, solved.joint), shoulder)
		)
		_set_pose(
			bones[limb + "_lower"],
			Transform3D(FixedLimb.segment_basis(solved.joint, solved.end), solved.joint)
		)
		var paw_basis := Basis.IDENTITY
		if not fore:
			paw_basis = paw_frames.get(limb, Basis.IDENTITY)
		if fore:
			paw_basis = Basis(Vector3.BACK, -side * PI * 0.5 * grip)
			paw_basis = Basis(Vector3.FORWARD, wheel_turn * grip) * paw_basis
		_set_pose(bones[limb + "_paw"], Transform3D(paw_basis, solved.end))
		if fore:
			_pose_hand(limb, paw_basis, solved.end, grip, wheel_radius / float(rig.uniform_scale))
	var points := _tail_points(absf(pitch) > 0.01)
	for i in range(4):
		var a: Vector3 = body_basis * points[i]
		var b: Vector3 = body_basis * points[i + 1]
		_set_pose(bones["tail_%d" % i], Transform3D(FixedLimb.segment_basis(a, b), a))
	if not is_equal_approx(pitch, tail_pitch):
		var transformed: Array[Vector3] = []
		for point in points:
			transformed.append(body_basis * point)
		tail_visual.mesh = RigVisuals.tail_mesh(transformed)
		tail_pitch = pitch


func _pose_hand(limb: String, basis: Basis, wrist: Vector3, grip: float, radius: float) -> void:
	var definition: Dictionary = hand_rig.hands[limb]
	var tips: Array[Vector3] = []
	for finger in definition.fingers:
		var local := FitLayout.vector(finger.base_m)
		var position := wrist + basis * local
		var accumulated := 0.0
		var circle_y := -0.023 + sqrt(radius * radius - local.x * local.x) - radius
		var distance := Vector2(local.y - circle_y, local.z + 0.042).length()
		var start := atan2(-(local.z + 0.042), local.y - circle_y)
		for i in range(3):
			var length_m := float(finger.lengths_m[i])
			var arc := 2.0 * asin(clampf(length_m / (2.0 * distance), 0.0, 0.99))
			var angle := -(start + accumulated + arc * 0.5) * grip - 0.10 * (1.0 - grip)
			var segment_basis := basis * Basis(Vector3.RIGHT, angle)
			_set_pose(bones[finger.bones[i]], Transform3D(segment_basis, position))
			position += segment_basis * Vector3.FORWARD * length_m
			accumulated += arc
		tips.append(position)
	finger_tips[limb] = tips
	var thumb: Dictionary = definition.thumb
	var anchor := FitLayout.vector(thumb.base_m)
	var a := FitLayout.vector(thumb.vectors_m[0])
	var b := FitLayout.vector(thumb.vectors_m[1])
	var target := anchor + a + b
	target = target.lerp(Vector3(-float(definition.side) * 0.012, -0.027, -0.020), grip)
	var solved := FixedLimb.solve(anchor, target, a.length(), b.length(), Vector3.FORWARD)
	_set_pose(
		bones[thumb.bones[0]],
		Transform3D(
			basis * Basis(Quaternion(a.normalized(), (solved.joint - anchor).normalized())),
			wrist + basis * anchor
		)
	)
	_set_pose(
		bones[thumb.bones[1]],
		Transform3D(
			basis * Basis(Quaternion(b.normalized(), (solved.end - solved.joint).normalized())),
			wrist + basis * solved.joint
		)
	)


func _set_pose(index: int, transform: Transform3D) -> void:
	# glTF preserves Blender joint axes; rotate skin axes without moving IK origins.
	transform.basis = transform.basis * mesh_axes
	skeleton.set_bone_global_pose(index, transform)


func show_skeleton(enabled: bool) -> void:
	for group in fur_groups:
		group.visible = not enabled
	for group in debug_groups:
		group.visible = enabled


func _group(bone: String, debug := false) -> Node3D:
	var group := Node3D.new()
	attachments[bone].add_child(group)
	if debug:
		debug_groups.append(group)
	else:
		fur_groups.append(group)
	return group


func _build_debug() -> void:
	var debug := RigVisuals.material(Color("5fe1dc"))
	var shine := RigVisuals.material(Color("fff6d8"))
	for index in range(4):
		var fore := index < 2
		var limb: String = LIMBS[index]
		var upper := float(rig.segments_m.upper_forelimb if fore else rig.segments_m.upper_hindlimb)
		var lower := float(rig.segments_m.lower_forelimb if fore else rig.segments_m.lower_hindlimb)
		for segment in ["upper", "lower"]:
			var length := upper if segment == "upper" else lower
			var wire := _group(limb + "_" + segment, true)
			RigVisuals.rod(
				wire, Vector3.ZERO, mesh_axes.inverse() * Vector3.UP * length, 0.006, debug
			)
			RigVisuals.ellipsoid(wire, Vector3.ONE * 0.012, Vector3.ZERO, shine)
		RigVisuals.ellipsoid(_group(limb + "_paw", true), Vector3.ONE * 0.016, Vector3.ZERO, debug)
	RigVisuals.ellipsoid(_group("head", true), Vector3(0.10, 0.12, 0.10), Vector3.ZERO, debug)


func _tail_points(seated := false) -> Array[Vector3]:
	var directions: Array[Vector3] = [
		Vector3(-0.07, -0.06, 0.092),
		Vector3(-0.10, -0.02, 0.092),
		Vector3(-0.12, 0.05, 0.0),
		Vector3(-0.05, 0.03, -0.091)
	]
	if seated:
		directions = [
			Vector3(-0.11, -0.01, 0.068),
			Vector3(-0.135, 0.02, 0.012),
			Vector3(-0.095, -0.07, -0.05),
			Vector3(0.04, -0.04, -0.09)
		]
	var lengths := [0.13, sqrt(0.0189), 0.13, sqrt(0.0117)]
	var points: Array[Vector3] = [Vector3(0, -0.10, 0.12)]
	for i in range(4):
		points.append(points.back() + directions[i].normalized() * lengths[i])
	return points
