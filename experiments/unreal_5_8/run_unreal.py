"""Execute the compiled project; retain raw data, logs, commands and actual exit status."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import time

HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--editor',default=r'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe')
p.add_argument('--tests',nargs='+',default=['T1','T2','T3','T4','T5'])
p.add_argument('--loads',nargs='+',default=['full','low'])
p.add_argument('--hz',nargs='+',type=int,default=[60,120,240])
p.add_argument('--workers',type=int,default=1)
args=p.parse_args()
fingerprint={str(path.relative_to(HERE)):hashlib.sha256(path.read_bytes()).hexdigest()
             for path in [HERE/'profiles.json',HERE/'parameters/mass_properties.json',
                          HERE/'Unreal/Config/DefaultEngine.ini',
                          HERE/'Unreal/Source/SoffumbergoLab/LabVehicle.cpp',
                          HERE/'Unreal/Binaries/Win64/UnrealEditor-SoffumbergoLab.dll']}
out=HERE/'results/unreal';out.mkdir(parents=True,exist_ok=True)
private=HERE/'private/unreal_logs';private.mkdir(parents=True,exist_ok=True)
logs=HERE/'results/logs';logs.mkdir(exist_ok=True)
def job(item):
    test,load,hz=item;name=f'{test}_{load}_{hz}_0'
    source=HERE/'Unreal/Saved/Telemetry'
    command=[args.editor,str(HERE/'Unreal/SoffumbergoLab.uproject'),'/Game/Maps/Lab','-game',
             '-nullrhi','-unattended','-nosplash','-nosound','-UseFixedTimeStep',f'-FPS={hz}',
             f'-LabTest={test}',f'-LabLoad={load}',f'-LabRunId={name}',
             '-UTF8Output',f'-abslog={private/(name+".log")}']
    started=time.perf_counter()
    result=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                          encoding='utf-8',errors='replace',timeout=240)
    log=(private/(name+'.log')).read_text(encoding='utf-8-sig',errors='replace')
    # Do not publish entire engine service logs, machine identifiers or generated tokens.
    relevant=[line for line in log.splitlines() if re.search(r'LAB_ROOT|LAB_MASS|BENCH_COMPLETE|LogTemp:|Ensure condition failed|Fatal error|LogOutputDevice: Error: Expected',line)]
    (logs/('unreal_'+name+'.txt')).write_text('\n'.join(relevant)+'\n',encoding='utf-8')
    valid=result.returncode==0 and 'BENCH_COMPLETE' in log and 'Ensure condition failed' not in log and 'Fatal error' not in log
    for suffix in ('.csv','.json'):
        if (source/(name+suffix)).exists():shutil.copy2(source/(name+suffix),out/(name+suffix))
        else:valid=False
    metadata=json.loads((out/(name+'.json')).read_text()) if (out/(name+'.json')).exists() else {}
    valid=valid and metadata.get('status')=='executed' and abs(metadata.get('world_dt_s',0)-1/hz)<1e-6
    print(name, 'EXECUTED' if valid else 'FAILED',f'{time.perf_counter()-started:.2f}s',flush=True)
    return {'run_id':name,'command':command,'returncode':result.returncode,
            'fingerprint_at_execution':fingerprint,
            'passed_execution':valid,'process_wall_s':time.perf_counter()-started}
tasks=[(t,l,h) for t in args.tests for l in args.loads for h in args.hz]
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
    for result in pool.map(job,tasks):
        results.append(result)
        (HERE/'results'/('unreal_execution_'+'_'.join(args.tests)+'.json')).write_text(json.dumps(results,indent=2),encoding='utf-8')
if not all(x['passed_execution'] for x in results):raise SystemExit(1)
