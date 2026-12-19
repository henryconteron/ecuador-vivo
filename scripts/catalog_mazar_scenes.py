"""Archive bounded STAC discovery, not cloud-free claims or water masks."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[1]

def main():
    folder=ROOT/'_local/mazar-research'/('satellite-catalog-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    folder.mkdir(parents=True,exist_ok=False)
    periods={'low-2024':'2024-04-01T00:00:00Z/2024-04-30T23:59:59Z',
             'high-2024':'2024-06-01T00:00:00Z/2024-07-31T23:59:59Z',
             'recovery-2025':'2025-02-01T00:00:00Z/2025-02-28T23:59:59Z',
             'decline-2026':'2026-08-01T00:00:00Z/2026-10-19T23:59:59Z'}
    receipt=[]
    for name,interval in periods.items():
        payload=dict(collections=['sentinel-2-l2a'],bbox=[-78.69,-2.74,-78.60,-2.58],datetime=interval,limit=200)
        response=requests.post('https://earth-search.aws.element84.com/v1/search',json=payload,timeout=30)
        response.raise_for_status();data=response.json()
        raw=response.content;(folder/(name+'.json')).write_bytes(raw)
        features=list(data['features']);pages=[];seen={f['id'] for f in features}
        for page_number in range(2,7):
            link=next((x for x in data.get('links',[]) if x['rel']=='next'),None)
            if not link:break
            if link.get('href')!='https://earth-search.aws.element84.com/v1/search' or link.get('method')!='POST':
                raise ValueError('Unexpected pagination destination')
            response=requests.post(link['href'],json=link['body'],timeout=30);response.raise_for_status()
            raw_page=response.content;data=response.json()
            filename=f'{name}-page{page_number}.json';(folder/filename).write_bytes(raw_page)
            pages.append(dict(file=filename,sha256=hashlib.sha256(raw_page).hexdigest(),count=len(data['features'])))
            for feature in data['features']:
                if feature['id'] in seen:raise ValueError('Repeated scene across catalog pages')
                seen.add(feature['id']);features.append(feature)
        next_page=any(x['rel']=='next' for x in data.get('links',[]))
        receipt.append(dict(period=name,query=payload,sha256=hashlib.sha256(raw).hexdigest(),count=len(features),
          extra_pages=pages,pagination_remaining=next_page,candidates=[dict(id=f['id'],datetime=f['properties']['datetime'],
          scene_cloud_percent=f['properties'].get('eo:cloud_cover')) for f in features]))
        print(name,len(features),'pagination_remaining',next_page,flush=True)
    (folder/'receipt.json').write_text(json.dumps(dict(scope='Approximate geographic search window, NOT reservoir polygon; cloud percentage is whole-scene only; pixels/QA pending',periods=receipt),indent=2),encoding='utf-8')
    print(folder)

if __name__=='__main__':main()
