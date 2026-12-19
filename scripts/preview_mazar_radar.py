"""Bounded RTC gamma0 VV inspection; NOT a water classification or volume."""
import json
import hashlib
import argparse
from datetime import date
from pathlib import Path
import requests
import numpy as np
import rasterio
from rasterio.windows import from_bounds,Window
from rasterio.warp import transform_bounds
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
CAT=ROOT/'_local/mazar-research/radar-20261020T053524Z'
OUT=CAT/'pixels'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--block',choices=['historical','2026'],default='historical');args=parser.parse_args()
    output=OUT if args.block=='historical' else CAT/'pixels-2026-s1c'
    output.mkdir(exist_ok=True);records=[];plots=[]
    target_dates={'low-2024':'2024-04-18','high-2024':'2024-06-22','recovery-2025':'2025-02-10','decline-2026':'2026-10-19'}
    platform='SENTINEL-1A'
    if args.block=='2026':
        target_dates={f'2026-{i}':d for i,d in enumerate(['2026-08-01','2026-09-01','2026-10-01','2026-10-19'])}
        platform='sentinel-1c'
    for period,target in target_dates.items():
        catalog_period=period if args.block=='historical' else 'decline-2026'
        items=json.loads((CAT/(catalog_period+'.json')).read_bytes())['features']
        candidates=[f for f in items if f['properties']['sat:relative_orbit']==18 and
                    f['properties']['sat:orbit_state']=='ascending' and f['properties']['platform']==platform]
        if not candidates:
            records.append(dict(period=period,status='no_matching_platform_orbit',limitation='Cross-platform comparison pending; no substituted scene'))
            plots.append((dict(period=period,datetime='sin escena compatible'),None));continue
        item=min(candidates,key=lambda f:abs((date.fromisoformat(f['properties']['datetime'][:10])-date.fromisoformat(target)).days))
        asset=item['assets']['vv'];url=asset['href'];destination=output/(item['id']+'-vv.tif')
        if not url.startswith('https://sentinel1euwestrtc.blob.core.windows.net/'):raise ValueError('Unexpected host')
        if not destination.exists():
            # Public short-lived read SAS, never persisted or printed.
            signed=requests.get('https://planetarycomputer.microsoft.com/api/sas/v1/sign',params={'href':url},timeout=20)
            signed.raise_for_status();href=signed.json()['href']
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='25',GDAL_HTTP_MAX_RETRY='0',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tiff'):
                with rasterio.open(href) as src:
                    if src.crs.to_epsg()!=32717 or src.count!=1:raise ValueError('Unexpected raster')
                    bounds=transform_bounds(4326,src.crs,-78.66,-2.635,-78.615,-2.59,densify_pts=21)
                    win=from_bounds(*bounds,transform=src.transform);left=int(np.floor(win.col_off));top=int(np.floor(win.row_off))
                    width=int(np.ceil(win.col_off+win.width))-left;height=int(np.ceil(win.row_off+win.height))-top
                    if max(width,height)>600 or min(left,top)<0:raise ValueError('Window budget exceeded')
                    win=Window(left,top,width,height);array=src.read(1,window=win)
                    profile=src.profile.copy();profile.update(width=width,height=height,transform=src.window_transform(win),compress='deflate')
                    with rasterio.open(destination,'w',**profile) as dst:dst.write(array,1)
        with rasterio.open(destination) as src:
            raw=src.read(1,masked=True).astype('float64').filled(np.nan)
        valid=np.isfinite(raw)&(raw>0);db=np.full(raw.shape,np.nan);db[valid]=10*np.log10(raw[valid])
        row=dict(period=period,id=item['id'],datetime=item['properties']['datetime'],orbit=18,direction='ascending',
                 platform=platform,polarization='VV',source=url,sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                 valid_positive_fraction=float(valid.mean()),gamma0_db_percentiles=np.nanpercentile(db,[1,50,99]).tolist(),
                 limitation='No shadow/layover mask available; dark pixels are NOT classified as water. Near-dam subset only.')
        records.append(row);plots.append((row,db));print(period,row['datetime'],row['valid_positive_fraction'],flush=True)
    (output/'receipt.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
    fig,axes=plt.subplots(2,2,figsize=(10,10),layout='constrained')
    for ax,(row,array) in zip(axes.flat,plots):
        if array is None:
            ax.set_axis_off();ax.text(.5,.5,'2026 · comparación pendiente\nSin Sentinel-1A en el catálogo consultado\nNo se sustituyó por otro satélite',ha='center',va='center',transform=ax.transAxes);continue
        image=ax.imshow(array,cmap='gray',vmin=-30,vmax=5,interpolation='nearest');ax.set_axis_off()
        ax.set_title(row['period']+' · '+row['datetime'][:10],fontsize=11)
    fig.colorbar(image,ax=list(axes.flat),shrink=.65,label='Retrodispersión VV gamma0 · dB (misma escala)')
    fig.suptitle('Mazar · radar '+platform+' / órbita18 ascendente\nOscuro = retorno débil; NO significa automáticamente agua',fontsize=14)
    fig.supxlabel('Recorte cerca de presa · sin máscara de sombra/layover · no es un mapa de llenado',fontsize=10)
    fig.savefig(output/'radar-review.png',dpi=120,bbox_inches='tight');plt.close(fig)

if __name__=='__main__':main()
