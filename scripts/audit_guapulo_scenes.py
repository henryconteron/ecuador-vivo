"""Read small native SCL windows, not whole scenes or invented fire perimeters."""
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window,from_bounds

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'_local/fire-history/guapulo-20240924'

def quality_counts(data):
    if data.size==0 or not np.isin(data,np.arange(12)).all():raise ValueError('Unknown/empty SCL')
    values,counts=np.unique(data,return_counts=True)
    clear=int(np.isin(data,[4,5,6]).sum())
    return {'classes':{str(int(k)):int(v) for k,v in zip(values,counts)},
            'candidate_clear_cells':clear,'candidate_clear_fraction':clear/data.size,
            'smoke_free_verified':False}

def main():
    catalog=json.loads((OUT/'sentinel2-stac.json').read_text(encoding='utf-8'))
    terrain=json.loads((ROOT/'data/fire/quito-terrain.json').read_text(encoding='utf-8'))
    west,north=terrain['origin'];length=terrain['width']*terrain['cellSize']
    bounds=[west,north-length,west+length,north]
    receipt={'scope':'existing 3.6km DSM footprint only; NOT verified full historical fire extent',
             'bounds_utm17s':bounds,'accepted_scl':[4,5,6],
             'limits':['No smoke verification','No cloud-edge buffer','Not burn severity or perimeter',
                       'No reflectance bands processed; scale/offset audit still required'], 'scenes':[]}
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='25',
                      GDAL_HTTP_MAX_RETRY='0',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif'):
        for item in catalog['features']:
            asset=item['assets']['scl'];url=asset['href']
            if not url.startswith('https://sentinel-cogs.s3.us-west-2.amazonaws.com/'):
                raise ValueError('Unexpected public COG host')
            name=item['id']+'-scl.tif';destination=OUT/name
            if destination.exists():
                with rasterio.open(destination) as src:
                    array=src.read(1);transform=src.transform;crs=src.crs;nodata=src.nodata
            else:
                with rasterio.open(url) as src:
                    if src.crs.to_epsg()!=32717 or src.res!=(20,20):raise ValueError('Unexpected SCL grid')
                    win=from_bounds(*bounds,transform=src.transform)
                    left,top=int(np.floor(win.col_off)),int(np.floor(win.row_off))
                    window=Window(left,top,int(np.ceil(win.col_off+win.width))-left,
                                  int(np.ceil(win.row_off+win.height))-top)
                    if window.width>200 or window.height>200:raise ValueError('Window budget exceeded')
                    array=src.read(1,window=window);transform=src.window_transform(window)
                    crs=src.crs;nodata=src.nodata
                with rasterio.open(destination,'w',driver='GTiff',width=array.shape[1],height=array.shape[0],
                                   count=1,dtype='uint8',crs=crs,transform=transform,nodata=nodata,
                                   compress='DEFLATE') as target:target.write(array,1)
            receipt['scenes'].append({'id':item['id'],'acquired_utc':item['properties']['datetime'],
                'scene_cloud_percent':item['properties'].get('eo:cloud_cover'),'asset_url':url,
                'native_resolution_m':20,'transform':list(transform)[:6],
                'shape':list(array.shape),'file':name,'sha256':hashlib.sha256(destination.read_bytes()).hexdigest(),
                **quality_counts(array)})
            print(item['id'],receipt['scenes'][-1]['candidate_clear_fraction'],flush=True)
    (OUT/'scene-quality.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
