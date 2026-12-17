"""Real original ASC -> limited 128m UE-oriented OBJ and R16 heightmap, private only."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

p = argparse.ArgumentParser()
p.add_argument('--source',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
args = p.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
header = {}
with args.source.open() as stream:
    for _ in range(6):
        key,value = stream.readline().split()
        header[key.lower()] = float(value)
    data = np.loadtxt(stream,dtype=np.float32)
assert data.shape == (1680,1800) and header['cellsize'] == 0.5
# A crop in the verified tile, no interpolated or invented elevations.
r0,c0,n = 1000,900,257
terrain = data[r0:r0+n,c0:c0+n]
assert terrain.shape == (257,257) and np.isfinite(terrain).all() and not np.any(terrain == -9999)
e0 = header['xllcenter']+c0*0.5
n0 = header['yllcenter']+(data.shape[0]-1-r0)*0.5
h0 = float(terrain[0,0])
with (args.output/'ValleCrop.obj').open('w') as f:
    f.write('# UE convention in cm: X East, Y North, Z up; ground only\n')
    for r in range(n):
        for c in range(n):
            f.write(f'v {c*50} {-r*50} {(float(terrain[r,c])-h0)*100:.6f}\n')
    for r in range(n-1):
        for c in range(n-1):
            a=r*n+c+1
            f.write(f'f {a} {a+1} {a+n}\nf {a+1} {a+n+1} {a+n}\n')
# 257x257 is 2x2 components of 127 quads plus shared vertices only after resampling;
# keep 257 source raster for interchange, do not claim Landscape-compatible dimensions.
lo,hi = float(terrain.min()),float(terrain.max())
values = np.round((terrain-lo)/(hi-lo)*65535).astype('<u2')
values.tofile(args.output/'ValleCrop_257.r16')
dy,dx = np.gradient(terrain,0.5)
slope = np.degrees(np.arctan(np.hypot(dx,dy)))
report = {'status':'offline_conversion_executed_unreal_import_not_tested',
          'source_sha256':hashlib.sha256(args.source.read_bytes()).hexdigest(),
          'source_header':header,'crop_row_col_count':[r0,c0,n],
          'origin_ENH_m':[e0,n0,h0], 'horizontal_crs':'EPSG:6708 numeric E,N',
          'vertical_datum':'ellipsoidal, no datum transformation',
          'extent_m':[128,128], 'source_step_m':0.5,
          'height_min_max_m':[lo,hi], 'slope_deg_min_median_max':[float(slope.min()),float(np.median(slope)),float(slope.max())],
          'vertices':n*n,'triangles':2*(n-1)**2,
          'r16_quantization_m':(hi-lo)/65535,
          'ue_coordinates':'OBJ cm: X East,Y North,Z up; +Y reflects native row order',
          'landscape_import':'257 raw samples require explicit supported Landscape resampling/tiling; no automatic reshape',
          'ground_only':True,'road_surface_verified':False,'collision_verified':False,'lod_verified':False}
(args.output/'terrain_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
