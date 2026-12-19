"""Local display products only: RGB and fixed-scale radar pseudocolor."""
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.warp import reproject, Resampling
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image, ImageFilter

BASE = Path(__file__).resolve().parents[1] / '_local/mazar-research'


def main():
    colors = LinearSegmentedColormap.from_list('mazar', ['#082e50', '#176a88', '#59adad', '#c5d7bd', '#ecd9ac'])
    rgb = BASE / 'satellite-screen/rgb'
    sources = json.loads((rgb / 'receipt.json').read_bytes())['sources']
    for folder in ['detail-frame', 'upstream-frame']:
        root = BASE / folder
        frame = json.loads((root / 'frame.json').read_bytes())
        shape = (frame['height'], frame['width'])
        grid = Affine(*frame['transform'])
        out = root / 'optical-sequence'
        out.mkdir(exist_ok=True)
        entries = []
        for source in sources:
            path = rgb / source['file']
            if hashlib.sha256(path.read_bytes()).hexdigest() != source['sha256']:
                raise ValueError('RGB source changed')
            target = np.zeros((3, *shape), dtype='uint8')
            with rasterio.open(path) as src:
                for band in range(3):
                    reproject(rasterio.band(src, band+1), target[band], src_transform=src.transform, src_crs=src.crs,
                              dst_transform=grid, dst_crs=frame['crs'], resampling=Resampling.nearest)
            raw_date = source['id'].split('_')[2]
            day = f'{raw_date[:4]}-{raw_date[4:6]}-{raw_date[6:]}'
            image = out / f'{day}.png'
            Image.fromarray(np.moveaxis(target, 0, -1)).save(image)
            entries.append(dict(date_utc=day, image=image.name, source_id=source['id'], image_sha256=hashlib.sha256(image.read_bytes()).hexdigest()))
        (out / 'sequence.json').write_text(json.dumps(dict(frames=entries), indent=2), encoding='utf-8')
        # Fixed orientation aid, not a per-date shoreline or validated water mask.
        water = np.zeros(shape, dtype=bool)
        qa_records = json.loads((BASE / 'satellite-screen/receipt.json').read_bytes())['records']
        provenance = []
        for record in qa_records:
            if record['id'] not in [s['id'] for s in sources]:
                continue
            path = BASE / 'satellite-screen' / record['file']
            if hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
                raise ValueError('SCL source changed')
            classes = np.zeros(shape, dtype='uint8')
            with rasterio.open(path) as src:
                reproject(rasterio.band(src, 1), classes, src_transform=src.transform, src_crs=src.crs,
                          dst_transform=grid, dst_crs=frame['crs'], resampling=Resampling.nearest)
            water |= classes == 6
            provenance.append(dict(id=record['id'], sha256=record['sha256']))
        if not water.any():
            raise ValueError('No optical reference water candidates')
        mask_image = Image.fromarray(water.astype('uint8') * 255)
        corridor = np.asarray(mask_image.filter(ImageFilter.MaxFilter(21))) > 0
        edge = water & ~(np.asarray(mask_image.filter(ImageFilter.MinFilter(3))) > 0)
        mask_image.save(root / 'reference-water-candidates.png')
        (root / 'reference-mask.json').write_text(json.dumps(dict(
            sources=provenance, method='Union of SCL class 6 on selected optical dates; 100 m Chebyshev display corridor',
            status='Fixed unvalidated orientation aid, NOT changing shoreline or measured area',
            background='Sentinel-2 provider RGB 2026-08-13', crs=frame['crs'], transform=frame['transform']), indent=2), encoding='utf-8')
        background = np.asarray(Image.open(out / '2026-08-13.png').convert('RGB')).copy()
        if background.shape != (*shape, 3):
            raise ValueError('Background grid mismatch')
        for entry in entries:
            path = out / entry['image']
            natural = np.asarray(Image.open(path).convert('RGB')).copy()
            natural[edge] = [255, 221, 80]
            Image.fromarray(natural).save(out / (entry['date_utc'] + '-context.png'))
        for suffix, pixels in [('radar-sequence', 'pixels'), ('radar-sequence-2026', 'pixels-2026-s1c')]:
            seq = root / suffix
            manifest = json.loads((seq / 'sequence.json').read_bytes())
            for entry in manifest['frames']:
                path = BASE / 'radar-20261020T053524Z' / pixels / (entry['source_id'] + '-vv.tif')
                if hashlib.sha256(path.read_bytes()).hexdigest() != entry['source_sha256']:
                    raise ValueError('Radar source changed')
                target = np.full(shape, np.nan, dtype='float32')
                with rasterio.open(path) as src:
                    reproject(rasterio.band(src, 1), target, src_transform=src.transform, src_crs=src.crs, src_nodata=src.nodata,
                              dst_transform=grid, dst_crs=frame['crs'], dst_nodata=np.nan, resampling=Resampling.nearest)
                valid = np.isfinite(target) & (target > 0)
                normalized = np.zeros(shape)
                normalized[valid] = np.clip((10*np.log10(target[valid]) + 30)/35, 0, 1)
                rgba = colors(normalized, bytes=True)
                rgba[~valid, 3] = 0
                Image.fromarray(rgba).save(seq / (entry['date_utc'] + '-color.png'))
                context = background.copy()
                overlay = corridor & valid
                context[overlay] = np.rint(.85*rgba[overlay, :3] + .15*background[overlay]).astype('uint8')
                context[edge] = [255, 221, 80]
                Image.fromarray(context).save(seq / (entry['date_utc'] + '-context.png'))
    print('Prepared RGB and radar pseudocolor, unchanged scientific values; no water classification.')


if __name__ == '__main__':
    main()
