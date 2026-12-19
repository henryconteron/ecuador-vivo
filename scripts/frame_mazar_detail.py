"""Fixed metric near-dam detail from existing original crops; no new water inference."""
import hashlib
import json
import argparse
from datetime import datetime
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import reproject,Resampling
from pyproj import Transformer
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'_local/mazar-research'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--reach',choices=['dam','upstream'],default='dam');args=parser.parse_args()
    center=[-78.623,-2.606] if args.reach=='dam' else [-78.623,-2.622]
    title='entorno de la presa' if args.reach=='dam' else 'segundo tramo aguas arriba'
    out=BASE/('detail-frame' if args.reach=='dam' else 'upstream-frame');out.mkdir(exist_ok=True)
    x,y=Transformer.from_crs(4326,32717,always_xy=True).transform(*center)
    west=round(x/10)*10-900;north=round(y/10)*10+1300
    transform=from_origin(west,north,10,10);shape=(260,180)
    extent=[0,1800,0,2600];sources=[]
    optical=BASE/'satellite-screen/rgb'
    records=json.loads((optical/'receipt.json').read_bytes())['sources']
    fig,axes=plt.subplots(1,4,figsize=(13,6),layout='constrained')
    labels=['Nivel bajo · 2024','Nivel alto · 2024','Recuperación · 2025','2026 · referencia inicial']
    for ax,row,label in zip(axes,records,labels):
        path=optical/row['file'];array=np.zeros((3,*shape),dtype='uint8')
        with rasterio.open(path) as src:
            if src.crs.to_epsg()!=32717:raise ValueError('Unsupported CRS')
            for band in range(3):
                reproject(rasterio.band(src,band+1),array[band],src_transform=src.transform,src_crs=src.crs,
                    dst_transform=transform,dst_crs=src.crs,resampling=Resampling.nearest)
        ax.imshow(np.moveaxis(array,0,-1),extent=extent,interpolation='nearest')
        date_label=datetime.strptime(row['id'].split('_')[2],'%Y%m%d').strftime('%d/%m/%Y')
        ax.set_title(label+'\n'+date_label,fontsize=10);ax.set_axis_off()
        ax.plot([120,620],[150,150],color='#193c45',lw=7);ax.plot([120,620],[150,150],color='white',lw=3);ax.text(370,200,'500 m',ha='center',color='white',fontsize=9,
                bbox=dict(facecolor='#193c45',alpha=.8,edgecolor='none',pad=2))
        ax.text(1650,2400,'N ↑',ha='center',color='white',fontsize=10,bbox=dict(facecolor='#193c45',alpha=.8,edgecolor='none'))
        sources.append(dict(file=row['file'],sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    fig.suptitle('Detalle del embalse Mazar · '+title+'\nMismo encuadre, orientación y escala en todas las fechas',fontsize=16,color='#193c45')
    fig.supxlabel('Imágenes ópticas reales · blanco: nubes visibles, no agua · sin clasificación ni relleno\nSentinel-2 / EarthSearch · Ecuador Vivo / Andes Pulso · Henry P. Conteron Moreta',fontsize=10)
    fig.savefig(out/'detalle-optico.png',dpi=150,bbox_inches='tight');plt.close(fig)
    (out/'frame.json').write_text(json.dumps(dict(crs='EPSG:32717',transform=list(transform)[:6],width=180,height=260,
      pixel_size_m=10,extent_m=[1800,2600],center_wgs84=center,sources=sources,
      limits='Editorial detail, not whole-reservoir coverage or measured water area. No infrastructure labels asserted; provider visual RGB only.'),indent=2),encoding='utf-8')
    print(out)

if __name__=='__main__':main()
