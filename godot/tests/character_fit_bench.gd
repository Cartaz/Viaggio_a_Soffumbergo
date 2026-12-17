extends SceneTree
## Verify actual Skeleton3D poses and rigid control links, not just IK algebra.

var checks := 0
var failures: Array[String] = []
var max_bone_error := 0.0
var max_contact_error := 0.0
var max_mechanism_error := 0.0


func _initialize() -> void:
	call_deferred("run_bench")


func check(condition: bool, label: String) -> void:
	checks += 1
	if not condition and not failures.has(label):
		failures.append(label)
		push_error(label)


func inspect_actor(actor: MouseCharacter) -> void:
	check(actor.all_reachable, "Unreachable contact in designed pose")
	check(
		actor.scale.is_equal_approx(Vector3.ONE * float(actor.rig.uniform_scale)),
		"Nonuniform root scale"
	)
	for index in range(actor.skeleton.get_bone_count()):
		var bone: Transform3D = actor.skeleton.get_bone_global_pose(index)
		check(bone.basis.get_scale().is_equal_approx(Vector3.ONE), "Bone scaling/stretch")
	for index in range(4):
		var fore := index < 2
		var limb: String = MouseCharacter.LIMBS[index]
		var upper := actor.skeleton.get_bone_global_pose(actor.bones[limb + "_upper"]).origin
		var lower := actor.skeleton.get_bone_global_pose(actor.bones[limb + "_lower"]).origin
		var paw := actor.skeleton.get_bone_global_pose(actor.bones[limb + "_paw"]).origin
		var wanted_upper := float(
			actor.rig.segments_m.upper_forelimb if fore else actor.rig.segments_m.upper_hindlimb
		)
		var wanted_lower := float(
			actor.rig.segments_m.lower_forelimb if fore else actor.rig.segments_m.lower_hindlimb
		)
		var bone_error := maxf(
			absf(upper.distance_to(lower) - wanted_upper),
			absf(lower.distance_to(paw) - wanted_lower)
		)
		max_bone_error = maxf(max_bone_error, bone_error)
		check(bone_error < 0.00001, "Actual bone segment changed length")
		var target: Vector3 = actor.last_targets[limb]
		var contact_error := actor.to_global(paw).distance_to(actor.to_global(target))
		max_contact_error = maxf(max_contact_error, contact_error)
		check(contact_error < 0.00001, "Actual Skeleton3D paw missed contact")


func run_bench() -> void:
	var scene: PackedScene = load("res://godot/scenes/character_fit.tscn")
	var lab = scene.instantiate()
	root.add_child(lab)
	current_scene = lab
	lab.automatic = false
	lab.set_process(false)
	var rest_export := {}
	for name in lab.walker.bones:
		var rest: Transform3D = lab.walker.skeleton.get_bone_global_pose(lab.walker.bones[name])
		rest_export[name] = {
			"origin": [rest.origin.x, rest.origin.y, rest.origin.z],
			"basis_columns":
			[
				[rest.basis.x.x, rest.basis.x.y, rest.basis.x.z],
				[rest.basis.y.x, rest.basis.y.y, rest.basis.y.z],
				[rest.basis.z.x, rest.basis.z.y, rest.basis.z.z]
			]
		}
	var rest_file := FileAccess.open("res://reports/mouse_rest_pose.json", FileAccess.WRITE)
	rest_file.store_string(JSON.stringify(rest_export, "\t") + "\n")
	rest_file.close()
	for steering in [-0.35, 0.0, 0.35]:
		for throttle in [0.0, 0.5, 1.0]:
			for brake in [0.0, 0.5, 1.0]:
				lab.update_fit(steering, throttle, brake)
				inspect_actor(lab.driver)
				inspect_actor(lab.passenger)
	for i in range(120):
		lab.walker.pose(0.0, lab.walker.standing_targets(TAU * i / 120.0, true))
		inspect_actor(lab.walker)
		var amount := float(i) / 119.0
		for side in [-1, 1]:
			var parts := FitLayout.pedal_parts(lab.layout, lab.driver.rig, side, amount)
			var error := maxf(
				absf(parts.pivot_a.distance_to(parts.input) - parts.input_length),
				absf(parts.pivot_b.distance_to(parts.output) - parts.output_length)
			)
			error = maxf(
				error, absf(parts.coupling_a.distance_to(parts.output) - parts.pushrod_length)
			)
			max_mechanism_error = maxf(max_mechanism_error, error)
			check(error < 0.000001, "Pedal linkage telescoped")
	var too_far := FixedLimb.solve(Vector3.ZERO, Vector3(1, 0, 0), 0.10, 0.09, Vector3.UP)
	check(not too_far.reachable, "Unreachable IK target silently accepted")
	check(too_far.end.length() <= 0.19, "Unreachable IK target stretched the chain")
	var too_near := FixedLimb.solve(Vector3.ZERO, Vector3.ZERO, 0.10, 0.09, Vector3.UP)
	check(not too_near.reachable, "Inner unreachable region silently accepted")
	check(
		absf(too_near.root.distance_to(too_near.joint) - 0.10) < 0.00001,
		"Inner IK changed upper length"
	)
	check(
		absf(too_near.joint.distance_to(too_near.end) - 0.09) < 0.00001,
		"Inner IK changed lower length"
	)
	lab.update_fit(0.0, 0.0, 0.0)
	var left := FitLayout.pedal_parts(lab.layout, lab.driver.rig, -1, 1.0)
	var left_rest := FitLayout.pedal_parts(lab.layout, lab.driver.rig, -1, 0.0)
	check(absf(left_rest.input.y - left.input.y - 0.04) < 0.000001, "Extension travel is not 4 cm")
	check(
		absf(left_rest.output.y - left.output.y - 0.02) < 0.000001,
		"Original pedal travel is not 2 cm"
	)
	check(
		lab.driver.skeleton.get_bone_count() == lab.walker.skeleton.get_bone_count(),
		"Different rig for driving and walking"
	)
	var result := {
		"passed": failures.is_empty(),
		"checks": checks,
		"failures": failures,
		"bones_per_character": lab.driver.skeleton.get_bone_count(),
		"uniform_scale": lab.driver.rig.uniform_scale,
		"max_bone_length_error_m": max_bone_error,
		"max_paw_contact_error_m": max_contact_error,
		"max_mechanism_length_error_m": max_mechanism_error,
		"scope":
		"Sculpted character rig fit only; not likeness, collisions or physical occupant validation"
	}
	var output := FileAccess.open("res://reports/character_fit_validation.json", FileAccess.WRITE)
	output.store_string(JSON.stringify(result, "\t") + "\n")
	output.close()
	print("CHARACTER FIT BENCH: ", JSON.stringify(result))
	quit(0 if failures.is_empty() else 1)
