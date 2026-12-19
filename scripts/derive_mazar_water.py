"""Bounded calibrated Sentinel-2 NDWI candidates, with explicit unknown cells."""
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
import requests
from rasterio.transform import Affine
from rasterio.windows import from_bounds, Window
from rasterio.warp import reproject, Resampling, transform_geom
from rasterio.features import shapes
from PIL import Image, ImageOps

BASE = Path(__file__).resolve().parents[1] / '_local/mazar-research'
CAT = BASE / 'satellite-catalog-20261020T053016Z'


def ndwi(green, nir, valid):
    if green.shape != nir.shape or valid.shape != green.shape:
        raise ValueError('NDWI inputs must share one grid and shape')
    denominator = green + nir
    support = valid & np.isfinite(denominator) & (denominator > 0) & (green >= 0) & (nir >= 0)
    result = np.full(green.shape, np.nan, dtype='float32')
    np.divide(green - nir, denominator, out=result, where=support)
    return result


def main():
    sources = json.loads((BASE / 'satellite-screen/rgb/receipt.json').read_bytes())['sources']
    cache = BASE / 'spectral-c1-crops'
    cache.mkdir(exist_ok=True)
    items = {}
    for source in sources:
        rawdate = source['id'].split('_')[2]
        day = f'{rawdate[:4]}-{rawdate[4:6]}-{rawdate[6:]}'
        catalog = cache / f'{day}-catalog.json'
        if not catalog.exists():
            response = requests.post('https://earth-search.aws.element84.com/v1/search', json=dict(
                collections=['sentinel-2-c1-l2a'], bbox=[-78.64, -2.63, -78.62, -2.60],
                datetime=f'{day}T00:00:00Z/{day}T23:59:59Z', limit=10), timeout=30)
            response.raise_for_status()
            catalog.write_bytes(response.content)
        candidates = [f for f in json.loads(catalog.read_bytes())['features'] if '_T17MQT_' in f['id']]
        if len(candidates) != 1:
            raise ValueError('Ambiguous Collection 1 scene')
        items[source['id']] = candidates[0]
    receipts = []
    for folder in ['detail-frame', 'upstream-frame']:
        root = BASE / folder
        frame = json.loads((root / 'frame.json').read_bytes())
        grid = Affine(*frame['transform'])
        height, width = frame['height'], frame['width']
        bounds = rasterio.transform.array_bounds(height, width, grid)
        out = root / 'ndwi-c1'
        out.mkdir(exist_ok=True)
        arrays = []
        for source in sources:
            item = items[source['id']]
            bands = {}
            provenance = []
            for key in ['green', 'nir', 'scl']:
                asset = item['assets'][key]
                url = asset['href']
                if not url.startswith('https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/'):
                    raise ValueError('Unexpected asset host')
                metadata = asset['raster:bands'][0]
                if key != 'scl' and not all(k in metadata for k in ['scale', 'offset', 'nodata']):
                    raise ValueError('Missing reflectance calibration')
                path = cache / f"{item['id']}-{folder}-{key}.tif"
                if not path.exists():
                    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_TIMEOUT='30', GDAL_HTTP_MAX_RETRY='1'):
                        with rasterio.open(url) as src:
                            if str(src.crs) != frame['crs']:
                                raise ValueError('Unexpected CRS')
                            win = from_bounds(*bounds, transform=src.transform)
                            left, top = int(np.floor(win.col_off)), int(np.floor(win.row_off))
                            win = Window(left, top, int(np.ceil(win.col_off+win.width))-left, int(np.ceil(win.row_off+win.height))-top)
                            if max(win.width, win.height) > 400 or min(left, top) < 0:
                                raise ValueError('Window budget exceeded')
                            array = src.read(1, window=win)
                            profile = dict(driver='GTiff', height=array.shape[0], width=array.shape[1], count=1,
                                           dtype=array.dtype, crs=src.crs, transform=src.window_transform(win),
                                           nodata=metadata.get('nodata', 0), compress='deflate')
                            with rasterio.open(path, 'w', **profile) as dst:
                                dst.write(array, 1)
                target = np.zeros((height, width), dtype='float32')
                with rasterio.open(path) as src:
                    reproject(rasterio.band(src, 1), target, src_transform=src.transform, src_crs=src.crs,
                              dst_transform=grid, dst_crs=frame['crs'], resampling=Resampling.nearest)
                bands[key] = target
                provenance.append(dict(band=key, url=url, scale=metadata.get('scale'), offset=metadata.get('offset'),
                                       sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
            valid = np.isin(bands['scl'], [4, 5, 6]) & (bands['green'] != 0) & (bands['nir'] != 0)
            reflectance = {key: bands[key]*item['assets'][key]['raster:bands'][0]['scale'] + item['assets'][key]['raster:bands'][0]['offset'] for key in ['green', 'nir']}
            index = ndwi(reflectance['green'], reflectance['nir'], valid)
            rawdate = source['id'].split('_')[2]
            day = f'{rawdate[:4]}-{rawdate[4:6]}-{rawdate[6:]}'
            classification = np.full(index.shape, 255, dtype='uint8')
            classification[np.isfinite(index)] = (index[np.isfinite(index)] > 0).astype('uint8')
            profile = dict(driver='GTiff', height=height, width=width, count=1, crs=frame['crs'], transform=grid, compress='deflate')
            with rasterio.open(out / f'{day}-ndwi.tif', 'w', **profile, dtype='float32', nodata=np.nan) as dst:
                dst.write(index, 1)
            with rasterio.open(out / f'{day}-candidates.tif', 'w', **profile, dtype='uint8', nodata=255) as dst:
                dst.write(classification, 1)
            features = [dict(type='Feature', properties=dict(date=day, status='NDWI>0 candidate; not validated'),
                             geometry=transform_geom(frame['crs'], 'EPSG:4326', geometry))
                        for geometry, value in shapes(classification, mask=classification == 1, transform=grid)]
            (out / f'{day}.geojson').write_text(json.dumps(dict(type='FeatureCollection', features=features)), encoding='utf-8')
            # Quiet optical context; blue is derived candidate water, hatching is unknown.
            rgb = Image.open(root / 'optical-sequence' / f'{day}.png').convert('RGB')
            context = np.array(Image.blend(ImageOps.grayscale(rgb).convert('RGB'), Image.new('RGB', rgb.size, '#eff2e7'), .78))
            context[classification == 1] = [38, 137, 190]
            yy, xx = np.indices(index.shape)
            unknown = classification == 255
            context[unknown] = [231, 231, 225]
            context[unknown & ((xx+yy) % 10 < 2)] = [169, 174, 168]
            Image.fromarray(context).save(out / f'{day}-map.png')
            # Separate QA classifier view: never silently replace NDWI results.
            qa_context = np.array(Image.blend(ImageOps.grayscale(rgb).convert('RGB'), Image.new('RGB', rgb.size, '#eff2e7'), .78))
            qa_context[bands['scl'] == 6] = [38, 137, 190]
            qa_unknown = ~np.isin(bands['scl'], [4, 5, 6])
            qa_context[qa_unknown] = [231, 231, 225]
            qa_context[qa_unknown & ((xx+yy) % 10 < 2)] = [169, 174, 168]
            Image.fromarray(qa_context).save(out / f'{day}-scl-map.png')
            arrays.append(classification)
            receipts.append(dict(reach=folder, date=day, source_id=item['id'], sources=provenance,
                                 observable_fraction=float(np.isfinite(index).mean()), water_candidate_pixels=int((classification == 1).sum()),
                                 scl_water_pixels=int((bands['scl'] == 6).sum()),
                                 negative_reflectance_pixels=int((valid & ((reflectance['green'] < 0) | (reflectance['nir'] < 0))).sum()),
                                 threshold=0, validated=False, grid=frame['transform'], crs=frame['crs']))
            print(folder, day, 'observable', round(float(np.isfinite(index).mean()), 3), flush=True)
        common = np.all(np.stack(arrays) != 255, axis=0)
        with rasterio.open(out / 'common-support.tif', 'w', **profile, dtype='uint8', nodata=255) as dst:
            dst.write(common.astype('uint8'), 1)
    (BASE / 'ndwi-c1-receipt.json').write_text(json.dumps(dict(
        method='NDWI=(green-nir)/(green+nir); explicit STAC scale+offset applied once; SCL4/5/6; nonnegative reflectance; positive denominator',
        limits='Unvalidated threshold. SCL native20m. Unknown is not dry land. Crops are not whole-reservoir areas. No change percent or volume inferred.',
        status='EXPERIMENTAL_NOT_VALIDATED; negative reflectance excludes parts of water; not a complete shoreline',
        records=receipts), indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
