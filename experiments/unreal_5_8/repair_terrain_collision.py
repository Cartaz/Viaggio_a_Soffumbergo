"""Enable two-sided terrain collision; runtime traces must verify the saved setting."""
import json
from pathlib import Path
import unreal
here=Path(unreal.Paths.project_dir()).resolve().parent
mesh=unreal.load_asset('/Game/Imported/ValleCrop')
body=mesh.get_editor_property('body_setup')
before={'double_sided':body.get_editor_property('double_sided_geometry'),
        'trace_flag':str(body.get_editor_property('collision_trace_flag'))}
body.set_editor_property('double_sided_geometry',True)
body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
sections=[]
for lod in range(sub.get_lod_count(mesh)):
    for section in range(mesh.get_num_sections(lod)):
        prior=sub.is_section_collision_enabled(mesh,lod,section)
        sub.enable_section_collision(mesh,True,lod,section)
        sections.append({'lod':lod,'section':section,'before':prior,
                         'after':sub.is_section_collision_enabled(mesh,lod,section)})
mesh.set_editor_property('allow_cpu_access',True)
# Save the setting; this operation alone does not prove that runtime queries work.
unreal.EditorAssetLibrary.save_loaded_asset(mesh)
report={'before':before,'after_double_sided':body.get_editor_property('double_sided_geometry'),
        'sections':sections,'allow_cpu_access':True,
        'collision_trace_flag':str(body.get_editor_property('collision_trace_flag')),
        'requires_runtime_ray_verification':True}
(here/'results/terrain_collision_setup.json').write_text(json.dumps(report,indent=2))
unreal.log('TERRAIN_COLLISION '+json.dumps(report))
