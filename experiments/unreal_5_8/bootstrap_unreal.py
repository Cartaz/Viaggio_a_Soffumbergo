"""Run in Unreal Editor 5.8 Python; creates isolated imports and empty laboratory map.

This step DOES NOT certify the generated PhysicsAsset or release the physics gate.
"""
import json
from pathlib import Path
import unreal

here=Path(unreal.Paths.project_dir()).resolve().parent
source=here/'private/rig/YarisChaos.fbx'
if not source.exists():raise RuntimeError('First run rig_vehicle.py in Blender')
task=unreal.AssetImportTask()
task.filename=str(source)
task.destination_path='/Game/Imported'
task.destination_name='YarisChaos'
task.automated=True
task.replace_existing=False
task.save=True
options=unreal.FbxImportUI()
options.import_mesh=True
options.import_as_skeletal=True
options.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH
options.automated_import_should_detect_type=False
options.create_physics_asset=True
options.import_animations=False
options.import_materials=True
options.import_textures=True
task.options=options
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
subsystem=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not unreal.EditorAssetLibrary.does_asset_exist('/Game/Maps/Lab'):
    subsystem.new_level('/Game/Maps/Lab')
    subsystem.save_current_level()
report={'engine_version':unreal.SystemLibrary.get_engine_version(),
        'imported_object_paths':list(task.imported_object_paths),
        'map':'/Game/Maps/Lab',
        'status':'import_executed_physics_validation_required',
        'physics_asset_generated_automatically_not_validated':True}
(here/'results/unreal_import.json').write_text(json.dumps(report,indent=2))
unreal.log(json.dumps(report))
