"""Original sculpted, skinned character; Emile is a proportion reference only.

Blender 4.5: --background --factory-startup --python tools/blender/build_mouse.py
All modelling coordinates below are Godot metres, X right, Y up, -Z forward.
The rest matrices come from the exact fixed-length IK rig used in the game.
No third-party mesh, photograph, or texture is embedded in the asset.
"""
import json
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, noise, kdtree
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "godot/assets/characters/soffumbergo_mouse.glb"
SOURCE = ROOT / "art/source/generated/soffumbergo_mouse.blend"
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
CI = C.inverted()
REST = json.loads((ROOT / "data/config/mouse_bind_pose.json").read_text())
MATRICES = {}
for name, value in REST.items():
    m = Matrix.Identity(4)
    for col in range(3):
        for row in range(3):
            m[row][col] = value["basis_columns"][col][row]
    m.translation = Vector(value["origin"])
    MATRICES[name] = m


def point(p):
    return (p[0], -p[2], p[1])


def mat(name, color, roughness=0.8):
    result = bpy.data.materials.new(name)
    result.diffuse_color = (*color, 1)
    result.use_nodes = True
    shader = result.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    return result


def apply_transforms(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)


def ellipsoid(name, center, radii, material, segments=40, rings=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=point(center))
    obj = bpy.context.object
    obj.name = name
    obj.scale = (radii[0], radii[2], radii[1])
    apply_transforms(obj)
    if material:
        obj.data.materials.append(material)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def mesh(name, vertices, faces, material):
    data = bpy.data.meshes.new(name)
    data.from_pydata([point(v) for v in vertices], [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    if material:
        data.materials.append(material)
    for poly in data.polygons:
        poly.use_smooth = True
    return obj


def tube(name, points, radii, material, sides=12):
    points = [Vector(p) for p in points]
    verts, faces = [], []
    previous = None
    for i, p in enumerate(points):
        tangent = (points[min(i + 1, len(points) - 1)] - points[max(0, i - 1)]).normalized()
        perpendicular = previous - tangent * previous.dot(tangent) if previous is not None else tangent.cross(Vector((0, 1, 0)))
        if perpendicular.length < 0.01:
            perpendicular = tangent.cross(Vector((1, 0, 0)))
        perpendicular.normalize()
        previous = perpendicular.copy()
        second = tangent.cross(perpendicular).normalized()
        for j in range(sides):
            theta = 2 * math.pi * j / sides
            verts.append(p + radii[i] * (perpendicular * math.cos(theta) + second * math.sin(theta)))
    for i in range(len(points) - 1):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple((len(points) - 1) * sides + j for j in range(sides)))
    return mesh(name, verts, faces, material)


def spline(control, steps=8):
    control = [Vector(p) for p in control]
    result = []
    for i in range(len(control)-1):
        a, b, c, d = [control[max(0, min(len(control)-1, k))] for k in (i-1, i, i+1, i+2)]
        for j in range(steps):
            t = j/steps
            result.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return result+[control[-1]]


def pointed_snout():
    # Taper the bridge continuously toward a small round nose.
    profile = [(-.085, .087, .066), (-.13, .081, .060), (-.17, .065, .046),
               (-.21, .046, .033), (-.245, .030, .024), (-.274, .022, .017)]
    verts, faces, sides = [], [], 48
    for z, width, height in profile:
        for j in range(sides):
            a = 2*math.pi*j/sides
            verts.append((width*math.cos(a), .255+height*math.sin(a), z))
    for i in range(len(profile)-1):
        for j in range(sides):
            a, b = i*sides+j, i*sides+(j+1)%sides
            faces.append((a, b, b+sides, a+sides))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple((len(profile)-1)*sides+j for j in range(sides)))
    obj = mesh("Pointed cute snout", verts, faces, coat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)
    subdivide(obj)
    return obj


def smooth(obj, iterations=3, factor=0.5):
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new("Sculpt smoothing", "SMOOTH")
    modifier.iterations = iterations
    modifier.factor = factor
    bpy.ops.object.modifier_apply(modifier=modifier.name)


def subdivide(obj, levels=1):
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new("Rounded silhouette", "SUBSURF")
    modifier.levels = levels
    bpy.ops.object.modifier_apply(modifier=modifier.name)


