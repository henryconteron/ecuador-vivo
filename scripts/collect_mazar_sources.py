"""Small public-source discovery receipt. No credentials, guesses or fabricated series."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import requests

ROOT=Path(__file__).resolve().parents[1]

def main():
    folder=ROOT/'_local/mazar-research'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder.mkdir(parents=True,exist_ok=False)
    receipt=[]
    sources={
      'celec-production':'https://www.celec.gob.ec/celecsur/produccion-en-linea-detalle/',
      'celec-technical':'https://www.celec.gob.ec/celecsur/informacion-tecnica/central-hidroelectrica-paute-mazar/',
      'celec-app':'https://generacioncsr.celec.gob.ec/graficasproduccion/',
      'celec-public-client':'https://generacioncsr.celec.gob.ec/graficasproduccion/main-es2015.3f8644f615fd6faf6b00.js',
      'cenace-operation':'https://www.cenace.gob.ec/info-operativa/InformacionOperativa.htm',
      'cenace-monthly':'https://www.cenace.gob.ec/informes-mensuales-de-gestion/',
    }
    client=''
    for name,url in sources.items():
        row={'name':name,'url':url}
        try:
            response=requests.get(url,timeout=(5,12));body=response.content
            row.update(status=response.status_code,final_url=response.url,bytes=len(body),
                       sha256=hashlib.sha256(body).hexdigest(),content_type=response.headers.get('Content-Type'))
            (folder/(name+'.txt')).write_bytes(body)
            if name=='celec-public-client' and response.ok:client=response.text
        except requests.RequestException as error:row['error']=type(error).__name__
        receipt.append(row);print(name,row.get('status',row.get('error')),flush=True)
    # Record only identifiers and URLs explicitly shipped by CELEC's public UI.
    if client:
        markers=re.findall(r'this\.(mridCota|mridCaud|mridUnid)=([^,;]{1,100})',client)
        (folder/'client-identifiers.json').write_text(json.dumps(markers,indent=2),encoding='utf-8')
        endpoint='https://generacioncsr.celec.gob.ec:8443/ords/csr/sardommaz/mazEnerMes'
        row={'name':'celec-energy-october','url':endpoint,'params':{'fecha':'01/10/2026 00:00:00'}}
        try:
            response=requests.get(endpoint,params=row['params'],timeout=(5,12))
            row.update(status=response.status_code,bytes=len(response.content),sha256=hashlib.sha256(response.content).hexdigest())
            (folder/'celec-energy-october.txt').write_bytes(response.content)
        except requests.RequestException as error:row['error']=type(error).__name__
        receipt.append(row);print(row,flush=True)
    (folder/'receipt.json').write_text(json.dumps({'accessed_utc':datetime.now(timezone.utc).isoformat(),
        'scope':'source discovery only; no validated hydrological/electrical series yet','sources':receipt},indent=2),encoding='utf-8')
    print(folder,flush=True)

if __name__=='__main__':main()
