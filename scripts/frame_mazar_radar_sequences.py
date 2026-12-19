"""Prepare two fixed-grid radar sequences, not an interpolated water animation."""
import hashlib
import json
import argparse
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.warp import reproject,Resampling
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'_local/mazar-research'
RADAR=BASE/'radar-20261020T053524Z/pixels'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--block',choices=['historical','2026'],default='historical');args=parser.parse_args()
    radar=RADAR if args.block=='historical' else RADAR.parent/'pixels-2026-s1c'
    platform='SENTINEL-1A' if args.block=='historical' else 'sentinel-1c'
    records=[r for r in json.loads((radar/'receipt.json').read_bytes()) if r.get('id')]
    records.sort(key=lambda r:r['datetime'])
    if len(records)!=(3 if args.block=='historical' else 4) or any(r['orbit']!=18 or r['platform']!=platform for r in records):
        raise ValueError('Review platform/orbit before preparing sequences')
    fig,axes=plt.subplots(2,len(records),figsize=(12,10),layout='constrained');manifests=[]
    for row,(folder,label) in enumerate([('detail-frame','Presa e infraestructura'),('upstream-frame','Tramo aguas arriba')]):
        frame=json.loads((BASE/folder/'frame.json').read_bytes());grid=Affine(*frame['transform'])
        out=BASE/folder/('radar-sequence' if args.block=='historical' else 'radar-sequence-2026');out.mkdir(exist_ok=True);frames=[]
        for column,source in enumerate(records):
            path=radar/(source['id']+'-vv.tif')
            if hashlib.sha256(path.read_bytes()).hexdigest()!=source['sha256']:raise ValueError('Input changed')
            target=np.full((frame['height'],frame['width']),np.nan,dtype='float32')
            with rasterio.open(path) as src:
                reproject(rasterio.band(src,1),target,src_transform=src.transform,src_crs=src.crs,
                  src_nodata=src.nodata,dst_transform=grid,dst_crs=frame['crs'],dst_nodata=np.nan,resampling=Resampling.nearest)
            valid=np.isfinite(target)&(target>0);db=np.full(target.shape,np.nan);db[valid]=10*np.log10(target[valid])
            date=source['datetime'][:10];ax=axes[row,column]
            display=ax.imshow(db,cmap='gray',vmin=-30,vmax=5,extent=[0,1800,0,2600],interpolation='nearest')
            ax.set_title(label+'\n'+date+' · radar VV',fontsize=10);ax.set_axis_off()
            ax.plot([100,600],[150,150],color='black',lw=6);ax.plot([100,600],[150,150],color='white',lw=2)
            ax.text(350,220,'500 m',ha='center',color='white',fontsize=8,bbox=dict(facecolor='black',alpha=.7))
            ax.text(1600,2400,'N ↑',color='white',fontsize=9,bbox=dict(facecolor='black',alpha=.7))
            one,canvas=plt.subplots(figsize=(4,6),layout='constrained')
            canvas.imshow(db,cmap='gray',vmin=-30,vmax=5,interpolation='nearest');canvas.set_axis_off()
            canvas.set_title(label+'\n'+date+' · '+platform+' / VV / órbita 18',fontsize=10)
            one.supxlabel('Radar, no fotografía · oscuro ≠ agua confirmada\nEcuador Vivo / Andes Pulso · Henry P. Conteron Moreta',fontsize=8)
            destination=out/(date+'.png');one.savefig(destination,dpi=140,bbox_inches='tight');plt.close(one)
            frames.append(dict(date_utc=date,source_id=source['id'],source_sha256=source['sha256'],image=destination.name,
                               positive_support=float(valid.mean()),image_sha256=hashlib.sha256(destination.read_bytes()).hexdigest()))
        manifest=dict(status='prepared_radar_observations_not_final_timelapse',frame=frame,frames=frames,
          legend={'sensor':platform+' RTC VV, ascending orbit18','display_range_db':[-30,5],
                  'dark':'Weak backscatter, not validated water','missing':'NoData is not filled'},
          limits=['Three sparse dates; no temporal interpolation','No shadow/layover mask; no water-area inference',
                  'Different platforms remain separate blocks; not cross-calibrated','Not optical cloud removal or a seamless RGB composite'])
        (out/'sequence.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');manifests.append(str(out))
    fig.colorbar(display,ax=list(axes.flat),shrink=.6,label='Retrodispersión VV gamma0 · dB · escala común')
    fig.suptitle('Dos encuadres fijos · observaciones radar reales\nOscuro = retorno débil; no es delimitación validada del agua',fontsize=14)
    fig.supxlabel('Fechas discontinuas, sin interpolación · '+platform+' · sin máscara de sombras del radar',fontsize=10)
    fig.savefig(BASE/('dos-tramos-radar.png' if args.block=='historical' else 'dos-tramos-radar-2026.png'),dpi=130,bbox_inches='tight');plt.close(fig)
    print('\n'.join(manifests))

if __name__=='__main__':main()
