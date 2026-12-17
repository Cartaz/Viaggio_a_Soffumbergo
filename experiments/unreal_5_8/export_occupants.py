"""Blender: convert the private existing character rigs without changing source geometry."""
import bpy
from pathlib import Path
import sys
from mathutils import Matrix

source=Path(sys.argv[sys.argv.index('--')+1])
out=Path(sys.argv[sys.argv.index('--')+2]);out.mkdir(parents=True,exist_ok=True)
for name in ('bernie','bianca'):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(source/(name+'.glb')))
    conversion=Matrix(((0,1,0,0),(-1,0,0,0),(0,0,1,0),(0,0,0,1)))
    # Apply a world transform only to top level objects; retain skeleton and skin binding.
    for obj in list(bpy.context.scene.objects):
        if obj.parent is None:obj.matrix_world=conversion@obj.matrix_world
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
        object_types={'MESH','ARMATURE'},add_leaf_bones=False,bake_anim=False,
        axis_forward='X',axis_up='Z',apply_unit_scale=True,path_mode='COPY',embed_textures=True)
    print('CHARACTER_EXPORTED',name)
