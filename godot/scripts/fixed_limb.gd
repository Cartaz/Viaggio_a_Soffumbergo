class_name FixedLimb
extends RefCounted
## Analytic two-link IK; unreachable targets stay reported as unreachable.


static func solve(
	root: Vector3, target: Vector3, upper: float, lower: float, pole: Vector3
) -> Dictionary:
	assert(upper > 0.0 and lower > 0.0)
	var offset := target - root
	var requested := offset.length()
	var direction := offset.normalized() if requested > 0.000001 else Vector3.DOWN
	var distance := clampf(requested, absf(upper - lower) + 0.000001, upper + lower - 0.000001)
	var bend := pole - direction * pole.dot(direction)
	if bend.length_squared() < 0.000001:
		bend = Vector3.RIGHT - direction * direction.x
	if bend.length_squared() < 0.000001:
		bend = Vector3.FORWARD - direction * direction.z
	bend = bend.normalized()
	var along := (upper * upper - lower * lower + distance * distance) / (2.0 * distance)
	var height := sqrt(maxf(0.0, upper * upper - along * along))
	var elbow := root + direction * along + bend * height
	var end := root + direction * distance
	return {
		"root": root,
		"joint": elbow,
		"end": end,
		"reachable": requested >= absf(upper - lower) and requested <= upper + lower,
		"error_m": target.distance_to(end)
	}


static func segment_basis(a: Vector3, b: Vector3) -> Basis:
	return Basis(Quaternion(Vector3.UP, (b - a).normalized()))
