"""Generate render LODs on the private real LiDAR crop; collision stays LOD0."""
import json
from pathlib import Path
import unreal

here=Path(unreal.Paths.project_dir()).resolve().parent
mesh=unreal.load_asset('/Game/Imported/ValleCrop')
sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
before=sub.get_lod_count(mesh)
options=unreal.StaticMeshReductionOptions()
options.auto_compute_lod_screen_size=False
settings=[]
for fraction,screen in [(1.0,1.0),(.5,.4),(.25,.15)]:
    setting=unreal.StaticMeshReductionSettings()
    setting.percent_triangles=fraction
    setting.screen_size=screen
    settings.append(setting)
options.reduction_settings=settings
returned=sub.set_lods(mesh,options)
unreal.EditorAssetLibrary.save_loaded_asset(mesh)
after=sub.get_lod_count(mesh)
report={'before':before,'after':after,'set_lods_return':returned,
        'requested_triangle_fractions':[1,.5,.25],
        'screen_sizes':[1,.4,.15],'collision_lod':0,
        'passed_generation':after==3,
        'scope':'render LOD generation; not a verified visual quality or terrain streaming test'}
(here/'results/terrain_lods.json').write_text(json.dumps(report,indent=2))
unreal.log('TERRAIN_LOD '+json.dumps(report))
if after!=3:raise RuntimeError('LOD count mismatch')
