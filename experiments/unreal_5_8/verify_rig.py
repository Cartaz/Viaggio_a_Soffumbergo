"""Reimport the exported private FBX in a fresh Blender process and verify the skin."""
import bpy
import json
from pathlib import Path
import sys
from mathutils import Vector

folder=Path(sys.argv[sys.argv.index('--')+1])
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=str(folder/'YarisChaos.fbx'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
expected={'root','wheel_FL','wheel_FR','wheel_RL','wheel_RR'}
assert set(rig.data.bones.keys())==expected
unweighted=0;bad_sums=0
for o in meshes:
    for v in o.data.vertices:
        if not v.groups:unweighted+=1
        if abs(sum(g.weight for g in v.groups)-1)>1e-5:bad_sums+=1
assert unweighted==0 and bad_sums==0
positions={name:rig.matrix_world@rig.data.bones[name].head_local for name in expected}
wheelbase=(positions['wheel_FL']-positions['wheel_RL']).length
front_track=(positions['wheel_FL']-positions['wheel_FR']).length
assert abs(wheelbase-2.56)<0.001 and abs(front_track-1.518)<0.001
report={'status':'passed_blender_fbx_roundtrip_not_unreal','bones':sorted(expected),
        'mesh_objects':len(meshes),'unweighted_vertices':unweighted,'bad_weight_sums':bad_sums,
        'wheelbase_m':wheelbase,'front_track_m':front_track,
        'bone_world_heads':{k:list(v) for k,v in positions.items()},
        'unreal_axes_materials_collision_animation_verified':False}
(folder/'rig_roundtrip.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
