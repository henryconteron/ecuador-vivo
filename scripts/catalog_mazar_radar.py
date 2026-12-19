"""Public RTC catalog discovery. No credentials, pixel claims or paid requests."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[1]

def main():
    out=ROOT/'_local/mazar-research'/('radar-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    out.mkdir(parents=True,exist_ok=False);summary=[]
    periods={'low-2024':('2024-04-01','2024-04-30'),'high-2024':('2024-06-01','2024-07-31'),
             'recovery-2025':('2025-02-01','2025-02-28'),'decline-2026':('2026-08-01','2026-10-19')}
    for name,(start,end) in periods.items():
        query={'collections':['sentinel-1-rtc'],'bbox':[-78.66,-2.635,-78.615,-2.59],
               'datetime':start+'T00:00:00Z/'+end+'T23:59:59Z','limit':100}
        response=requests.post('https://planetarycomputer.microsoft.com/api/stac/v1/search',json=query,timeout=30)
        response.raise_for_status();data=response.json();(out/(name+'.json')).write_bytes(response.content)
        rows=[]
        for item in data['features']:
            p=item['properties'];rows.append({'id':item['id'],'datetime':p['datetime'],
               'orbit':p.get('sat:relative_orbit'),'direction':p.get('sat:orbit_state'),
               'polarizations':p.get('sar:polarizations'),'assets':list(item['assets'])})
        summary.append({'period':name,'query':query,'sha256':hashlib.sha256(response.content).hexdigest(),
           'count':len(rows),'pagination_remaining':any(x['rel']=='next' for x in data.get('links',[])),'items':rows})
        print(name,len(rows),[(r['orbit'],r['direction']) for r in rows[:3]],flush=True)
    (out/'receipt.json').write_text(json.dumps({'scope':'RTC metadata only; calibration/masks and pixels pending. Do not classify all dark pixels as water.',
                                              'periods':summary},indent=2),encoding='utf-8');print(out)

if __name__=='__main__':main()
