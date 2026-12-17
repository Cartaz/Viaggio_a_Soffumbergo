"""Serial native 4K graphics microbench: frozen assembly, shared scenery, 60s + 3x120s.

This does not claim equivalent lighting, animation or final-game visual quality.
"""
import argparse
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
import time
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'private/plotdeps'))
import psutil

HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--engine',choices=['godot','unreal','both'],default='both')
p.add_argument('--preset',nargs='+',choices=['A','B'],default=['A','B'])
p.add_argument('--seconds',type=float,default=420)
p.add_argument('--width',type=int,default=3840)
p.add_argument('--height',type=int,default=2160)
p.add_argument('--terrain-check',action='store_true')
p.add_argument('--godot',default=r'C:\Giochi\Sviluppo\Strumenti\Godot-4.5.1\Godot_v4.5.1-stable_win64_console.exe')
p.add_argument('--editor',default=r'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe')
args=p.parse_args()
out=HERE/'results/graphics';out.mkdir(parents=True,exist_ok=True)
private=HERE/'private/graphics';private.mkdir(parents=True,exist_ok=True)
snapshot=HERE/'local_snapshot'
shutil.copy2(HERE/'godot_bench.gd',snapshot/'experiment_bench.gd')
shutil.copy2(HERE/'scenery/CartoonScenery.glb',snapshot/'benchmark_scenery.glb')
executions=[]
engines=['godot','unreal'] if args.engine=='both' else [args.engine]
for engine in engines:
    for preset in args.preset:
        name=f'{engine}_{preset}_{args.width}x{args.height}_{int(args.seconds)}s'
        log=private/(name+'.log')
        if engine=='godot':
            renderer=['--rendering-method','gl_compatibility','--rendering-driver','opengl3'] if preset=='A' else ['--rendering-method','forward_plus','--rendering-driver','vulkan']
            command=[args.godot,'--path',str(snapshot),'--windowed','--resolution',f'{args.width}x{args.height}',
                     *renderer,'--script','res://experiment_bench.gd','--','--test=T1','--load=full','--hz=120',
                     '--render=1','--fps=0','--benchmark=1','--scenery=1',f'--preset={preset}',
                     f'--duration={args.seconds}',f'--run_id={name}',f'--out={out}',f'--profiles={HERE/"profiles.json"}']
            command.extend([f'--width={args.width}',f'--height={args.height}'])
        else:
            command=[args.editor,str(HERE/'Unreal/SoffumbergoLab.uproject'),'/Game/Maps/Lab','-game',
                     '-windowed',f'-ResX={args.width}',f'-ResY={args.height}','-ForceRes','-NoVSync','-nosound','-nosplash','-unattended',
                     '-LabTest=T1',f'-LabRunId={name}',f'-LabPreset={preset}',f'-LabBenchmark={args.seconds}',
                     '-LabCapture',f'-abslog={log}']
            if args.terrain_check:command.append('-LabTerrainCheck')
            if args.seconds<70:command.append('-LabCaptureAt=8')
        started=time.perf_counter();peak_rss=0;progress=0
        stdout=private/(name+'_stdout.txt')
        with stdout.open('w',encoding='utf-8') as stream:
            process=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT)
            ps=psutil.Process(process.pid)
            while process.poll() is None:
                try:
                    peak_rss=max(peak_rss,ps.memory_info().rss)
                    for child in ps.children(recursive=True):
                        if 'godot' in child.name().lower():peak_rss=max(peak_rss,child.memory_info().rss)
                except (psutil.NoSuchProcess,psutil.AccessDenied):pass
                elapsed=time.perf_counter()-started
                if elapsed-progress>=60:
                    progress=elapsed;print(f'{name}: process alive {elapsed:.0f}s, peak RSS {peak_rss/2**20:.0f}MiB',flush=True)
                if elapsed>args.seconds+600:
                    process.terminate();raise RuntimeError('Graphics run timeout; no pass inferred')
                time.sleep(.5)
        text=log.read_text(encoding='utf-8-sig',errors='replace') if engine=='unreal' else stdout.read_text(encoding='utf-8',errors='replace')
        errors=bool(re.search(r'SCRIPT ERROR:|(?m:^ERROR:)|Ensure condition failed|Fatal error|LogPython: Error',text))
        if engine=='unreal':
            for suffix in ('.json','.csv','_frames.csv'):
                src=HERE/'Unreal/Saved/Telemetry'/(name+suffix)
                if src.exists():shutil.copy2(src,out/(name+suffix))
        meta=out/(name+'.json')
        valid=process.returncode==0 and not errors and meta.exists() and (out/(name+'_frames.csv')).exists()
        record={'run_id':name,'command':command,'exit_code':process.returncode,'passed_execution':valid,
                'process_wall_s':time.perf_counter()-started,'peak_rss_bytes_external':peak_rss,
                'requested_s':args.seconds,'resolution_requested':[args.width,args.height],
                'scope':'static frozen assembly; shared original scenery; lighting and materials conversion not equivalence-approved',
                'background_apps_quiescence':'user confirmed other games/video/engine windows closed; 2026-10-21'}
        if meta.exists():record['engine_metadata']=json.loads(meta.read_text())
        executions.append(record)
        (out/f'execution_{name}.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
        # Publish only relevant operational lines, not complete engine/network service logs.
        lines=[x for x in text.splitlines() if re.search(r'BENCH_COMPLETE|LAB_MASS|LAB_ROOT|Error:|SCRIPT ERROR|OpenGL API|Vulkan|RenderingDevice',x)]
        (out/(name+'_log.txt')).write_text('\n'.join(lines)+'\n',encoding='utf-8')
        print(name, 'EXECUTED' if valid else 'FAILED',f'{record["process_wall_s"]:.1f}s',flush=True)
        if not valid:raise RuntimeError('Graphics execution failed; inspect private log before retry')