def union(name, objects, voxel=0.005):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = name
    modifier = obj.modifiers.new("Continuous sculpt surface", "REMESH")
    modifier.mode = "VOXEL"
    modifier.voxel_size = voxel
    modifier.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    smooth(obj, 6)
    subdivide(obj)
    bpy.ops.object.select_all(action="DESELECT")
    return obj


def weights(obj, function):
    for vertex in obj.data.vertices:
        position = CI @ vertex.co
        for name, weight in function(position).items():
            if weight > 0.00001:
                group = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
                group.add([vertex.index], weight, "REPLACE")


def bind(obj, bone):
    weights(obj, lambda _: {bone: 1.0})
    return obj


def coat_colors(obj):
    colors = obj.data.color_attributes.new(name="Coat", type="FLOAT_COLOR", domain="POINT")
    for vertex in obj.data.vertices:
        x, y, z = CI @ vertex.co
        n = noise.noise_vector(Vector((x * 19, y * 19, z * 19)))[0]
        fine = noise.noise_vector(Vector((x * 180, y * 180, z * 180)))[1]
        # A soft warm bib and belly; tonal mottling instead of individual hair geometry.
        belly = max(0, min(1, (-z - 0.07) / 0.11)) * max(0, min(1, (0.22 - y) / 0.16))
        base = Vector((0.245, 0.095, 0.030)).lerp(Vector((0.39, 0.205, 0.085)), belly * 0.7)
        base *= 1 + n * 0.15 + fine * 0.035
        colors.data[vertex.index].color = (*base, 1)
    vertex_color = coat.node_tree.nodes.new("ShaderNodeVertexColor")
    vertex_color.layer_name = "Coat"
    shader = coat.node_tree.nodes.get("Principled BSDF")
    coat.node_tree.links.new(vertex_color.outputs["Color"], shader.inputs["Base Color"])


def body_profile():
    profile = [(-0.22, 0), (-0.21, .085), (-.18, .17), (-.12, .235),
               (-.04, .255), (.035, .235), (.10, .19), (.16, .14),
               (.22, .10), (.27, .06), (.30, 0)]
    # Catmull-Rom profile produces a broad belly and narrowing chest.
    samples = []
    for i in range(len(profile) - 1):
        p0, p1, p2, p3 = [Vector(profile[max(0, min(len(profile) - 1, k))]) for k in (i-1, i, i+1, i+2)]
        for j in range(8):
            t = j / 8
            q = .5 * ((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t*t + (-p0+3*p1-3*p2+p3)*t*t*t)
            samples.append((q.x, max(.0001, q.y)))
    samples.append(profile[-1])
    verts, faces, sides = [], [], 64
    for y, radius in samples:
        for j in range(sides):
            angle = 2 * math.pi * j / sides
            verts.append((radius * math.cos(angle), y, radius * .77 * math.sin(angle) - .012))
    for i in range(len(samples) - 1):
        for j in range(sides):
            a, b = i*sides+j, i*sides+(j+1) % sides
            faces.append((a, a+sides, b+sides, b))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple((len(samples)-1)*sides+j for j in range(sides)))
    obj = mesh("Pear torso", verts, faces, coat)
    # Consistent outward normals, including closed poles.
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)
    return obj


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
coat = mat("Chestnut coat", (.245, .095, .030))
skin = mat("Warm rose skin", (.52, .255, .17), .65)
inner_ear = mat("Ear interior", (.37, .15, .095), .85)
white = mat("Warm ivory eyes", (.87, .83, .70), .3)
iris = mat("Amber iris", (.17, .065, .017), .25)
black = mat("Pupil", (.009, .006, .003), .18)
mouth = mat("Smile interior", (.045, .012, .009), .88)
lip = mat("Lip and lids", (.19, .065, .024), .78)
whisker = mat("Whiskers", (.47, .34, .20), .9)

torso = body_profile()
head = ellipsoid("Head volume", (0, .305, -.045), (.135, .14, .125), coat)
bridge = pointed_snout()
cheeks = [ellipsoid("Cheek", (side*.041, .225, -.169), (.052, .038, .055), coat) for side in [-1, 1]]
jaw = ellipsoid("Lower jaw", (0, .207, -.162), (.062, .025, .063), coat)
body = union("MouseCoat", [torso, head, bridge, jaw, *cheeks], .0045)
body.data.materials.clear()
body.data.materials.append(coat)
coat_colors(body)


