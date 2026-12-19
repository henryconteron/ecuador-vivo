"""Bounded Quito pilot contract. Coordinates are WGS84 lon/lat, not parcel claims."""
import math
from pyproj import Transformer

TO_GRID=Transformer.from_crs(4326,32717,always_xy=True)
TO_GEO=Transformer.from_crs(32717,4326,always_xy=True)
FIELDS={'center','ignition','side_m','minutes','wind_ms','wind_from'}

def number(value):
    if type(value) not in (int,float) or not math.isfinite(value):
        raise ValueError('Se requieren números finitos, no texto ni valores vacíos.')
    return value

def point(value):
    if not isinstance(value,list) or len(value)!=2:raise ValueError('Coordenadas: longitud y latitud.')
    lon,lat=map(number,value)
    if not -78.65<=lon<=-78.3 or not -.45<=lat<=-.03:
        raise ValueError('Piloto limitado a Quito centro/sur y valles: lon −78,65…−78,30; lat −0,45…−0,03.')
    return [lon,lat]

def zone_grid(request):
    side=request['side_m'];x,y=TO_GRID.transform(*request['center'],errcheck=True)
    west=round((x-side/2)/30)*30;north=round((y+side/2)/30)*30
    south=north-side;east=west+side
    ring=[list(TO_GEO.transform(a,b,errcheck=True)) for a,b in
          [(west,south),(east,south),(east,north),(west,north),(west,south)]]
    ix,iy=TO_GRID.transform(*request['ignition'],errcheck=True)
    return dict(crs='EPSG:32717',units='m',width=int(side/30),height=int(side/30),
                cellSize=30,origin=[west,north],southwest_utm=[west,south],
                ignition_local_xy=[ix-west,iy-south],ring=ring)

def validate_zone(data):
    if not isinstance(data,dict) or set(data)!=FIELDS:raise ValueError('Campos de simulación no reconocidos.')
    result={**data,'center':point(data['center']),'ignition':point(data['ignition'])}
    for key in ('side_m','minutes','wind_ms','wind_from'):number(data[key])
    if data['side_m'] not in (1800,2400,3600):raise ValueError('Elige un lado de 1800, 2400 o 3600 m.')
    if type(data['minutes']) is not int or not 5<=data['minutes']<=60:raise ValueError('Duración: 5 a 60 minutos enteros.')
    if not 0<=data['wind_ms']<=8 or not 0<=data['wind_from']<360:
        raise ValueError('Viento: 0 a 8 m/s; procedencia: 0 a menos de 360°.')
    grid=zone_grid(result);side=data['side_m']
    if not all(150<=v<=side-150 for v in grid['ignition_local_xy']):
        raise ValueError('Coloca la ignición dentro de la zona, al menos 150 m de sus bordes.')
    return result

def tile_urls(bounds):
    west,south,east,north=bounds
    if not (-79<west<east<-78 and -1<south<north<0):
        raise ValueError('Recorte fuera de la tesela geográfica del piloto Quito.')
    tile='Copernicus_DSM_COG_10_S01_00_W079_00_DEM'
    return [f'https://copernicus-dem-30m.s3.amazonaws.com/{tile}/{tile}.tif']
