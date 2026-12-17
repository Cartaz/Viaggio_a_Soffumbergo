"""Read-only copy of the latest approved local Godot implementation into an ignored sandbox."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--source',type=Path,required=True)
args=p.parse_args()
destination=HERE/'local_snapshot'
if destination.exists():raise SystemExit('Snapshot already exists; preserve it or choose a fresh experimental checkout.')
destination.mkdir()
shutil.copy2(args.source/'project.godot',destination/'project.godot')
for folder in ('data/config','godot/scripts','godot/scenes','godot/shaders','godot/assets/characters',
               'art/vehicles/yaris_hybrid_mah','art/vehicles/yaris_2022','art/rig/pirate'):
    shutil.copytree(args.source/folder,destination/folder,ignore=shutil.ignore_patterns('*.import'))
shutil.copy2(args.source/'godot/tests/final_vehicle_guard.gd',destination/'final_vehicle_guard.gd')
shutil.copy2(HERE/'godot_bench.gd',destination/'experiment_bench.gd')
hashes={p.relative_to(destination).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
        for folder in ('godot/scripts','data/config') for p in (destination/folder).rglob('*')
        if p.suffix in ('.gd','.json')}
(HERE/'results').mkdir(exist_ok=True)
(HERE/'results/snapshot_hashes.json').write_text(json.dumps(hashes,indent=2))
print('Private snapshot prepared; production source unchanged.')