def torso_weights(p):
    t = max(0, min(1, (p.y - .105) / .14))
    # Facial surfaces must follow the same rigid head transform as the nose/lids.
    if p.z < -.105 and p.y > .16:
        t = 1.0
    t = t*t*(3-2*t)
    return {"body": 1-t, "head": t}


weights(body, torso_weights)
bind(ellipsoid("Nose", (0, .255, -.276), (.023, .017, .011), skin), "head")
for side in [-1, 1]:
    # Ears are volumetric, with a depressed inner bowl and a broad fur rim.
    ear = ellipsoid("Ear shell", (side*.118, .420, -.015), (.060, .073, .023), coat)
    bowl = ellipsoid("Ear bowl", (side*.118, .420, -.033), (.047, .059, .012), inner_ear)
    for obj in (ear, bowl):
        # Slightly splayed silhouette without changing character bone scale.
        pivot = Vector(point((side*.118, .385, -.015)))
        rot = Matrix.Rotation(-side*.20, 4, "Y")
        for v in obj.data.vertices:
            v.co = pivot + rot.to_3x3() @ (v.co-pivot)
        bind(obj, "head")
    center = Vector((side*.061, .331, -.148))
    # Only the exposed front of the eyeball is white. The rear and sides are
    # enclosed by the socket, preventing sclera leaks through the eyelid seam.
    eye_vertices, eye_faces = [], []
    eye_sides, eye_rings = 96, 24
    for ring in range(eye_rings+1):
        t = ring/eye_rings
        for i in range(eye_sides):
            a = 2*math.pi*i/eye_sides
            x, y = .0315*t*math.cos(a), .0375*t*math.sin(a)
            z = -.024*math.sqrt(max(0, 1-(x/.034)**2-(y/.041)**2))
            eye_vertices.append(center+Vector((x, y, z)))
    for ring in range(eye_rings):
        for i in range(eye_sides):
            a, b = ring*eye_sides+i, ring*eye_sides+(i+1)%eye_sides
            eye_faces.append((a, b, b+eye_sides, a+eye_sides))
    bind(mesh("Exposed eye white", eye_vertices, eye_faces, white), "head")
    bind(ellipsoid("Iris", (side*.057, .326, -.170), (.014, .018, .006), iris), "head")
    bind(ellipsoid("Pupil", (side*.057, .326, -.175), (.0085, .013, .003), black), "head")
    bind(ellipsoid("Eye glint", (side*.057-.004, .333, -.178), (.0032, .004, .0018), white), "head")
    # One closed orbital surface: outer edge is embedded in the head, inner edge
    # follows the actual ellipsoid. No independent arcs or exposed white seams.
    verts, faces, sides, rings = [], [], 96, 16
    for ring in range(rings):
        t = ring/(rings-1)
        for i in range(sides):
            a = 2*math.pi*i/sides
            u, v = math.cos(a), math.sin(a)
            x = (.0315*(1-t)+.044*t)*u
            y = (.0375*(1-t)+.050*t)*v
            # Ellipsoid eye front at the inner opening, recessed fur at the outside.
            q = max(0, 1-(.0315*u/.034)**2-(.0375*v/.041)**2)
            z_inner = center.z-.024*math.sqrt(q)-.001
            z_outer = -.122 + .008*abs(u)
            z = z_inner*(1-t)+z_outer*t
            eye_q = 1-(x/.034)**2-(y/.041)**2
            if eye_q >= 0:
                z = min(z, center.z-.024*math.sqrt(eye_q)-.001)
            verts.append((center.x+x, center.y+y, z))
    for r in range(rings-1):
        for i in range(sides):
            a, b = r*sides+i, r*sides+(i+1)%sides
            faces.append((a, b, b+sides, a+sides))
    orbit = mesh("Continuous eyelid socket", verts, faces, coat)
    bind(orbit, "head")
    points = []
    radii = []
    for i in range(sides+1):
        a = 2*math.pi*i/sides
        u, v = math.cos(a), math.sin(a)
        q = max(0, 1-(.0315*u/.034)**2-(.0375*v/.041)**2)
        points.append((center.x+.0315*u, center.y+.0375*v, center.z-.024*math.sqrt(q)-.001))
        radii.append(.0018+.0007*max(0,v))
    bind(tube("Continuous eyelid rim", points, radii, coat), "head")
    points = [(side*.021, .375, -.136), (side*.047, .386, -.134), (side*.077, .384, -.125), (side*.092, .373, -.114)]
    points = spline(points)
    bind(tube("Expressive brow", points, [.004]*len(points), coat), "head")
    for i in range(3):
        points = spline([(side*.044, .239-i*.012, -.215), (side*.09, .246-i*.018, -.238),
                         (side*.16, .255-i*.023, -.239), (side*.215, .263-i*.028, -.225)])
        radii = [.0009*(1-j/(len(points)-1))+.00010 for j in range(len(points))]
        bind(tube("Whisker", points, radii, whisker, 8), "head")

