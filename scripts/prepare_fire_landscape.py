"""Export the REAL existing Quito DSM and full-grid derivatives, not a fire run.

Run with the GIS/Studio venv. Creates a NEW output directory; never overwrites.
No network access and no invented fuels/weather. A solver-specific landscape
adapter and validated fuel parameterization are still required for ForeFire.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
from pyproj import Transformer, Geod

ROOT=Path(__file__).resolve().parents[1]


def terrain_layers(z,step,origin):
    z=np.asarray(z,dtype=float)
    if z.ndim!=2 or min(z.shape)<3 or not np.isfinite(step) or step<=0:
        raise ValueError('A metric grid with at least 3x3 cells is required')
    slope=np.full(z.shape,np.nan);grid_aspect=slope.copy();true_aspect=slope.copy()
    centre=z[1:-1,1:-1]
    valid=np.isfinite(centre)&np.isfinite(z[1:-1,:-2])&np.isfinite(z[1:-1,2:])&np.isfinite(z[:-2,1:-1])&np.isfinite(z[2:,1:-1])
    dx=(z[1:-1,2:]-z[1:-1,:-2])/(2*step)
    dy=(z[2:,1:-1]-z[:-2,1:-1])/(2*step)  # southward row derivative
    gradient=np.hypot(dx,dy)
    slope[1:-1,1:-1]=np.where(valid,np.degrees(np.arctan(gradient)),np.nan)
    aspect=(np.degrees(np.arctan2(-dx,dy))+360)%360
    aspect_valid=valid&(gradient>1e-12)
    grid_aspect[1:-1,1:-1]=np.where(aspect_valid,aspect,np.nan)
    # Resolve true-north bearing directly, rather than guessing the sign of UTM
    # convergence: inverse-project each centre and a point 1 projected metre
    # downslope, then obtain its WGS84 geodesic azimuth.
    rows,cols=np.indices(centre.shape)
    east=origin[0]+(cols+1.5)*step;north=origin[1]-(rows+1.5)*step
    inverse=Transformer.from_crs(32717,4326,always_xy=True)
    lon,lat=inverse.transform(east,north)
    az=np.radians(aspect)
    lon2,lat2=inverse.transform(east+np.sin(az),north+np.cos(az))
    bearing,_,_=Geod(ellps='WGS84').inv(lon,lat,lon2,lat2)
    true_aspect[1:-1,1:-1]=np.where(aspect_valid,(bearing+360)%360,np.nan)
    return {'elevation_m':z.copy(),'slope_degrees':slope,
            'aspect_grid_degrees':grid_aspect,'aspect_true_degrees':true_aspect}


def main():
    source=ROOT/'data/fire/quito-terrain.json'
    output=ROOT/'_local/fire-landscapes/quito-glo30'
    if output.exists():raise FileExistsError('Existing landscape retained; choose a new reviewed version explicitly')
    data=json.loads(source.read_text(encoding='utf-8'))
    if data['crs']!='EPSG:32717' or data['units']!='m':raise ValueError('Unexpected source CRS/units')
    z=np.array([np.nan if v is None else v for v in data['elevations']],dtype=float).reshape(data['height'],data['width'])
    layers=terrain_layers(z,data['cellSize'],data['origin'])
    output.mkdir(parents=True)
    manifest={'status':'topography_prepared_NOT_a_fire_simulation','source':data['source'],
              'source_json_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
              'source_provenance':data.get('provenance',{}),'crs':'EPSG:32717',
              'cell_size_m':data['cellSize'],'origin':data['origin'],
              'dimensions':[data['width'],data['height']],
              'derivatives':'central differences, four cardinal neighbours; borders/NoData invalid',
              'true_aspect':'WGS84 azimuth to inverse-projected 1m downslope offset; undefined on flat cells',
              'limits':['DSM, not bare-earth terrain','30m support; no new higher-resolution observations',
                        'Slope uses projected metric spacing without local scale-factor correction',
                        'No fuel map, moisture, weather or fire propagation calculated'],
              'files':{}}
    for name,array in layers.items():
        path=output/(name+'.tif')
        with rasterio.open(path,'w',driver='GTiff',width=data['width'],height=data['height'],
                           count=1,dtype='float32',crs='EPSG:32717',
                           transform=from_origin(*data['origin'],data['cellSize'],data['cellSize']),
                           nodata=-9999,compress='deflate') as dst:
            dst.write(np.where(np.isfinite(array),array,-9999).astype('float32'),1)
            dst.update_tags(SOURCE=data['source'],ROLE='topography_only_not_fire_forecast',
                            UNITS='m' if name=='elevation_m' else 'degrees')
        manifest['files'][path.name]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                                    'bytes':path.stat().st_size,'valid_cells':int(np.isfinite(array).sum())}
    (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'output':str(output),'files':manifest['files']},indent=2))


if __name__=='__main__':main()
