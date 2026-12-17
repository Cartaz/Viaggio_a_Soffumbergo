import json
from pathlib import Path
import unreal

here=Path(unreal.Paths.project_dir()).resolve().parent
task=unreal.AssetImportTask();task.filename=str(here/'scenery/CartoonScenery.fbx')
task.factory=unreal.FbxFactory()
task.destination_path='/Game/Imported';task.destination_name='CartoonScenery'
task.automated=True;task.replace_existing=True;task.save=True
options=unreal.FbxImportUI();options.import_as_skeletal=False
options.automated_import_should_detect_type=False
options.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
options.static_mesh_import_data.combine_meshes=True
options.static_mesh_import_data.convert_scene_unit=True
options.static_mesh_import_data.transform_vertex_to_absolute=True
task.options=options
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
scenery=unreal.load_asset('/Game/Imported/CartoonScenery')
bounds=scenery.get_bounds()
material=unreal.load_asset('/Game/Materials/LabGround')
if material is None:
    material=unreal.AssetToolsHelpers.get_asset_tools().create_asset('LabGround','/Game/Materials',unreal.Material,unreal.MaterialFactoryNew())
    color=unreal.MaterialEditingLibrary.create_material_expression(material,unreal.MaterialExpressionConstant3Vector)
    color.constant=unreal.LinearColor(.25,.27,.29,1)
    unreal.MaterialEditingLibrary.connect_material_property(color,'',unreal.MaterialProperty.MP_BASE_COLOR)
    roughness=unreal.MaterialEditingLibrary.create_material_expression(material,unreal.MaterialExpressionConstant)
    roughness.r=.8
    unreal.MaterialEditingLibrary.connect_material_property(roughness,'',unreal.MaterialProperty.MP_ROUGHNESS)
    unreal.MaterialEditingLibrary.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
mesh=unreal.load_asset('/Game/Imported/ValleCrop')
body=mesh.get_editor_property('body_setup')
body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
unreal.EditorAssetLibrary.save_loaded_asset(mesh)
report={'scenery_imported':list(task.imported_object_paths),
        'scenery_bounds_origin_cm':[bounds.origin.x,bounds.origin.y,bounds.origin.z],
        'scenery_bounds_extent_cm':[bounds.box_extent.x,bounds.box_extent.y,bounds.box_extent.z],
        'ground_material_created':material is not None,
        'terrain_collision':'complex as simple; ray trace validation still required',
        'terrain_lod_count':unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_lod_count(mesh)}
(here/'results/scenery_unreal_import.json').write_text(json.dumps(report,indent=2))
unreal.log(json.dumps(report))
