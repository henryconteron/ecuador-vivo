"""Small aligned Sentinel2 B8A/B12 dNBR, not calibrated burn severity/area.

Provider offset policy: https://github.com/Element84/earth-search/discussions/26
Formula: https://burnseverity.cr.usgs.gov/glossary
Native20m bands, common QA intersection, no spatial/temporal gap filling.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.windows import from_bounds

ROOT=Path(__file__).resolve().parents[1]
CASE=ROOT/'_local/fire-history/guapulo-20240924'
OUT=CASE/'spectral-change'

def reflectance(raw,scale,offset,applied):
    if type(applied) is not bool:raise ValueError('Offset policy unknown')
    if not np.isfinite([scale,offset]).all() or scale<=0:raise ValueError('Invalid calibration')
    values=raw.astype('float64')*scale+(0 if applied else offset)
    values[raw==0]=np.nan
    return values

def nbr(nir,swir):
    if nir.shape!=swir.shape:raise ValueError('Band shape mismatch')
    total=nir+swir
    valid=np.isfinite(nir)&np.isfinite(swir)&(nir>=0)&(swir>=0)&(total>0)
    result=np.full(nir.shape,np.nan)
    np.divide(nir-swir,total,out=result,where=valid)
    return result

def joint_mask(before,after,radius=2):
    if before.shape!=after.shape or before.ndim!=2:raise ValueError('QA grid mismatch')
    # Land classes only. Water is excluded, not interpreted as unburned land.
    valid=np.isin(before,[4,5])&np.isin(after,[4,5])
    padded=np.pad(valid,radius,constant_values=False)
    result=np.ones_like(valid)
    for row in range(2*radius+1):
        for col in range(2*radius+1):
            result&=padded[row:row+valid.shape[0],col:col+valid.shape[1]]
    return result

def main():
    if OUT.exists():raise FileExistsError('Existing analysis retained; refuse overwrite')
    OUT.mkdir()
    catalog=json.loads((CASE/'sentinel2-stac.json').read_text(encoding='utf-8'))
    identifiers=['S2A_17MQV_20240917_0_L2A','S2A_17MQV_20241007_0_L2A']
    scenes=[next(item for item in catalog['features'] if item['id']==identifier) for identifier in identifiers]
    arrays=[];qa=[];inputs=[]
    with rasterio.open(CASE/(identifiers[0]+'-scl.tif')) as src:
        grid=src.transform;crs=src.crs;shape=src.shape;bounds=src.bounds
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='25',
                      GDAL_HTTP_MAX_RETRY='0',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif'):
        for item in scenes:
            with rasterio.open(CASE/(item['id']+'-scl.tif')) as src:
                if src.transform!=grid or src.shape!=shape or src.crs!=crs:raise ValueError('SCL alignment mismatch')
                qa.append(src.read(1))
            bands=[]
            for key in ('nir08','swir22','visual'):
                asset=item['assets'][key];url=asset['href']
                if not url.startswith('https://sentinel-cogs.s3.us-west-2.amazonaws.com/'):raise ValueError('Unexpected COG host')
                with rasterio.open(url) as src:
                    if src.crs!=crs:raise ValueError('Unexpected source CRS')
                    window=from_bounds(*bounds,transform=src.transform)
                    if key!='visual' and (src.res!=(20,20) or src.window_transform(window)!=grid):
                        raise ValueError('Analytical bands must share native20m grid')
                    # Rasterio returns raw DN, without automatic scale/offset.
                    data=src.read(window=window,out_shape=(src.count,*shape),
                                  resampling=Resampling.nearest)
                    record={'scene':item['id'],'asset':key,'url':url,
                            'source_scales':list(src.scales),'source_offsets':list(src.offsets),
                            'source_nodata':src.nodata,'source_window':list(window.flatten())}
                name=item['id']+'-'+key+'.tif'
                with rasterio.open(OUT/name,'w',driver='GTiff',width=shape[1],height=shape[0],count=data.shape[0],
                                   dtype=str(data.dtype),crs=crs,transform=grid,nodata=0,compress='DEFLATE') as dst:
                    dst.write(data)
                record.update(file=name,sha256=hashlib.sha256((OUT/name).read_bytes()).hexdigest())
                if key!='visual':
                    metadata=asset['raster:bands'][0]
                    applied=item['properties'].get('earthsearch:boa_offset_applied')
                    # Fixed original COG collection: explicitly preserve provider's
                    # already-applied flag even when STAC retains original offset.
                    record.update(stac_scale=metadata['scale'],stac_offset=metadata['offset'],
                                  boa_offset_applied=applied,effective_offset=0 if applied else metadata['offset'])
                    bands.append(reflectance(data[0],metadata['scale'],metadata['offset'],applied))
                inputs.append(record)
                print(item['id'],key,flush=True)
            arrays.append(nbr(*bands))
    valid=joint_mask(*qa)&np.isfinite(arrays[0])&np.isfinite(arrays[1])
    before=np.where(valid,arrays[0],np.nan);after=np.where(valid,arrays[1],np.nan)
    difference=before-after
    output=OUT/'nbr-pre-post-difference.tif'
    with rasterio.open(output,'w',driver='GTiff',width=shape[1],height=shape[0],count=3,dtype='float32',
                       crs=crs,transform=grid,nodata=-9999.,compress='DEFLATE') as dst:
        for band,(name,values) in enumerate(zip(('NBR_pre_B8A_B12','NBR_post_B8A_B12','dNBR_pre_minus_post'),(before,after,difference)),1):
            dst.write(np.where(valid,values,-9999).astype('float32'),band);dst.set_band_description(band,name)
    from plot_guapulo_change import main as plot_comparison
    plot_comparison()
    receipt={'case_id':'guapulo-20240924','operational':False,'field_validated':False,
             'role':'spectral_change_NOT_burned_area_or_spread_validation','scenes':identifiers,
             'formula':'NBR=(B8A-B12)/(B8A+B12); dNBR=NBR_pre-NBR_post',
             'crs':str(crs),'transform':list(grid)[:6],'shape':shape,'native_resolution_m':20,
             'qa':'intersection SCL4/5 in both dates; eroded by square radius2cells=40m; outside invalid',
             'joint_valid_cells':int(valid.sum()),'joint_valid_fraction':float(valid.mean()),
             'inputs':inputs,'output_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),
             'difference_range':[float(np.nanmin(difference)),float(np.nanmax(difference))],
             'limits':['No smoke verification','No terrain illumination correction','No burn threshold/severity classes',
                       'Not full verified historical extent','Other changes within20days possible',
                       'B8A narrow NIR, not identical to B8 or Landsat NBR','No observed timed fire perimeter'],
             'sources':['https://github.com/Element84/earth-search/discussions/26','https://burnseverity.cr.usgs.gov/glossary']}
    (OUT/'analysis.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'joint_valid_fraction':receipt['joint_valid_fraction'],'output':str(output)}))

if __name__=='__main__':main()
