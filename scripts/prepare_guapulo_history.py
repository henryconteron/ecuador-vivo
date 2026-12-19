"""Bounded, read-only public-source acquisition for Guapulo 2024 research.

No simulation, credential access, inferred ignition coordinate or calibration.
Retains original PDFs and STAC metadata privately, with hashes and timestamps.
"""
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path
from urllib.parse import urljoin
import requests
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'_local/fire-history/guapulo-20240924'
INDEX='https://www.gestionderiesgos.gob.ec/incendios-forestales-2024/'
CATALOG='https://earth-search.aws.element84.com/v1/search'

class Links(HTMLParser):
    def __init__(self):super().__init__();self.urls=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            value=dict(attrs).get('href','')
            if 'SitRep-No.' in value and '24092024' in value:self.urls.append(urljoin(INDEX,value))

def fetch(url):
    response=requests.get(url,timeout=(10,50));response.raise_for_status()
    if len(response.content)>12_000_000:raise ValueError('Source exceeds bounded budget')
    return response.content

def keep(name,raw):
    path=OUT/name
    if path.exists() and path.read_bytes()!=raw:raise FileExistsError('Source changed; preserve original '+name)
    if not path.exists():path.write_bytes(raw)
    return {'file':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    parser=Links();parser.feed(fetch(INDEX).decode('utf-8'))
    sources=[]
    for number in (1,3,9):
        matches=sorted(set(u for u in parser.urls if f'SitRep-No.-{number:02d}-' in u))
        if len(matches)!=1:raise ValueError('Ambiguous official report link '+str(number))
        url=matches[0];raw=fetch(url)
        if not raw.startswith(b'%PDF-'):raise ValueError('Expected original PDF')
        name=f'sngr-sitrep-{number:02d}.pdf';record=keep(name,raw)
        reader=PdfReader(io.BytesIO(raw));text='\n\n'.join(p.extract_text() or '' for p in reader.pages)
        if 'Guápulo' not in text and 'Guapulo' not in text:raise ValueError('Unexpected event')
        keep(f'sngr-sitrep-{number:02d}.txt',text.encode('utf-8'))
        sources.append({**record,'url':url,'pages':len(reader.pages),'publisher':'SNGR'})
    query={'collections':['sentinel-2-l2a'],'bbox':[-78.51,-0.24,-78.41,-0.13],
           'datetime':'2024-09-15T00:00:00Z/2024-10-10T23:59:59Z','limit':20}
    cached=OUT/'sentinel2-stac.json'
    if cached.exists():catalog=json.loads(cached.read_text(encoding='utf-8'))
    else:
        response=requests.post(CATALOG,json=query,timeout=(10,45));response.raise_for_status()
        catalog=response.json()
        keep('sentinel2-stac.json',json.dumps(catalog,ensure_ascii=False,sort_keys=True).encode('utf-8'))
    # Earth Search may supply a next link even for the last nonempty page.
    page=catalog
    items=list(catalog['features'])
    for number in range(2,4):
        next_link=next((link for link in page.get('links',[]) if link.get('rel')=='next'),None)
        if not next_link:break
        if next_link['href']!=CATALOG or next_link.get('method')!='POST':raise ValueError('Unexpected pagination destination')
        response=requests.post(CATALOG,json=next_link['body'],timeout=(10,45));response.raise_for_status()
        page=response.json();keep(f'sentinel2-stac-page{number}.json',json.dumps(page,sort_keys=True).encode('utf-8'))
        if not page['features']:break
        items.extend(page['features'])
    else:raise ValueError('Pagination budget exhausted')
    scenes=[{'id':s['id'],'acquired_utc':s['properties']['datetime'],
             'scene_cloud_percent':s['properties'].get('eo:cloud_cover'),
             'local_clear_fraction':None} for s in items]
    receipt={'case_id':'guapulo-20240924','status':'historical_evidence_acquired_NOT_reconstructed',
             'accessed_utc':datetime.now(timezone.utc).isoformat(),'sources':sources,
             'satellite_discovery':{'endpoint':CATALOG,'query':query,'scenes':scenes,
                                    'pixels_downloaded':False,'scene_cloud_is_not_local_cloud':True},
             'observed_ignition_coordinate':None,'weather_observations':None,
             'observed_timed_perimeters':[], 'field_validated':False,
             'existing_forefire_case_is_unrelated_hypothesis':True}
    # Acquisition receipt is a latest index; original source files are immutable.
    (OUT/'acquisition.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'output':str(OUT),'reports':len(sources),'satellite_scenes':len(scenes)}))

if __name__=='__main__':main()
