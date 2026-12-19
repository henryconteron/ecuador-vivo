"""Prepare a small real Copernicus DSM crop; NOT a historical fire reconstruction."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.windows import from_bounds, Window
from rasterio.warp import reproject, transform_bounds
from pyproj import Transformer

ROOT=Path(__file__).resolve().parents[1]
TILE='Copernicus_DSM_COG_10_S01_00_W079_00_DEM'
URL=f'https://copernicus-dem-30m.s3.amazonaws.com/{TILE}/{TILE}.tif'
DEST=ROOT/'data/fire/quito-terrain.json'

def main():
    if DEST.exists():
        print('Existing crop retained; not overwritten'); return
    # Public geographical context near Guápulo, NOT an observed ignition coordinate.
    x,y=Transformer.from_crs(4326,32717,always_xy=True).transform(-78.472,-.199)
    west=round(x/30)*30-1800; north=round(y/30)*30+1800
    grid=from_origin(west,north,30,30); bounds=(west,north-3600,west+3600,north)
    geographic=transform_bounds('EPSG:32717','EPSG:4326',*bounds,densify_pts=21)
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',
        GDAL_HTTP_TIMEOUT='30',GDAL_HTTP_MAX_RETRY='0',VSI_CACHE=False):
        with rasterio.open(URL) as src:
            if src.crs.to_epsg()!=4326 or src.count!=1: raise ValueError('Unexpected source raster')
            window=from_bounds(*geographic,transform=src.transform)
            left=int(np.floor(window.col_off))-2; top=int(np.floor(window.row_off))-2
            width=int(np.ceil(window.width))+5; height=int(np.ceil(window.height))+5
            if width>200 or height>200 or left<0 or top<0: raise ValueError('Source crop exceeds budget')
            window=Window(left,top,width,height)
            data=src.read(1,window=window,masked=True).astype('float32').filled(np.nan)
            target=np.full((120,120),np.nan,dtype='float32')
            reproject(data,target,src_transform=src.window_transform(window),src_crs=src.crs,
                src_nodata=np.nan,dst_transform=grid,dst_crs='EPSG:32717',dst_nodata=np.nan,
                resampling=Resampling.bilinear,num_threads=1)
            original={'crs':src.crs.to_string(),'transform':list(src.transform)[:6],
                'read_window':[left,top,width,height],'nodata':src.nodata}
    if not np.isfinite(target).any(): raise ValueError('Empty crop')
    result={'version':1,'crs':'EPSG:32717','units':'m','width':120,'height':120,
        'cellSize':30,'origin':[west,north],
        'elevations':[round(float(z),3) if np.isfinite(z) else None for z in target.ravel()],
        'source':'Copernicus DEM GLO-30, AWS 2021 release; DSM, not bare earth. Quito context, not a fire reconstruction. Reprojected bilinear to UTM17S/30m.',
        'provenance':{'url':URL,'tile':TILE,'accessed_utc':datetime.now(timezone.utc).isoformat(),
            'reference':'https://registry.opendata.aws/copernicus-dem/',
            'terms':'https://copernicus-dem-30m.s3.amazonaws.com/readme.html',
            'credit':'Source: Copernicus DEM GLO-30; contains modified Copernicus data.',
            'source_raster':original,'resampling':'bilinear','surface_type':'DSM',
            'not_event_date':True,'vertical_datum':'See Copernicus DEM product specification; no vertical datum transformation applied'}}
    DEST.parent.mkdir(parents=True,exist_ok=True)
    with DEST.open('x',encoding='utf-8',newline='\n') as stream:json.dump(result,stream,ensure_ascii=False,allow_nan=False)
    print(json.dumps({'path':str(DEST),'bytes':DEST.stat().st_size,'sha256':hashlib.sha256(DEST.read_bytes()).hexdigest(),
        'valid_cells':int(np.isfinite(target).sum()),'min_m':float(np.nanmin(target)),'max_m':float(np.nanmax(target))}))

if __name__=='__main__':main()