# A small closed smile. The user explicitly requested no visible teeth.
points = []
for i in range(25):
    x = (i/24-.5)*.084
    t = abs(x)/.042
    points.append((x, .212+.012*t*t, -.225+.012*t*t))
bind(tube("Closed smile", points, [.0014]*len(points), mouth), "head")

hand_rig = {"hands": {}, "canonical": {}}
extra_parents = {}
coat_parts = [body]


def add_digit_bone(name, parent, at):
    m = Matrix.Identity(4)
    m.translation = Vector(at)
    MATRICES[name] = m
    extra_parents[name] = parent


# One continuous skin per limb, blended weights across the elbow/knee.
for limb in ["fore_left", "fore_right", "hind_left", "hind_right"]:
    fore = limb.startswith("fore")
    root = MATRICES[limb+"_upper"].translation
    joint = MATRICES[limb+"_lower"].translation
    end = MATRICES[limb+"_paw"].translation
    points, radii = [], []
    for segment, (a, b) in enumerate([(root, joint), (joint, end)]):
        for i in range(9):
            if segment and i == 0:
                continue
            t = i/8
            points.append(a.lerp(b, t))
            size = ((.047*(1-t)+.032*t) if segment == 0 else (.032*(1-t)+.020*t)) if fore else ((.065*(1-t)+.040*t) if segment == 0 else (.040*(1-t)+.025*t))
            radii.append(size)
    obj = tube(limb+" continuous skin", points, radii, coat, 20)
    subdivide(obj)
    def limb_weights(p, r=root.copy(), j=joint.copy(), e=end.copy(), label=limb):
        # Distance along two-link centreline; broad blend centred on the joint.
        d1 = (p-j).dot((j-r).normalized())
        d2 = (p-j).dot((e-j).normalized())
        t = max(0, min(1, (d1+d2+.050)/.10))
        t = t*t*(3-2*t)
        shoulder = max(0, min(1, (p-r).dot((j-r).normalized())/.055))
        shoulder = shoulder*shoulder*(3-2*shoulder)
        return {"body": 1-shoulder, label+"_upper": shoulder*(1-t), label+"_lower": shoulder*t}
    weights(obj, limb_weights)
    coat_colors(obj)
    coat_parts.append(obj)
    # Distinct anatomy: hands have medial opposed thumbs; feet have a medial
    # hallux and four forward toes, never a duplicated hand on the ankle.
    side = -1 if limb.endswith("left") else 1
    paw_parts = [ellipsoid("Paw palm", end + Vector((0, -.002, -.020)),
                           (.028 if fore else .037, .012, .026 if fore else .043), skin, 24, 16)]
    fingers = []
    for finger in range(4):
        x = side*(finger-1.5)*(.013 if fore else .018)
        length = ([.041, .045, .042, .035][finger] if fore else [.046, .041, .035, .028][finger])
        base = end+Vector((x, -.002, -.042 if fore else -.043))
        lengths = [length*.42, length*.34, length*.24]
        digit = [base.copy()]
        for value in lengths:
            digit.append(digit[-1]+Vector((0, 0, -value)))
        radius = .0053 if fore else (.008 if finger == 0 else .006)
        paw_parts.append(tube("Finger" if fore else "Toe", digit,
                              [radius, radius, radius*.85, .0018], skin, 12))
        if fore:
            names = []
            for joint_index in range(3):
                name = limb+"_digit_%d_%d" % (finger, joint_index)
                parent = limb+"_paw" if joint_index == 0 else names[-1]
                add_digit_bone(name, parent, digit[joint_index])
                names.append(name)
            fingers.append({"bones": names, "base_m": list(base-end), "lengths_m": lengths})
    thumb = None
    if fore:
        base = end+Vector((-side*.021, -.001, -.008))
        v0, v1 = Vector((-side*.018, 0, -.006)), Vector((-side*.012, 0, -.006))
        paw_parts.append(tube("Medial opposed thumb", [base, base+v0, base+v0+v1], [.008, .007, .003], skin, 14))
        names = [limb+"_thumb_0", limb+"_thumb_1"]
        add_digit_bone(names[0], limb+"_paw", base)
        add_digit_bone(names[1], names[0], base+v0)
        thumb = {"bones": names, "base_m": list(base-end), "vectors_m": [list(v0), list(v1)]}
        hand_rig["hands"][limb] = {"side": side, "fingers": fingers, "thumb": thumb}
    paw = union(limb+" paw", paw_parts, .0022)
    if not fore:
        bind(paw, limb+"_paw")
    else:
        def paw_weights(p, wrist=end.copy(), label=limb, sign=side, digits=fingers, th=thumb):
            p = p-wrist
            # Thumb is on the medial side for each anatomical hand.
            if -sign*p.x > .024 and p.z > -.039:
                a = Vector(th["base_m"])
                v = Vector(th["vectors_m"][0])
                distance = (p-a).dot(v.normalized())
                joint = max(0, min(1, (distance-v.length+.003)/.006))
                wrist_blend = max(0, min(1, distance/.007))
                return {label+"_paw": 1-wrist_blend, th["bones"][0]: wrist_blend*(1-joint), th["bones"][1]: wrist_blend*joint}
            digit = min(digits, key=lambda d: abs(p.x-d["base_m"][0]))
            distance = digit["base_m"][2]-p.z
            if distance < -.004:
                return {label+"_paw": 1}
            wrist_blend = max(0, min(1, (distance+.004)/.008))
            a, b, _ = digit["lengths_m"]
            t0 = max(0, min(1, (distance-a+.003)/.006))
            t1 = max(0, min(1, (distance-a-b+.003)/.006))
            return {label+"_paw": 1-wrist_blend, digit["bones"][0]: wrist_blend*(1-t0),
                    digit["bones"][1]: wrist_blend*t0*(1-t1), digit["bones"][2]: wrist_blend*t1}
        weights(paw, paw_weights)


