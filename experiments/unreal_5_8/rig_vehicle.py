"""Blender 4.5 CLI: private latest Yaris+pirate rig -> five-bone FBX, no originals edited."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import bpy
from mathutils import Matrix, Vector

started = time.perf_counter()
p = argparse.ArgumentParser()
p.add_argument('--source', type=Path, required=True)
p.add_argument('--mast', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
args = p.parse_args(sys.argv[sys.argv.index('--')+1:])
args.output.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(args.source))
wheel_roots = {code:next(o for o in bpy.data.objects if o.name=='Wheel_'+code) for code in ('FL','FR','RL','RR')}
members = {}
for code,root in wheel_roots.items():
    members[code] = {o.name for o in root.children_recursive} | {root.name}
wheel_positions = {code:root.matrix_world.translation.copy() for code,root in wheel_roots.items()}
bpy.ops.import_scene.gltf(filepath=str(args.mast))
meshes = [o for o in bpy.context.scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
# Imported glTF is Blender X right,Y forward,Z up. Rotate geometry so X forward,Y left,Z up.
# FBX export axis conversion is explicit; verify final Unreal axes after import.
conversion = Matrix(((0,1,0,0),(-1,0,0,0),(0,0,1,0),(0,0,0,1)))
centimetres = Matrix.Scale(100,4)
for o in meshes:
    world = centimetres @ conversion @ o.matrix_world
    o.parent = None
    o.matrix_world = world
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)
armature = bpy.data.armatures.new('YarisChaos')
rig = bpy.data.objects.new('YarisChaos',armature)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
root = armature.edit_bones.new('root')
root.head = (0,0,0)
root.tail = (0,0,20)
for code,pos in wheel_positions.items():
    bone = armature.edit_bones.new('wheel_'+code)
    bone.parent = root
    bone.head = centimetres @ conversion @ pos
    bone.tail = bone.head + Vector((0,0,10))
bpy.ops.object.mode_set(mode='OBJECT')
counts = {code:0 for code in wheel_roots}
for o in meshes:
    code = next((code for code,names in members.items() if o.name in names),None)
    group = o.vertex_groups.new(name='wheel_'+code if code else 'root')
    group.add(list(range(len(o.data.vertices))),1.0,'REPLACE')
    modifier = o.modifiers.new('ChaosRigidSkin','ARMATURE')
    modifier.object = rig
    o.parent = rig
    if code:
        counts[code] += len(o.data.vertices)
assert all(counts.values()), counts
for o in bpy.context.scene.objects:
    o.select_set(o.type=='MESH' or o==rig)
bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.scale_length = 0.01
fbx = args.output/'YarisChaos.fbx'
bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH','ARMATURE'},
    add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',apply_unit_scale=True,
    use_mesh_modifiers=True,path_mode='COPY',embed_textures=True)
bpy.ops.wm.save_as_mainfile(filepath=str(args.output/'YarisChaos.blend'))
report = {'status':'blender_export_executed_unreal_import_not_tested','blender':bpy.app.version_string,
          'source_sha256':hashlib.sha256(args.source.read_bytes()).hexdigest(),
          'mast_sha256':hashlib.sha256(args.mast.read_bytes()).hexdigest(),
          'fbx_sha256':hashlib.sha256(fbx.read_bytes()).hexdigest(),
          'scene_unit_scale_m':0.01,'coordinates_in_blend':'centimetres; root bone scale must import as 1 in Unreal',
          'bones':[b.name for b in armature.bones], 'wheel_vertices':counts,
          'wheel_centres_blender_m':{c:list(conversion@v) for c,v in wheel_positions.items()},
          'mesh_objects':len(meshes),'vertices':sum(len(o.data.vertices) for o in meshes),
          'export_wall_s':time.perf_counter()-started,
          'limitations':['No Unreal import/PhysicsAsset validation','Original third-party geometry private',
                        'Mice retain original rigs separately; not included in five-bone car FBX',
                        'Rigid mast only; no flexible structural modes']}
(args.output/'rig_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
