"""Execute in UE5.8 after the first car import; private character and real DTM crop import."""
import json
from pathlib import Path
import unreal

here=Path(unreal.Paths.project_dir()).resolve().parent
report={}
for name,source,skeletal in [('bernie',here/'private/characters/bernie.fbx',True),
                             ('bianca',here/'private/characters/bianca.fbx',True),
                             ('ValleCrop',here/'private/terrain/ValleCrop.obj',False)]:
    task=unreal.AssetImportTask()
    task.filename=str(source);task.destination_path='/Game/Imported';task.destination_name=name
    task.automated=True;task.replace_existing=False;task.save=True
    options=unreal.FbxImportUI();options.import_as_skeletal=skeletal
    options.import_mesh=True;options.import_animations=False
    options.automated_import_should_detect_type=False
    options.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH if skeletal else unreal.FBXImportType.FBXIT_STATIC_MESH
    task.options=options
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    meshes=[]
    for path in task.imported_object_paths:
        asset=unreal.load_asset(path)
        if isinstance(asset,(unreal.SkeletalMesh,unreal.StaticMesh)):
            item={'path':path,'class':asset.get_class().get_name()}
            bounds=asset.get_bounds()
            item['bounds_origin_cm']=[bounds.origin.x,bounds.origin.y,bounds.origin.z]
            item['bounds_extent_cm']=[bounds.box_extent.x,bounds.box_extent.y,bounds.box_extent.z]
            meshes.append(item)
    report[name]=meshes
(here/'results/unreal_additional_import.json').write_text(json.dumps(report,indent=2))
unreal.log(json.dumps(report))
