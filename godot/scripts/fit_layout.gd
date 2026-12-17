class_name FitLayout
extends RefCounted
## Candidate custom controls, not dimensions measured from a factory cabin.


static func load_layout() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/config/character_fit.json"))


static func vector(values: Array) -> Vector3:
	return Vector3(float(values[0]), float(values[1]), float(values[2]))


static func wheel_contact(layout: Dictionary, side: float, steering: float) -> Vector3:
	return (
		vector(layout.wheel_center_m)
		+ Basis(Vector3.FORWARD, steering) * Vector3(side * float(layout.wheel_radius_m), 0, 0)
	)


static func pedal_parts(
	layout: Dictionary, rig: Dictionary, side: float, amount: float
) -> Dictionary:
	var input_length := 0.20
	var output_length := input_length / float(rig.mechanics.pedal_lever_ratio)
	var angle := asin(float(rig.mechanics.pedal_extension_travel_m) / input_length) * amount
	var rotation := Basis(Vector3.RIGHT, angle)
	var x := float(layout.driver_root_m[0]) + side * 0.13 * float(rig.uniform_scale)
	var a := Vector3(x, layout.pedal_rest_y_m, float(layout.pedal_rest_z_m) - input_length)
	var b := Vector3(x, layout.pedal_original_y_m, float(layout.pedal_original_z_m) - output_length)
	var short_arm := rotation * Vector3(0, 0, output_length)
	return {
		"pivot_a": a,
		"pivot_b": b,
		"input": a + rotation * Vector3(0, 0, input_length),
		"coupling_a": a + short_arm,
		"output": b + short_arm,
		"input_length": input_length,
		"output_length": output_length,
		"pushrod_length": a.distance_to(b),
		"angle": angle
	}


static func driver_targets(
	actor: MouseCharacter, layout: Dictionary, steering: float, throttle: float, brake: float
) -> Dictionary:
	var sole_offset := Vector3.UP * (0.009 + 0.014 * float(actor.rig.uniform_scale))
	return {
		"fore_left":
		actor.to_local(wheel_wrist(layout, -1, steering, float(actor.rig.uniform_scale))),
		"fore_right":
		actor.to_local(wheel_wrist(layout, 1, steering, float(actor.rig.uniform_scale))),
		"hind_left":
		actor.to_local(
			(
				pedal_parts(layout, actor.rig, -1, brake).input
				+ (
					Basis(Vector3.RIGHT, pedal_parts(layout, actor.rig, -1, brake).angle)
					* sole_offset
				)
			)
		),
		"hind_right":
		actor.to_local(
			(
				pedal_parts(layout, actor.rig, 1, throttle).input
				+ (
					Basis(Vector3.RIGHT, pedal_parts(layout, actor.rig, 1, throttle).angle)
					* sole_offset
				)
			)
		)
	}


static func wheel_wrist(
	layout: Dictionary, side: float, steering: float, scale_m: float
) -> Vector3:
	var outward := Basis(Vector3.FORWARD, steering) * Vector3(side, 0, 0)
	return (
		wheel_contact(layout, side, steering)
		+ outward * 0.023 * scale_m
		+ Vector3.BACK * 0.042 * scale_m
	)
