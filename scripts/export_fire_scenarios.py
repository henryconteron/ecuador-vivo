"""Fixed experimental cases only, using the tested native-front geographic adapter."""
import hashlib
import json
from pathlib import Path
from export_forefire_case import front_lines

ROOT=Path(__file__).resolve().parents[1]

def main():
    terrain_hash=hashlib.sha256((ROOT/'data/fire/quito-terrain.json').read_bytes()).hexdigest()
    for name in ('era5-f025','era5-f050','era5-f075'):
        folder=ROOT/'_local/fire-scenarios'/name;source=folder/'case.json'
        case=json.loads(source.read_text(encoding='utf-8'))
        if case['source_sha256']!=terrain_hash or case['operational'] is not False or case['field_validated'] is not False:
            raise ValueError('Case provenance mismatch')
        frames=[]
        for frame in case['frames']:
            lines=front_lines(frame['raw_state'],case['southwest_utm'])
            features=[{'type':'Feature','properties':{'role':'computed_front_not_observed','operational':False,
                        'scenario_id':name,'elapsed_seconds':frame['elapsed_seconds'],
                        'native_elevations_m':[p[2] for p in line]},
                        'geometry':{'type':'LineString','coordinates':[p[:2] for p in line]}} for line in lines]
            frames.append({'elapsed_seconds':frame['elapsed_seconds'],'requested_elapsed_seconds':frame['requested_elapsed_seconds'],
                           'geojson':{'type':'FeatureCollection','features':features}})
        payload={k:case[k] for k in ('id','engine','source','source_sha256','fuel','wind','operational','field_validated')}
        payload.update(version=1,role='computed_front_not_observed',frames=frames,
                       case_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                       warning=f"Escenario experimental: ERA5 regional ×{case['plan']['factor']}; SH1 e inicio hipotéticos. No es reconstrucción, probabilidad ni pronóstico validado.")
        (folder/'viewer.json').write_text(json.dumps(payload,ensure_ascii=False,allow_nan=False),encoding='utf-8')
        print(name,len(frames))

if __name__=='__main__':main()
