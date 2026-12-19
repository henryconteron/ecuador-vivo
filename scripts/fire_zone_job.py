"""Bounded public DSM window -> isolated native engine -> private GeoJSON."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.warp import transform_bounds,reproject
from rasterio.windows import from_bounds,Window
from fire_zone_model import validate_zone,zone_grid,tile_urls
from prepare_fire_scenarios import grid_wind
from export_forefire_case import front_lines

ROOT=Path(__file__).resolve().parents[1]

def write_json(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,allow_nan=False)

def status(folder,state,message,**extra):
    temp=folder/'status.tmp'
    temp.write_text(json.dumps(dict(state=state,message=message,**extra),ensure_ascii=False,allow_nan=False),encoding='utf-8')
    temp.replace(folder/'status.json')

def prepare_terrain(request):
    grid=zone_grid(request);west,north=grid['origin'];size=request['side_m']
    transform=from_origin(west,north,30,30)
    bounds=transform_bounds(32717,4326,west,north-size,west+size,north,densify_pts=21)
    url=tile_urls(bounds)[0]
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',
                       GDAL_HTTP_TIMEOUT='30',GDAL_HTTP_MAX_RETRY='0',VSI_CACHE=False):
        with rasterio.open(url) as src:
            if src.crs.to_epsg()!=4326 or src.count!=1:raise ValueError('Unexpected DSM source')
            win=from_bounds(*bounds,transform=src.transform)
            left=int(np.floor(win.col_off))-2;top=int(np.floor(win.row_off))-2
            width=int(np.ceil(win.width))+5;height=int(np.ceil(win.height))+5
            if min(left,top)<0 or max(width,height)>200 or left+width>src.width or top+height>src.height:
                raise ValueError('DSM window outside safe budget')
            win=Window(left,top,width,height)
            raw=src.read(1,window=win,masked=True).astype('float32').filled(np.nan)
            target=np.full((grid['height'],grid['width']),np.nan,dtype='float32')
            reproject(raw,target,src_transform=src.window_transform(win),src_crs=src.crs,src_nodata=np.nan,
                      dst_transform=transform,dst_crs=grid['crs'],dst_nodata=np.nan,
                      resampling=Resampling.bilinear,num_threads=1)
            provenance=dict(url=url,source_crs=src.crs.to_string(),source_transform=list(src.transform)[:6],
                            read_window=[left,top,width,height],source_nodata=src.nodata,
                            window_float32_sha256=hashlib.sha256(raw.tobytes()).hexdigest())
    if not np.isfinite(target).all():raise ValueError('DSM incompleto: no se rellenan alturas sin datos.')
    grid.update(elevations=[round(float(z),3) for z in target.ravel()],
                source='Copernicus DEM GLO-30, AWS 2021 release; DSM, not bare earth; bilinear UTM17S/30m.',
                provenance={**provenance,'accessed_utc':datetime.now(timezone.utc).isoformat(),
                            'resampling':'bilinear','surface_type':'DSM','vertical_datum':'See Copernicus DEM specification; no vertical transformation',
                            'reference':'https://registry.opendata.aws/copernicus-dem/',
                            'terms':'https://copernicus-dem-30m.s3.amazonaws.com/readme.html',
                            'credit':'Source: Copernicus DEM GLO-30; contains modified Copernicus data.'})
    return grid

def export_viewer(folder,case):
    frames=[]
    for frame in case['frames']:
        lines=front_lines(frame['raw_state'],case['southwest_utm'])
        frames.append(dict(elapsed_seconds=frame['elapsed_seconds'],requested_elapsed_seconds=frame['requested_elapsed_seconds'],
                           geojson={'type':'FeatureCollection','features':[{'type':'Feature',
                            'properties':{'role':'computed_front_not_observed','operational':False,
                                          'native_elevations_m':[p[2] for p in line]},
                            'geometry':{'type':'LineString','coordinates':[p[:2] for p in line]}} for line in lines]}))
    return dict(version=1,role='computed_front_not_observed',operational=False,field_validated=False,
                engine=case['engine'],frames=frames,source_sha256=case['source_sha256'],
                case_sha256=hashlib.sha256((folder/'case.json').read_bytes()).hexdigest(),
                request=case['plan']['request'],
                warning='DSM real de 30 m; SH1 uniforme, humedad6%, viento constante e ignición hipotéticos. No es pronóstico, reconstrucción ni área quemada observada.')

def main():
    if len(sys.argv)!=2 or not re.fullmatch(r'[0-9a-f]{32}',sys.argv[1]):raise ValueError('Invalid job ID')
    job=sys.argv[1];folder=ROOT/'_local/fire-jobs'/job
    try:
        request=validate_zone(json.loads((folder/'request.json').read_bytes()))
        status(folder,'terrain','Descargando un recorte público del DSM de 30 m…')
        terrain=prepare_terrain(request);write_json(folder/'terrain.json',terrain)
        # Existing tested rotation; .5 of twice the speed preserves user speed.
        u,v=grid_wind(request['wind_ms']*2,request['wind_from'],.5,*request['ignition'])
        plan=dict(id=job,duration_seconds=request['minutes']*60,request=request,
                  wind_steps=[dict(elapsed_seconds=0,grid_u_ms=u,grid_v_ms=v)],
                  wind_description='User hypothetical constant effective wind; true-north direction rotated into UTM17S, not measured wind',
                  role='user_experiment_NOT_forecast',field_validated=False)
        write_json(folder/'plan.json',plan)
        status(folder,'running','Calculando ForeFire sobre la zona elegida… Máximo 180 s de motor.')
        native=ROOT/'scripts/run_fire_zone_native.py'
        linux='/mnt/'+native.drive[0].lower()+native.as_posix()[2:]
        command=['wsl.exe','-d','Ubuntu','-u','root','--','timeout','--kill-after=5s','180s',
                 '/opt/ecuador-vivo/forefire/bin/python',linux,job]
        process=subprocess.run(command,capture_output=True,timeout=195,cwd=ROOT)
        (folder/'native-stdout.log').write_bytes(process.stdout);(folder/'native-stderr.log').write_bytes(process.stderr)
        if process.returncode:
            detail=process.stderr.decode('utf-8',errors='replace')
            if 'approaches domain boundary' in detail:
                raise ValueError('El frente alcanzó el margen de seguridad. Amplía la zona o reduce duración/viento; no se muestra un frente recortado.')
            raise ValueError('ForeFire no completó el caso. Reduce duración/viento; revisa WSL y el registro local del cálculo.')
        case=json.loads((folder/'case.json').read_bytes());viewer=export_viewer(folder,case)
        write_json(folder/'viewer.json',viewer)
        status(folder,'complete','Simulación experimental terminada.',result=viewer)
    except Exception as error:
        status(folder,'failed',str(error) if isinstance(error,ValueError) else
               'No se completó el recorte o el motor. Comprueba conexión, WSL y espacio local; vuelve a intentarlo.')
        raise

if __name__=='__main__':main()