# Fuse the coat at shoulders/hips and transfer existing bone weights across the
# new continuous surface. The old hard limb caps no longer cross the torso.
body_surface = BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices],
                                    [list(p.vertices) for p in body.data.polygons])
samples, sample_weights = [], []
for obj in coat_parts[1:]:
    groups = {g.index: g.name for g in obj.vertex_groups}
    for vertex in obj.data.vertices:
        samples.append(vertex.co.copy())
        sample_weights.append({groups[g.group]: g.weight for g in vertex.groups})
tree = kdtree.KDTree(len(samples))
for i, p in enumerate(samples):
    tree.insert(p, i)
tree.balance()
body = union("MouseCoat unified shoulders", coat_parts, .0045)
body.vertex_groups.clear()
for vertex in body.data.vertices:
    combined = {}
    for _, index, distance in tree.find_n(vertex.co, 4):
        factor = 1/max(.0005, distance)**2
        for name, value in sample_weights[index].items():
            combined[name] = combined.get(name, 0)+value*factor
    nearest, normal, _, _ = body_surface.find_nearest(vertex.co)
    outside = (vertex.co-nearest).dot(normal)
    blend = max(0, min(1, (outside-.003)/.027))
    blend = blend*blend*(3-2*blend)
    total = sum(combined.values())
    combined = {name: value/total*blend for name, value in combined.items()}
    for name, value in torso_weights(CI @ vertex.co).items():
        combined[name] = combined.get(name, 0)+value*(1-blend)
    selected = sorted(combined.items(), key=lambda pair: pair[1], reverse=True)[:4]
    total = sum(value for _, value in selected)
    for name, value in selected:
        group = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
        group.add([vertex.index], value/total, "REPLACE")
