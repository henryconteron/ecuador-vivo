"""Experimental AWEIsh at native SWIR 20 m support. Not validated water area."""
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.windows import from_bounds, Window
from rasterio.warp import reproject, Resampling
from PIL import Image

BASE = Path(__file__).resolve().parents[1] / '_local/mazar-research'


def awei_shadow(blue, green, nir, swir1, swir2, valid):
    arrays = [np.asarray(a, dtype='float64') for a in [blue, green, nir, swir1, swir2]]
    if any(a.shape != valid.shape for a in arrays):
        raise ValueError('All bands and QA must share a grid')
    result = arrays[0]+2.5*arrays[1]-1.5*(arrays[2]+arrays[3])-.25*arrays[4]
    return np.where(valid & np.all(np.isfinite(arrays), axis=0), result, np.nan)


def main():
    cache = BASE / 'spectral-c1-crops'
    records = []
    for folder in ['detail-frame', 'upstream-frame']:
        frame = json.loads((BASE/folder/'frame.json').read_bytes())
        # Align to actual B11 grid origin, not arbitrary rounding or a fake 10m SWIR.
        catalogs = sorted(cache.glob('*-catalog.json'))
        out = BASE/folder/'awei-experimental'
        out.mkdir(exist_ok=True)
        for catalog in catalogs:
            item = next(f for f in json.loads(catalog.read_bytes())['features'] if '_T17MQT_' in f['id'])
            asset_grid = item['assets']['swir16']['proj:transform']
            west = asset_grid[2]+np.floor((frame['transform'][2]-asset_grid[2])/20)*20
            north = asset_grid[5]+np.ceil((frame['transform'][5]-asset_grid[5])/20)*20
            width = int(np.ceil((frame['transform'][2]+1800-west)/20))
            height = int(np.ceil((north-(frame['transform'][5]-2600))/20))
            transform = from_origin(west, north, 20, 20)
            bounds = rasterio.transform.array_bounds(height, width, transform)
            bands = {}; valid = np.ones((height, width), dtype=bool); sources = []
            for key in ['blue', 'green', 'nir', 'swir16', 'swir22', 'scl']:
                asset = item['assets'][key]; metadata = asset['raster:bands'][0]
                path = cache/f"{item['id']}-{folder}-{key}.tif"
                if not path.exists():
                    url = asset['href']
                    if not url.startswith('https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/'):
                        raise ValueError('Unexpected host')
                    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_TIMEOUT='25', GDAL_HTTP_MAX_RETRY='1'):
                        with rasterio.open(url) as src:
                            if src.crs.to_epsg() != 32717:
                                raise ValueError('Wrong CRS')
                            window = from_bounds(*bounds, transform=src.transform)
                            left, top = int(np.floor(window.col_off)), int(np.floor(window.row_off))
                            window = Window(left, top, int(np.ceil(window.col_off+window.width))-left, int(np.ceil(window.row_off+window.height))-top)
                            if max(window.width, window.height)>400 or min(left, top)<0:
                                raise ValueError('Window budget')
                            data = src.read(1, window=window)
                            with rasterio.open(path, 'w', driver='GTiff', width=data.shape[1], height=data.shape[0], count=1,
                                               dtype=data.dtype, crs=src.crs, transform=src.window_transform(window), nodata=0, compress='deflate') as dst:
                                dst.write(data, 1)
                target = np.full((height, width), np.nan, dtype='float32')
                with rasterio.open(path) as src:
                    raw = src.read(1).astype('float32'); raw[raw == metadata.get('nodata', 0)] = np.nan
                    reproject(raw, target, src_transform=src.transform, src_crs=src.crs, src_nodata=np.nan,
                              dst_transform=transform, dst_crs=src.crs, dst_nodata=np.nan,
                              resampling=Resampling.nearest if key=='scl' else Resampling.average)
                valid &= np.isfinite(target)
                bands[key] = target if key=='scl' else target*metadata['scale']+metadata['offset']
                sources.append(dict(band=key, url=asset['href'], sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                    scale=metadata.get('scale'), offset=metadata.get('offset')))
            valid &= np.isin(bands['scl'], [4, 5, 6])
            index = awei_shadow(*[bands[k] for k in ['blue','green','nir','swir16','swir22']], valid)
            day = catalog.name[:10]
            with rasterio.open(out/f'{day}-awei.tif', 'w', driver='GTiff', width=width, height=height, count=1,
                               dtype='float32', crs='EPSG:32717', transform=transform, nodata=np.nan, compress='deflate') as dst:
                dst.write(index.astype('float32'),1)
            yy,xx=np.indices(index.shape); unknown=~np.isfinite(index)
            rgb=np.full((*index.shape,3), [237,240,226],dtype='uint8')
            rgb[index>0]=[32,138,188];rgb[unknown]=[224,226,219];rgb[unknown&((xx+yy)%6<1)]=[155,165,157]
            Image.fromarray(rgb).save(out/f'{day}-map.png')
            # Threshold sensitivity is not an accuracy score; no area change is inferred.
            counts={str(t):int((index>t).sum()) for t in [-.02,0,.02]}
            records.append(dict(reach=folder,date=day,source_id=item['id'],sources=sources,transform=list(transform)[:6],
                                width=width,height=height,valid_fraction=float(valid.mean()),candidate_counts=counts))
            print(folder,day,counts,flush=True)
    (BASE/'awei-experimental-receipt.json').write_text(json.dumps(dict(
        status='EXPERIMENTAL_NOT_VALIDATED',formula='blue+2.5*green-1.5*(nir+swir1)-0.25*swir2',
        reference='https://knowledge.dea.ga.gov.au/_modules/dea_tools/bandindices/',
        method='Signed calibrated reflectance retained; QA SCL4/5/6; 10m bands averaged to native20m SWIR grid',
        limits='No clipping negatives. QA20m. Threshold sensitivity is not accuracy. Shadows and mixed pixels remain. No whole-reservoir area/volume.',records=records),indent=2),encoding='utf-8')


if __name__=='__main__':
    main()
