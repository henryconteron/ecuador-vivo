"""Export native ordered fronts as separate closed LINES, never burned polygons.

Nested fronts remain independent: no inferred holes/areas or interpolation.
Fixed local case only; output stays private in _local.
"""
import hashlib
import json
import math
import re
from pathlib import Path
from pyproj import Transformer

ROOT=Path(__file__).resolve().parents[1]
TRANSFORM=Transformer.from_crs('EPSG:32717','EPSG:4326',always_xy=True)

def front_lines(raw,southwest):
    fronts=[]
    current=None
    for line in raw.splitlines():
        if line.strip().startswith('FireFront['):
            current=[];fronts.append(current)
        elif line.strip().startswith('FireNode['):
            if current is None:raise ValueError('Node without front')
            match=re.search(r'loc=\(([^)]+)\)',line)
            if not match:raise ValueError('Missing location')
            x,y,z=map(float,match.group(1).split(','))
            if not all(map(math.isfinite,(x,y,z))):raise ValueError('Nonfinite location')
            lon,lat=TRANSFORM.transform(southwest[0]+x,southwest[1]+y,errcheck=True)
            current.append([lon,lat,z])
    if not fronts or any(len(f)<3 for f in fronts):raise ValueError('Incomplete front')
    return [f if f[0]==f[-1] else f+[f[0][:]] for f in fronts]

def main():
    source=ROOT/'_local/fire-landscapes/quito-forefire-sh1/case.json'
    case=json.loads(source.read_text(encoding='utf-8'))
    terrain=ROOT/'data/fire/quito-terrain.json'
    if hashlib.sha256(terrain.read_bytes()).hexdigest()!=case['source_sha256']:
        raise ValueError('Terrain hash mismatch')
    if case['operational'] is not False or case['field_validated'] is not False or case['grid']['crs']!='EPSG:32717':
        raise ValueError('Unsupported case')
    frames=[]
    for frame in case['frames']:
        lines=front_lines(frame['raw_state'],case['southwest_utm'])
        frames.append({'elapsed_seconds':frame['elapsed_seconds'],
                       'requested_elapsed_seconds':frame['requested_elapsed_seconds'],
                       'geojson':{'type':'FeatureCollection','features':[{
                           'type':'Feature','properties':{'role':'computed_front_not_observed','operational':False,
                               'native_elevations_m':[p[2] for p in line],
                               'vertical_reference':'native DSM heights; not asserted ellipsoidal'},
                           'geometry':{'type':'LineString','coordinates':[p[:2] for p in line]}} for line in lines]}})
    result={k:case[k] for k in ('engine','propagation_model','source','source_sha256','fuel','wind','operational','field_validated')}
    result.update(version=1,role='computed_front_not_observed',frames=frames,
                  case_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  warning='DSM real; SH1, viento e inicio hipotéticos. No es pronóstico ni área quemada observada.')
    output=source.with_name('viewer.json')
    output.write_text(json.dumps(result,ensure_ascii=False,allow_nan=False),encoding='utf-8')
    print(str(output))

if __name__=='__main__':main()
