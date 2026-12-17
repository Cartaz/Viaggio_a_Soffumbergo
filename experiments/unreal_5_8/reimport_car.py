import json
from pathlib import Path
import unreal

here=Path(unreal.Paths.project_dir()).resolve().parent
task=unreal.AssetImportTask()
task.filename=str(here/'private/rig/YarisChaos.fbx')
task.destination_path='/Game/Imported';task.destination_name='YarisChaos1'
task.automated=True;task.replace_existing=True;task.save=True
task.factory=unreal.FbxFactory()
options=unreal.FbxImportUI()
options.import_mesh=True;options.import_as_skeletal=True
options.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH
options.automated_import_should_detect_type=False
options.import_animations=False;options.create_physics_asset=False
options.skeletal_mesh_import_data.convert_scene_unit=True
options.skeletal_mesh_import_data.set_editor_property('update_skeleton_reference_pose', True)
task.options=options
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
report={'engine_version':unreal.SystemLibrary.get_engine_version(),
        'imported_object_paths':list(task.imported_object_paths),'scene_unit_m':0.01,
        'status':'reimported_centimetre_rig_physics_still_to_validate'}
(here/'results/unreal_car_reimport.json').write_text(json.dumps(report,indent=2))
unreal.log(json.dumps(report))
