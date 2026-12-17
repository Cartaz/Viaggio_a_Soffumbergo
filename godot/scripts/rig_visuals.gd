class_name RigVisuals
extends RefCounted
## Original primitive geometry for the character fitting bench.


static func material(color: Color, roughness := 0.8) -> StandardMaterial3D:
	var result := StandardMaterial3D.new()
	result.albedo_color = color
	result.roughness = roughness
	return result


static func tail_mesh(control: Array[Vector3]) -> ArrayMesh:
	var centers: Array[Vector3] = []
	for i in range(control.size() - 1):
		var a := control[maxi(0, i - 1)]
		var b := control[i]
		var c := control[i + 1]
		var d := control[mini(control.size() - 1, i + 2)]
		for j in range(16):
			var t := float(j) / 16.0
			centers.append(
				(
					0.5
					* (
						2 * b
						+ (-a + c) * t
						+ (2 * a - 5 * b + 4 * c - d) * t * t
						+ (-a + 3 * b - 3 * c + d) * t * t * t
					)
				)
			)
	centers.append(control.back())
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var indices := PackedInt32Array()
	var previous := Vector3.RIGHT
	var sides := 16
	for i in range(centers.size()):
		var direction := (
			(centers[mini(i + 1, centers.size() - 1)] - centers[maxi(0, i - 1)]).normalized()
		)
		var across := (previous - direction * previous.dot(direction)).normalized()
		if across.length_squared() < 0.5:
			across = direction.cross(Vector3.UP).normalized()
		var second := direction.cross(across).normalized()
		previous = across
		var progress := float(i) / (centers.size() - 1)
		var radius := 0.012 * pow(1.0 - progress, 0.7) + 0.0004
		for j in range(sides):
			var angle := TAU * j / sides
			var normal := across * cos(angle) + second * sin(angle)
			vertices.append(centers[i] + normal * radius)
			normals.append(normal)
	for i in range(centers.size() - 1):
		for j in range(sides):
			var a := i * sides + j
			var b := i * sides + (j + 1) % sides
			indices.append_array(PackedInt32Array([a, a + sides, b, b, a + sides, b + sides]))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = indices
	var result := ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return result


static func ellipsoid(parent: Node3D, radii: Vector3, at: Vector3, mat: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = 1.0
	mesh.height = 2.0
	mesh.radial_segments = 32
	mesh.rings = 20
	node.mesh = mesh
	node.scale = radii
	node.position = at
	node.material_override = mat
	parent.add_child(node)
	return node


static func box(parent: Node3D, size: Vector3, at: Vector3, mat: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.position = at
	node.material_override = mat
	parent.add_child(node)
	return node


static func rod(
	parent: Node3D, a: Vector3, b: Vector3, radius: float, mat: Material
) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius * 0.85
	mesh.bottom_radius = radius
	mesh.height = a.distance_to(b)
	mesh.radial_segments = 16
	node.mesh = mesh
	node.position = (a + b) * 0.5
	if a.distance_to(b) > 0.00001:
		node.basis = Basis(Quaternion(Vector3.UP, (b - a).normalized()))
	node.material_override = mat
	parent.add_child(node)
	return node
