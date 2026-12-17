"""Run the actual local Win64 Development executable, not the editor launcher."""
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time

HERE=Path(__file__).resolve().parent
root=HERE/'private/windows_build'
exe=root/'SoffumbergoLab.exe'
if not exe.exists():raise SystemExit('Windows archive executable missing; no runtime pass inferred.')
out=HERE/'results/windows_package';out.mkdir(parents=True,exist_ok=True)
logs=HERE/'private/windows_package_logs';logs.mkdir(parents=True,exist_ok=True)
executions=[]
jobs=[('package_T1_120','T1',0),('package_T4_120','T4',0),('package_graphics_A_4k','T1',20)]
for name,test,seconds in jobs:
    command=[str(exe),'/Game/Maps/Lab','-unattended','-nosplash','-nosound',
             '-LabLoad=full',f'-LabTest={test}',f'-LabRunId={name}',f'-LabOutput={out}',
             f'-abslog={logs/(name+".log")}']
    if seconds:
        command+=['-windowed','-ResX=3840','-ResY=2160','-ForceRes','-NoVSync',
                  '-LabPreset=A',f'-LabBenchmark={seconds}','-LabCapture','-LabCaptureAt=8']
    else:command+=['-nullrhi','-UseFixedTimeStep','-FPS=120']
    started=time.perf_counter()
    result=subprocess.run(command,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                          text=True,encoding='utf-8',errors='replace',timeout=240)
    log=logs/(name+'.log')
    text=log.read_text(encoding='utf-8-sig',errors='replace') if log.exists() else result.stdout
    meta=out/(name+'.json')
    passed=result.returncode==0 and meta.exists() and (out/(name+'.csv')).exists()
    passed=passed and not re.search(r'Fatal error|Ensure condition failed|appError called:',text)
    metadata=json.loads(meta.read_text()) if meta.exists() else {}
    passed=passed and metadata.get('status')=='executed'
    if not seconds:
        passed=passed and abs(metadata.get('world_dt_s',0)-1/120)<1e-6 and abs(metadata.get('mass_kg',0)-1605)<.01
        with (out/(name+'.csv')).open() as stream:rows=list(csv.DictReader(stream))
        passed=passed and len(rows)>=400
    else:passed=passed and metadata.get('viewport_width')==3840 and metadata.get('viewport_height')==2160
    record={'run_id':name,'command':command,'returncode':result.returncode,
            'passed_execution':bool(passed),'process_wall_s':time.perf_counter()-started,
            'scope':'Windows packaged Development runtime smoke test, not a repeated performance benchmark'}
    executions.append(record)
    (out/'executions.json').write_text(json.dumps(executions,indent=2))
    relevant=[line for line in text.splitlines() if re.search(r'LAB_ROOT|LAB_MASS|BENCH_COMPLETE|Fatal error|Ensure condition failed|appError called:',line)]
    (out/(name+'_log.txt')).write_text('\n'.join(relevant)+'\n',encoding='utf-8')
    print(name,'EXECUTED' if passed else 'FAILED',f'{record["process_wall_s"]:.2f}s',flush=True)
    if not passed:raise SystemExit('Packaged runtime check failed; inspect private log before retry.')
