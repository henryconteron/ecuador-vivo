"""Archive bounded CELEC public monthly responses; preserve nulls and timestamps."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import requests
import argparse

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--year',type=int,choices=[2024,2025,2026],default=2026)
    parser.add_argument('--months',type=int,nargs='+',default=[8,9,10]);args=parser.parse_args()
    if any(not 1<=m<=12 for m in args.months):parser.error('Months must be 1..12')
    year=args.year
    folder=ROOT/'_local/mazar-research'/(f'series-{year}-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    folder.mkdir(parents=True,exist_ok=False)
    receipt=[]
    base='https://generacioncsr.celec.gob.ec:8443/ords/csr/'
    for month in args.months:
        start=f'{year}-{month:02d}-01T05:00:00.000Z'
        end=f'{year+1 if month==12 else year}-{1 if month==12 else month+1:02d}-01T05:00:00.000Z'
        if year==2026 and month==10:end='2026-10-20T05:00:00.000Z'
        for name,mrid,unit in [('cota',30031,'m s.n.m.'),('caudal',30538,'m3/s'),('energia',None,'MWh')]:
            path='sardommaz/mazEnerMes' if mrid is None else 'sardomcsr/pointValuesMesAvg'
            params={'fecha':f'01/{month:02d}/{year} 00:00:00','fechaInicio':start,'fechaFin':end}
            if mrid is not None:params['mrid']=mrid
            row=dict(name=name,month=month,url=base+path,params=params,unit_from_public_ui=unit)
            try:
                response=requests.get(base+path,params=params,timeout=(5,15));response.raise_for_status()
                data=response.json();items=data['items']
                if not isinstance(items,list):raise ValueError('Invalid items')
                filename=f'{name}-{year}-{month:02d}.json';(folder/filename).write_bytes(response.content)
                row.update(file=filename,sha256=hashlib.sha256(response.content).hexdigest(),
                           records=len(items),nonnull=sum(x.get('valueedit') is not None for x in items),
                           has_more=data.get('hasMore'),first=items[:1],last=items[-1:])
            except (requests.RequestException,ValueError,KeyError) as error:row['error']=type(error).__name__
            receipt.append(row);print(name,month,row.get('records'),row.get('nonnull'),row.get('error'),flush=True)
    (folder/'receipt.json').write_text(json.dumps(dict(accessed_utc=datetime.now(timezone.utc).isoformat(),
      note='Raw series, not yet harmonized or correlated. Daily averages for cota/caudal per provider endpoint; time boundaries/zone must be verified.',
      sources=receipt),indent=2),encoding='utf-8')
    print(folder)

if __name__=='__main__':main()
