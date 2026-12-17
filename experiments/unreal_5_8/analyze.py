"""Summarize raw measured Godot data; Unreal columns remain missing until real runs exist."""
import csv
import json
import math
from pathlib import Path
import statistics
import sys

HERE = Path(__file__).resolve().parent

def speed(row):
    return math.sqrt(sum(row[f'v{axis}_m_s']**2 for axis in 'xyz'))

def percentile(values,p):
    values=sorted(values)
    i=(len(values)-1)*p
    return values[int(i)]+(values[math.ceil(i)]-values[int(i)])*(i-int(i))

def read(path):
    with path.open(encoding='utf-8') as f:
        return [{k:(v if k=='run_id' else float(v)) for k,v in row.items()} for row in csv.DictReader(f)]

def summarize(path):
    rows=read(path)
    meta=json.loads(path.with_suffix('.json').read_text())
    native='engine' in meta
    force_suffix='_spring_proxy_N' if native else '_N'
    out={'run_id':path.stem,'engine':('Unreal '+meta['engine']) if native else 'Godot 4.5.1 Jolt local','sample_count':len(rows),
         'mass_kg':meta['mass_kg'],'com_height_m':meta['com_height_m'] if native else meta['com_godot_m'][1],
         'speed_max_m_s':max(map(speed,rows)),
         'roll_abs_max_deg':max(abs(r['roll_rad'])*180/math.pi for r in rows),
         'pitch_abs_max_deg':max(abs(r['pitch_rad'])*180/math.pi for r in rows),
         'inverted_observed':any(r['inverted'] for r in rows),'normal_support_available':not native}
    if path.stem.startswith('T1'):
        settled=[r for r in rows if r['time_s']>=60]
        support=[sum(r[c+force_suffix] for c in ('FL','FR','RL','RR')) for r in settled]
        out.update({'static_max_speed_m_s':max(map(speed,settled)),
                    'static_max_angular_rad_s':max(math.sqrt(sum(r[f'w{a}_rad_s']**2 for a in 'xyz')) for r in settled),
                    'mean_support_N':statistics.mean(support),
                    'relative_support_error':abs(statistics.mean(support)-meta['mass_kg']*9.81)/(meta['mass_kg']*9.81),
                    'wheel_mean_N':{c:statistics.mean(r[c+force_suffix] for r in settled) for c in ('FL','FR','RL','RR')},
                    'suspension_peak_to_peak_m':{c:max(r[c+'_compression_m'] for r in settled)-min(r[c+'_compression_m'] for r in settled) for c in ('FL','FR','RL','RR')},
                    'settled_z_peak_to_peak_m':max(r['z_m'] for r in settled)-min(r['z_m'] for r in settled)})
        out['static_motion_pass']=out['static_max_speed_m_s']<0.02 and out['static_max_angular_rad_s']<0.02 and all(abs(r['roll_rad'])<0.04473 and abs(r['pitch_rad'])<0.04473 for r in settled)
        out['static_pass']=None if native else out['static_motion_pass'] and out['relative_support_error']<0.02
        if native:
            out['spring_proxy_support_N']=out.pop('mean_support_N')
            out['spring_proxy_relative_difference_from_weight']=out.pop('relative_support_error')
            out['wheel_mean_spring_proxy_N']=out.pop('wheel_mean_N')
    if path.stem.startswith('T2'):
        onset=next(r for r in rows if r['time_s']>=15)
        # Require the measured speed to remain <=0.1m/s for the next second.
        stop=None
        for i,r in enumerate(rows):
            if r['time_s']<15 or speed(r)>0.1:
                continue
            window=[x for x in rows[i:] if x['time_s']<=r['time_s']+1]
            if len(window)>=19 and all(speed(x)<=0.1 for x in window):
                stop=r;break
        braking_rows=[r for r in rows if r['time_s']>=onset['time_s'] and (stop is None or r['time_s']<=stop['time_s'])]
        path_distance=sum(math.dist([a[c+'_m'] for c in 'xy'],[b[c+'_m'] for c in 'xy']) for a,b in zip(braking_rows,braking_rows[1:]))
        out.update({'braking_start_speed_m_s':speed(onset),'stopping_time_from_brake_onset_s':stop['time_s']-15 if stop else None,
                    'stopping_distance_m':path_distance if stop else None,
                    'stopping_planar_displacement_m':math.dist([stop[a+'_m'] for a in 'xy'],[onset[a+'_m'] for a in 'xy']) if stop else None,
                    'upright_stop':stop is not None and not any(r['inverted'] for r in braking_rows),
                    'stopped_in_window':stop is not None})
    if path.stem.startswith('T3'):
        first=None
        for i,r in enumerate(rows[:-1]):
            if r['time_s']<8:continue
            if any(r[c+'_contact']<=0 and rows[i+1][c+'_contact']<=0 for c in ('FL','FR','RL','RR')):
                first=r;break
        moving=[r for r in rows if r['time_s']>8 and speed(r)>2 and abs(r['wz_rad_s'])>0.02
                and abs(r['roll_rad'])<math.radians(30) and abs(r['pitch_rad'])<math.radians(30)
                and all(r[c+'_contact']>0 for c in ('FL','FR','RL','RR'))
                and (first is None or r['time_s']<first['time_s'])]
        radii=[math.hypot(r['vx_m_s'],r['vy_m_s'])/abs(r['wz_rad_s']) for r in moving]
        out.update({'first_zero_support_speed_m_s':speed(first) if first else None,
                    'first_zero_support_time_s':first['time_s'] if first else None,
                    'median_kinematic_radius_m':statistics.median(radii) if radii else None,
                    'circle_radius_controlled':False,
                    'support_loss_definition':('native ray contact loss' if native else 'zero positive normal support')+' for two adjacent 20Hz samples after t=8s; not certified geometric wheel lift'})
    if meta.get('rendered',False):
        with path.with_name(path.stem+'_frames.csv').open() as f:
            frames=[float(r['frame_ms']) for r in csv.DictReader(f)]
        out['render']={'frames':len(frames),'fps_mean':1000/statistics.mean(frames),
                       'frame_mean_ms':statistics.mean(frames),'frame_median_ms':statistics.median(frames),
                       'frame_p99_ms':percentile(frames,.99),'frame_max_ms':max(frames),
                       'stutters_over_33_3_ms':sum(x>33.3 for x in frames),
                       'gpu_time_measured':False,'vram_counter_bytes':meta['video_memory_bytes'],
                       'static_memory_counter_bytes':meta['memory_static_bytes']}
    return out

