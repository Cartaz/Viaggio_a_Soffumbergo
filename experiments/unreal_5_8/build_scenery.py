"""Original shared low-poly scenery: identical geometry for both renderers, no third-party art."""
import bpy
import json
import math
from pathlib import Path
import sys

out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
materials={}
for name,color in {'road':(.18,.20,.23,1),'grass':(.24,.43,.18,1),'trunk':(.23,.11,.045,1),
                   'leaves':(.10,.32,.12,1),'stone':(.38,.39,.37,1),'wall':(.72,.58,.35,1),
                   'wall2':(.48,.62,.62,1),'roof':(.38,.12,.065,1)}.items():
    mat=bpy.data.materials.new(name);mat.diffuse_color=color;mat.use_nodes=True
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=color
    mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.8
    materials[name]=mat
def finish(name,material):
    o=bpy.context.object;o.name=name;o.data.materials.append(materials[material]);return o
def cube(name,at,size,material,rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=at,rotation=rotation)
    o=finish(name,material);o.scale=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return o
cube('Synthetic straight road',(60,0,.005),(200,5,.01),'road')
cube('Synthetic uphill ramp',(40,-10,1.445),(20,8,.3),'road',(0,-.16,0))
for at,size in [((70,-40,-2),(100,50,16)),((100,40,-4),(100,60,20))]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=at)
    o=finish('Synthetic hill','grass');o.scale=tuple(x/2 for x in size)
for i in range(14):
    x=10+i*6;y=8 if i%2 else -8
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.15,depth=3,location=(x,y,1.5));finish('Tree trunk','trunk')
    bpy.ops.mesh.primitive_cone_add(vertices=10,radius1=1.5,radius2=.1,depth=4,location=(x,y,4));finish('Tree canopy','leaves')
for i in range(3):
    x=25+i*18;y=18+i*2
    cube('Generic building',(x,y,2.5),(6,5,5),'wall' if i%2 else 'wall2')
    bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=4.5,radius2=0,depth=2.3,location=(x,y,6.1),rotation=(0,0,math.pi/4));finish('Roof','roof')
for i in range(6):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(14+i*8,5.8,.4))
    o=finish('Rock','stone');o.scale=(1,.7,.65)
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active=next(o for o in bpy.context.scene.objects if o.type=='MESH')
bpy.ops.object.join();o=bpy.context.object;o.name='CartoonScenery'
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
bpy.ops.export_scene.gltf(filepath=str(out/'CartoonScenery.glb'),export_format='GLB',use_selection=True)
triangles=sum(len(p.vertices)-2 for p in o.data.polygons)
o.scale=(100,100,100);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.context.scene.unit_settings.scale_length=.01
bpy.ops.export_scene.fbx(filepath=str(out/'CartoonScenery.fbx'),use_selection=True,object_types={'MESH'},
                        bake_anim=False,axis_forward='X',axis_up='Z',apply_unit_scale=True)
report={'status':'original_synthetic_render_sample','vertices':len(o.data.vertices),'triangles':triangles,
        'trees':14,'rocks':6,'generic_buildings':3,'hills':2,'road':'synthetic, not reconstructed OSM/asphalt',
        'axes':'source X forward,Y left,Z up; Godot GLB instance rotated +90deg around Y; UE FBX reflects Y',
        'collisions':'scenery visual only; physical laboratory separately defined','third_party_assets':False}
(out/'inventory.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