body.data.materials.clear()
body.data.materials.append(coat)
for attribute in list(body.data.color_attributes):
    body.data.color_attributes.remove(attribute)
coat_colors(body)

# A continuously tapered, softly curved tail, weighted to the four tail bones.
tail_points = [MATRICES["tail_%d" % i].translation for i in range(4)]
tail_points.append(Vector((.30, -.23, .25)))
points, radii = [], []
for i in range(4):
    a, b = tail_points[i], tail_points[i+1]
    for j in range(8):
        t = j/8
        p0 = tail_points[max(0, i-1)]
        p3 = tail_points[min(4, i+2)]
        p = .5*((2*a)+(-p0+b)*t+(2*p0-5*a+4*b-p3)*t*t+(-p0+3*a-3*b+p3)*t*t*t)
        points.append(p)
        radii.append(.013*(1-(i+t)/4)**.6+.0006)
points.append(tail_points[-1])
radii.append(.0004)
def tail_weights(p):
    distances = [(p-v).length for v in tail_points[:4]]
    closest = sorted(range(4), key=lambda i: distances[i])[:2]
    values = {i: 1/max(.004, distances[i])**3 for i in closest}
    total = sum(values.values())
    return {"tail_%d" % i: value/total for i, value in values.items()}
# Runtime rebuilds the round tube from these four fixed-length bone segments.
# This avoids linear-skin collapse on the tight seated/coffa curls.

# Skeleton rest transforms preserve the exact Godot rig space, including bone roll.
armature_data = bpy.data.armatures.new("MouseSkeleton")
armature = bpy.data.objects.new("MouseRig", armature_data)
bpy.context.collection.objects.link(armature)
bpy.context.view_layer.objects.active = armature
armature.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for name, matrix in MATRICES.items():
    bone = armature_data.edit_bones.new(name)
    bone.head, bone.tail = (0, 0, 0), (0, .08, 0)
    bone.matrix = C @ matrix @ CI
    bone.length = .08
for name in MATRICES:
    parent = None
    if name == "head" or name.endswith("_upper") or name == "tail_0":
        parent = "body"
    elif name.endswith("_lower"):
        parent = name.replace("_lower", "_upper")
    elif name.endswith("_paw"):
        parent = name.replace("_paw", "_lower")
    elif name.startswith("tail_"):
        parent = "tail_%d" % (int(name[-1])-1)
    if name in extra_parents:
        parent = extra_parents[name]
    if parent:
        armature_data.edit_bones[name].parent = armature_data.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        if coat in obj.data.materials.values() and not obj.data.color_attributes.get("Coat"):
            coat_colors(obj)
        modifier = obj.modifiers.new("Mouse skin", "ARMATURE")
        modifier.object = armature
        obj.parent = armature
        obj["asset_status"] = "SCULPTED_PROPORTION_CANDIDATE"

SOURCE.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
for name, m in MATRICES.items():
    hand_rig["canonical"][name] = {"origin": list(m.translation), "basis_columns": [list(m.col[i])[:3] for i in range(3)]}
(ROOT/"data/config/mouse_hand_rig.json").write_text(json.dumps(hand_rig, indent=2)+"\n")
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE))
bpy.ops.export_scene.gltf(filepath=str(OUTPUT), export_format="GLB", export_yup=True,
                          export_skins=True, export_animations=False, export_apply=False,
                          export_all_influences=False, export_def_bones=True,
                          export_materials="EXPORT", export_attributes=True)
triangles = sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.context.scene.objects if o.type=="MESH")
report = {"status": "sculpted_proportion_candidate", "meshes": len([o for o in bpy.context.scene.objects if o.type=="MESH"]),
          "triangles": triangles, "bones": len(armature_data.bones), "asset": str(OUTPUT.relative_to(ROOT)),
          "reference": "User supplied Emile image, proportions only; no reference pixels or third-party mesh embedded",
          "skinning": "unified coat with shoulder blends; 28 articulated digit bones; runtime round tail from four fixed segments"}
(ROOT/"reports/mouse_asset.json").write_text(json.dumps(report, indent=2)+"\n")
print("MOUSE ASSET:", json.dumps(report))
