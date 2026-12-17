"""Check coverage, finite telemetry, unit quaternions and actual clocks in measured runs."""
import ast
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent

def main():
    checked=[]
    for engine,test,load,hz in itertools.product(['godot','unreal'],['T1','T2','T3','T4','T5'],['full','low'],[60,120,240]):
        name=f'{test}_{load}_{hz}_0'
        path=HERE/'results'/engine/(name+'.csv')
        meta=json.loads(path.with_suffix('.json').read_text())
        assert meta['status']=='executed',(engine,name,'not completed')
        assert abs(meta['mass_kg']-({'full':1605,'low':1235}[load]))<.01,(engine,name,'mass')
        if engine=='unreal':
            assert abs(meta['world_dt_s']-1/hz)<1e-6,(name,'actual timestep')
            assert meta['constraint_suspension'] and not meta['normal_load_available']
            if test in ('T3','T4'):assert meta.get('steering_input_function')=='linear'
        else:assert meta['physics_hz']==hz
        with path.open() as stream:raw=list(csv.DictReader(stream))
        rows=[{k:float(v) for k,v in row.items() if k!='run_id'} for row in raw]
        assert len(rows)>=400,(engine,name,'missing samples')
        assert all(math.isfinite(v) for row in rows for v in row.values()),(engine,name,'nonfinite')
        assert all(b['time_s']>a['time_s'] for a,b in zip(rows,rows[1:])),(engine,name,'clock')
        assert all(abs(sum(row['q'+axis]**2 for axis in 'wxyz')-1)<1e-4 for row in rows),(engine,name,'quaternion norm')
        assert all(row[c+'_contact'] in (0,1) for row in rows for c in ['FL','FR','RL','RR'])
        if engine=='unreal' and test=='T3':
            settled_steering=[row for row in rows if 9<=row['time_s']<=11]
            assert all(abs(row['steering_rad']-.52*row['steering_input'])<.01 for row in settled_steering),(name,'wrong input shaping')
        checked.append({'engine':engine,'run_id':name,'samples':len(rows),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    for path in HERE.glob('*.py'):ast.parse(path.read_text(encoding='utf-8'),filename=str(path))
    render=json.loads((HERE/'results/render_execution.json').read_text())
    assert len(render)==9 and all(row['passed_execution'] for row in render)
    sys.path.insert(0,str(HERE/'private/plotdeps'))
    from gdtoolkit.parser import parser
    parser.parse((HERE/'godot_bench.gd').read_text())
    report={'status':'passed','physics_runs':len(checked),'godot_render_diagnostics':len(render),
            'checks':['finite state','unit quaternions','monotonic sample times','coverage','actual native dt','mass','honest force semantics','linear steering response','Python syntax','GDScript parse: gdtoolkit 4.5.0'],
            'does_not_validate':'physical equivalence, vehicle calibration, visual quality or whole-game performance',
            'runs':checked}
    (HERE/'results/dataset_validation.json').write_text(json.dumps(report,indent=2))
    print('PASS: 60 physics datasets and 9 Godot render diagnostics; no equivalence inferred.')

if __name__=='__main__':main()
