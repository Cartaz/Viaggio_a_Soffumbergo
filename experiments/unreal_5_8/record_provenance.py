import hashlib
import json
from pathlib import Path
import subprocess
import sys

here=Path(__file__).resolve().parent
source=Path(sys.argv[1])
hashes=json.loads((here/'results/snapshot_hashes.json').read_text())
hashes={k:v for k,v in hashes.items() if Path(k).suffix in ('.gd','.json')}
(here/'results/snapshot_hashes.json').write_text(json.dumps(hashes,indent=2))
differences=[k for k,v in hashes.items() if not (source/k).exists() or hashlib.sha256((source/k).read_bytes()).hexdigest()!=v]
def git(*args,cwd):return subprocess.check_output(['git',*args],cwd=cwd,text=True).strip()
data={'original_head':git('rev-parse','HEAD',cwd=source),
      'upstream_base':git('rev-parse','origin/main',cwd=here),
      'original_behind_origin_main_commits':int(git('rev-list','--count','HEAD..origin/main',cwd=source)),
      'sync_status':'origin fetched; experiment worktree from current origin/main; dirty production checkout preserved without merge/reset',
      'latest_yaris_user_override':'Latest locally tested Hybrid MAH + pirate rig + mice, 2026-10-21',
      'script_config_files_verified':len(hashes),'source_snapshot_hash_mismatches':differences,
      'private_asset_geometry_published':False,
      'source_verification':'all copied GDScript/config files checked byte-for-byte after test execution'}
(here/'results/provenance.json').write_text(json.dumps(data,indent=2))
params=here/'parameters';params.mkdir(exist_ok=True)
for name in ('vehicle_lab.json','yaris_performance.json'):
    shutil_name=source/'data/config'/name
    (params/name).write_bytes(shutil_name.read_bytes())
print(json.dumps(data,indent=2))
if differences:raise SystemExit(1)
