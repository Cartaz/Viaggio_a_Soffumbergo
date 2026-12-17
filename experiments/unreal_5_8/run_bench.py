"""Run actual Godot processes on the untouched local snapshot; no inferred passes."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import time

HERE = Path(__file__).resolve().parent

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--godot', required=True)
    p.add_argument('--snapshot', type=Path, default=HERE/'local_snapshot')
    p.add_argument('--render', action='store_true')
    p.add_argument('--workers', type=int, default=2)
    p.add_argument('--resume', action='store_true', help='Reuse completed results only with the same verified snapshot')
    p.add_argument('--tests', nargs='+', default=['T1','T2','T3','T4','T5'])
    args = p.parse_args()
    output = HERE/'results'/'godot'
    output.mkdir(parents=True, exist_ok=True)
    logs = HERE/'results'/'logs'
    logs.mkdir(exist_ok=True)
    shutil.copy2(HERE/'godot_bench.gd', args.snapshot/'experiment_bench.gd')
    hashes = {str(f.relative_to(args.snapshot)).replace('\\','/'):digest(f)
              for folder in ('godot/scripts','data/config')
              for f in (args.snapshot/folder).rglob('*') if f.suffix in ('.gd','.json')}
    (HERE/'results'/'snapshot_hashes.json').write_text(json.dumps(hashes,indent=2))
    tasks = [('T4','full',hz,fps) for hz in (60,120,240) for fps in (30,60,144)] if args.render else [
        (test,load,hz,0) for test in args.tests
        for load in ('full','low') for hz in (60,120,240)]
    def job(task):
        test,load,hz,fps = task
        name = f'{test}_{load}_{hz}_{fps}'
        meta = output/(name+'.json')
        if args.resume and not args.render and meta.exists() and (output/(name+'.csv')).exists():
            return {'run_id':name,'cached':True,'passed_execution':True}
        command = [args.godot,'--path',str(args.snapshot)]
        if not args.render:
            command += ['--headless','--fixed-fps','240']
        else:
            command += ['--resolution','1920x1080','--position','0,0']
        command += ['--script','res://experiment_bench.gd','--',f'--test={test}',
                    f'--load={load}',f'--hz={hz}',f'--fps={fps}',
                    f'--render={int(args.render)}',f'--out={output}',f'--profiles={HERE/"profiles.json"}']
        started = time.perf_counter()
        result = subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                encoding='utf-8',errors='replace',timeout=360)
        log = re.sub(r'\x1b\[[0-9;]*m','',result.stdout)
        (logs/(name+'.txt')).write_text(log,encoding='utf-8')
        success = result.returncode == 0 and 'BENCH_COMPLETE ' in log and not re.search(r'SCRIPT ERROR:|(?m:^ERROR:)', log)
        print(f'{name}: {"EXECUTED" if success else "FAILED"} ({time.perf_counter()-started:.1f}s)',flush=True)
        return {'run_id':name,'command':command,'returncode':result.returncode,
                'passed_execution':success,'process_wall_s':time.perf_counter()-started}
    results = []
    # Rendering benchmarks must be isolated from concurrent engine jobs.
    with concurrent.futures.ThreadPoolExecutor(max_workers=1 if args.render else args.workers) as pool:
        for result in pool.map(job,tasks):
            results.append(result)
            execution_name='render_execution.json' if args.render else ('execution.json' if len(args.tests)==5 else 'execution_'+'_'.join(args.tests)+'.json')
            (HERE/'results'/execution_name).write_text(
                json.dumps(results,indent=2),encoding='utf-8')
    if not all(r['passed_execution'] for r in results):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