def main():
    summaries=[]
    paths=list((HERE/'results/godot').glob('T*.csv'))+list((HERE/'results/unreal').glob('T*.csv'))
    for path in sorted(paths):
        if path.stem.endswith('_frames') or not path.with_suffix('.json').exists():continue
        summaries.append(summarize(path))
    (HERE/'results/summary.json').write_text(json.dumps(summaries,indent=2),encoding='utf-8')
    columns=['engine','run_id','mass_kg','com_height_m','speed_max_m_s','roll_abs_max_deg','pitch_abs_max_deg','inverted_observed','static_max_speed_m_s','static_motion_pass','static_pass','stopping_distance_m','upright_stop','first_zero_support_speed_m_s','median_kinematic_radius_m']
    with (HERE/'results/comparison.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=columns,extrasaction='ignore');writer.writeheader();writer.writerows(summaries)
    sys.path.insert(0,str(HERE/'private/plotdeps'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plotdir=HERE/'results/plots';plotdir.mkdir(exist_ok=True)
    for test in ('T1','T2','T3','T4','T5'):
        fig,axes=plt.subplots(2,1,figsize=(10,6),sharex=True)
        count=0
        for engine in ('godot','unreal'):
         for load in ('full','low'):
            for hz in (60,120,240):
                path=HERE/f'results/{engine}/{test}_{load}_{hz}_0.csv'
                if not path.exists() or not path.with_suffix('.json').exists():continue
                rows=read(path);t=[r['time_s'] for r in rows]
                label=f'{engine} {load}, {hz} Hz'
                style='--' if engine=='unreal' else '-'
                axes[0].plot(t,[speed(r) for r in rows],style,label=label,lw=1)
                axes[1].plot(t,[math.degrees(r['roll_rad']) for r in rows],style,label=label,lw=1)
                count+=1
        axes[0].set_ylabel('Speed (m/s)');axes[1].set_ylabel('Roll (degrees)');axes[1].set_xlabel('Simulated time (s)')
        axes[0].legend(ncol=3,fontsize=8)
        for ax in axes:ax.grid(alpha=.25)
        fig.suptitle(f'{test}: measured Godot/Jolt and Chaos where available ({count} runs); models differ')
        fig.tight_layout();fig.savefig(plotdir/(test+'.png'),dpi=150);fig.savefig(plotdir/(test+'.svg'));plt.close(fig)
    print(json.dumps(summaries,indent=2))

if __name__=='__main__':main()
