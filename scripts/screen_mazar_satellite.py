"""Bounded local SCL screening in a near-dam rectangle, NOT reservoir area."""
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import from_bounds,Window
from rasterio.warp import transform_bounds
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap,BoundaryNorm
from matplotlib.patches import Patch

ROOT=Path(__file__).resolve().parents[1]
CAT=ROOT/'_local/mazar-research/satellite-catalog-20261020T053016Z'
OUT=ROOT/'_local/mazar-research/satellite-screen'
# Small search rectangle near the documented dam, NOT a measured reservoir outline.
BBOX=(-78.66,-2.635,-78.615,-2.59)

def main():
    OUT.mkdir(exist_ok=True);records=[];previews=[]
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='20',
                      GDAL_HTTP_MAX_RETRY='0',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif'):
        for period in ['low-2024','high-2024','recovery-2025','decline-2026']:
            items=json.loads((CAT/(period+'.json')).read_bytes())['features']
            # Northern tile covers this small near-dam window entirely; southern tile doesn't.
            items=[f for f in items if '17MQT' in f['id']]
            candidates=sorted(items,key=lambda f:f['properties'].get('eo:cloud_cover',100))[:4]
            local=[]
            for item in candidates:
                destination=OUT/(item['id']+'-scl.tif');asset=item['assets']['scl'];url=asset['href']
                if not url.startswith('https://sentinel-cogs.s3.us-west-2.amazonaws.com/'):raise ValueError('Unexpected host')
                if not destination.exists():
                    with rasterio.open(url) as src:
                        bounds=transform_bounds(4326,src.crs,*BBOX,densify_pts=21)
                        w=from_bounds(*bounds,transform=src.transform)
                        left=int(np.floor(w.col_off));top=int(np.floor(w.row_off))
                        width=int(np.ceil(w.col_off+w.width))-left;height=int(np.ceil(w.row_off+w.height))-top
                        if min(left,top)<0 or max(width,height)>400:raise ValueError('Window budget exceeded')
                        window=Window(left,top,width,height);array=src.read(1,window=window)
                        profile=src.profile.copy();profile.update(width=width,height=height,transform=src.window_transform(window),compress='deflate')
                        with rasterio.open(destination,'w',**profile) as dst:dst.write(array,1)
                with rasterio.open(destination) as src:array=src.read(1)
                supported=np.isin(array,[4,5,6]);record=dict(period=period,id=item['id'],datetime=item['properties']['datetime'],
                    asset=url,scene_cloud_percent=item['properties'].get('eo:cloud_cover'),
                    near_dam_scl_456_fraction=float(supported.mean()),scl_water_candidate_fraction=float((array==6).mean()),
                    file=destination.name,sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                    classes={str(v):int((array==v).sum()) for v in np.unique(array)})
                records.append(record);local.append((record,array));print(item['id'],round(supported.mean(),3),flush=True)
            if local:previews.append(max(local,key=lambda p:p[0]['near_dam_scl_456_fraction']))
    (OUT/'receipt.json').write_text(json.dumps(dict(bbox_wgs84=BBOX,
      scope='4 candidates per period ranked first by whole-scene cloud; local SCL support only. Rectangle near dam, not full reservoir. SCL water NOT validated shoreline. RGB/terrain-shadow review pending.',records=records),indent=2),encoding='utf-8')
    fig,axes=plt.subplots(2,2,figsize=(10,10),layout='constrained');fig.patch.set_facecolor('#f7f0df')
    cmap=ListedColormap(['#b6b4b7','#7ba273','#22a5bc']);norm=BoundaryNorm([-.5,.5,1.5,2.5],3)
    for ax,(record,array) in zip(axes.flat,previews):
        show=np.zeros(array.shape);show[np.isin(array,[4,5])]=1;show[array==6]=2
        ax.imshow(show,cmap=cmap,norm=norm,interpolation='nearest');ax.set_axis_off()
        ax.set_title(record['period']+' | '+record['datetime'][:10]+'\nSoporte SCL 4/5/6: '+f"{record['near_dam_scl_456_fraction']:.0%}",fontsize=11)
    fig.suptitle('MAZAR · revisión de calidad, NO mapa de cambios de agua',fontsize=16,color='#193c45')
    fig.legend(handles=[Patch(color='#22a5bc',label='Agua candidata · SCL6'),Patch(color='#7ba273',label='Vegetación/suelo · SCL4/5'),Patch(color='#b6b4b7',label='Otras clases / sin soporte')],loc='lower center',ncol=3,fontsize=9)
    fig.savefig(OUT/'qa-review.png',dpi=130,bbox_inches='tight');plt.close(fig)

if __name__=='__main__':main()
