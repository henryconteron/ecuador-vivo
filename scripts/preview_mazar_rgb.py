"""Visual QA only: provider RGB previews, not quantitative reflectance or water area."""
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds,Window
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
CAT=ROOT/'_local/mazar-research/satellite-catalog-20261020T053016Z'
QA=ROOT/'_local/mazar-research/satellite-screen'

def main():
    records=json.loads((QA/'receipt.json').read_bytes())['records'];out=QA/'rgb';out.mkdir(exist_ok=True)
    fig,axes=plt.subplots(2,2,figsize=(11,11),layout='constrained');receipts=[]
    periods=['low-2024','high-2024','recovery-2025','decline-2026']
    for ax,period in zip(axes.flat,periods):
        record=max((r for r in records if r['period']==period),key=lambda r:r['near_dam_scl_456_fraction'])
        item=next(f for f in json.loads((CAT/(period+'.json')).read_bytes())['features'] if f['id']==record['id'])
        url=item['assets']['visual']['href'];destination=out/(item['id']+'-visual.tif')
        if not url.startswith('https://sentinel-cogs.s3.us-west-2.amazonaws.com/'):raise ValueError('Unexpected source')
        if not destination.exists():
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='20',GDAL_HTTP_MAX_RETRY='0',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif'):
                with rasterio.open(url) as src:
                    bounds=transform_bounds(4326,src.crs,-78.66,-2.635,-78.615,-2.59,densify_pts=21)
                    w=from_bounds(*bounds,transform=src.transform);left=int(np.floor(w.col_off));top=int(np.floor(w.row_off))
                    width=int(np.ceil(w.col_off+w.width))-left;height=int(np.ceil(w.row_off+w.height))-top
                    if max(width,height)>600 or src.count!=3:raise ValueError('Unexpected preview')
                    window=Window(left,top,width,height);array=src.read(window=window)
                    profile=src.profile.copy();profile.update(width=width,height=height,transform=src.window_transform(window),compress='deflate')
                    with rasterio.open(destination,'w',**profile) as dst:dst.write(array)
        with rasterio.open(destination) as src:array=src.read()
        ax.imshow(np.moveaxis(array,0,-1),interpolation='nearest');ax.set_axis_off()
        ax.set_title(period+' · '+record['datetime'][:10]+'\nRGB proveedor · nubes/sombras visibles',fontsize=11)
        receipts.append(dict(id=item['id'],url=url,file=destination.name,sha256=hashlib.sha256(destination.read_bytes()).hexdigest()))
        print(item['id'],flush=True)
    fig.suptitle('Mazar · inspección óptica, NO timelapse final\nMisma ventana cerca de presa; no cubre todo el embalse',fontsize=15)
    fig.savefig(out/'rgb-review.png',dpi=120,bbox_inches='tight');plt.close(fig)
    (out/'receipt.json').write_text(json.dumps({'scope':'Provider visual 8-bit RGB for inspection only. No scientific calibration or water classification. Clouds remain visible, no artificial filling.', 'sources':receipts},indent=2),encoding='utf-8')

if __name__=='__main__':main()
