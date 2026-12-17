"""Analyze measured native-resolution frames; never infer a whole-game 4K pass."""
import csv
import json
import math
from pathlib import Path
import statistics
import sys

HERE=Path(__file__).resolve().parent

def percentile(values,p):
    values=sorted(values)
    index=(len(values)-1)*p
    return values[int(index)]+(values[math.ceil(index)]-values[int(index)])*(index-int(index))

def metrics(rows):
    frames=[r['frame_ms'] for r in rows]
    gpu=[r['gpu_ms'] for r in rows if r.get('gpu_ms',0)>0]
    return {'frames':len(frames),'fps_mean':1000/statistics.mean(frames),
            'frame_mean_ms':statistics.mean(frames),'frame_median_ms':statistics.median(frames),
            'frame_p95_ms':percentile(frames,.95),
            'frame_p99_ms':percentile(frames,.99),'frame_max_ms':max(frames),
            'frames_over_16_667_ms':sum(x>1000/60 for x in frames),
            'frames_over_33_333_ms':sum(x>1000/30 for x in frames),
            'gpu_counter_mean_ms':statistics.mean(gpu) if gpu else None,
            'average_at_least_60fps':statistics.mean(frames)<=1000/60,
            'project_initial_thresholds_met':statistics.mean(frames)<=1000/60 and percentile(frames,.95)<=20 and percentile(frames,.99)<=33.3,
            'p99_within_60fps_budget':percentile(frames,.99)<=1000/60}

def main():
    output=[]
    series=[]
    for path in sorted((HERE/'results/graphics').glob('execution_*_420s.json')):
        record=json.loads(path.read_text())
        if not record['passed_execution']:continue
        name=record['run_id'];meta=record['engine_metadata']
        with (path.parent/(name+'_frames.csv')).open(encoding='utf-8-sig') as stream:
            rows=[{k:float(v) for k,v in row.items()} for row in csv.DictReader(stream)]
        measured=[r for r in rows if 60<=r['elapsed_s']<420 and r['frame_ms']>0]
        if not measured or max(r['elapsed_s'] for r in measured)<419.8:
            raise RuntimeError('Incomplete 3x120s dataset: '+name)
        actual=meta.get('viewport_px',[meta.get('viewport_width'),meta.get('viewport_height')])
        result={'run_id':name,'requested_px':record['resolution_requested'],'actual_px':actual,
                'native_4k_confirmed':actual==[3840,2160],
                'physics_disabled':meta.get('physics_disabled_for_graphics',False),
                'warmup_s':60,'measurement_wall_s':360,
                'process_wall_s':record['process_wall_s'],
                'startup_shutdown_and_capture_overhead_s':record['process_wall_s']-meta['wall_s'],
                'peak_process_rss_MiB':record['peak_rss_bytes_external']/2**20,
                'vram_total_measured':False,
                'engine_memory_proxy_bytes':meta.get('rhi_texture_allocation_bytes',meta.get('video_memory_bytes')),
                'memory_proxy_semantics':meta.get('vram_semantics','Godot RENDER_VIDEO_MEM_USED; engine estimate, not total driver residency'),
                'aggregate':metrics(measured),'passes':[],
                'scope':'Frozen vehicle and shared sparse scenery; engine game mode, no packaged-build claim; visual equivalence unapproved; whole-game 4K60 not certified'}
        for index in range(3):
            start=60+120*index
            subset=[r for r in measured if start<=r['elapsed_s']<start+120]
            result['passes'].append({'index':index+1,'start_wall_s':start,**metrics(subset)})
        output.append(result)
        series.append((name,measured))
    (HERE/'results/graphics_summary.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
    columns=['run_id','native_4k_confirmed','fps_mean','frame_mean_ms','frame_median_ms','frame_p99_ms','frame_max_ms','frames_over_33_333_ms','peak_process_rss_MiB']
    with (HERE/'results/graphics_comparison.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,columns,extrasaction='ignore');writer.writeheader()
        for result in output:writer.writerow({**result,**result['aggregate']})
    if series:
        sys.path.insert(0,str(HERE/'private/plotdeps'))
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig,axes=plt.subplots(len(series),1,figsize=(11,3*len(series)),sharex=True,squeeze=False)
        for axis,(name,rows) in zip(axes[:,0],series):
            bins={}
            for row in rows:bins.setdefault(int(row['elapsed_s']),[]).append(row['frame_ms'])
            times=sorted(bins)
            axis.plot(times,[statistics.median(bins[t]) for t in times],label='1s median')
            axis.plot(times,[max(bins[t]) for t in times],alpha=.65,lw=.7,label='1s maximum (all stalls retained)')
            axis.axhline(1000/60,color='red',ls='--',label='16.67ms / 60fps budget')
            axis.set_yscale('symlog',linthresh=20)
            axis.set_title(name+'; frozen scene, unapproved visual equivalence')
            axis.set_ylabel('Frame time ms');axis.grid(alpha=.2);axis.legend(fontsize=8)
        axes[-1,0].set_xlabel('Elapsed monotonic wall seconds (warmup omitted)')
        fig.tight_layout()
        (HERE/'results/plots').mkdir(exist_ok=True)
        for ext in ('png','svg'):fig.savefig(HERE/('results/plots/graphics_4k.'+ext),dpi=140)
        plt.close(fig)
    print(json.dumps(output,indent=2))

if __name__=='__main__':main()
