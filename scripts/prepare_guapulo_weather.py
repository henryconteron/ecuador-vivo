"""Public ERA5 regional context; never observed/midflame wind or fuel moisture."""
import csv
from datetime import datetime,timedelta,timezone
import hashlib
import json
import math
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'_local/fire-history/guapulo-20240924/weather-era5'
URL='https://archive-api.open-meteo.com/v1/archive'
PARAMETERS={'latitude':-.199,'longitude':-78.472,'start_date':'2024-09-23','end_date':'2024-09-28',
            'models':'era5','elevation':'nan','cell_selection':'nearest','timezone':'GMT',
            'wind_speed_unit':'ms','hourly':'temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m,precipitation'}

def wind_components(speed,direction):
    if speed is None or direction is None:return None,None
    if not all(map(math.isfinite,(speed,direction))) or speed<0 or not 0<=direction<=360:
        raise ValueError('Invalid meteorological wind')
    angle=math.radians(direction)
    return -speed*math.sin(angle),-speed*math.cos(angle)

def local_time(utc):
    value=datetime.fromisoformat(utc)
    if value.tzinfo is not None:raise ValueError('Expected API UTC without suffix')
    return value.replace(tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=-5))).isoformat()

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    path=OUT/'source.json'
    if path.exists():raw=path.read_bytes()
    else:
        response=requests.get(URL,params=PARAMETERS,timeout=(10,45));response.raise_for_status()
        raw=response.content
        data=json.loads(raw)
        if data.get('error'):raise ValueError('Provider error')
        path.write_bytes(raw)
    data=json.loads(raw)
    if data['utc_offset_seconds']!=0:raise ValueError('Require explicit UTC')
    expected={'temperature_2m':'°C','relative_humidity_2m':'%',
              'wind_speed_10m':'m/s','wind_direction_10m':'°','precipitation':'mm'}
    if any(data['hourly_units'].get(key)!=unit for key,unit in expected.items()):raise ValueError('Unexpected units')
    hourly=data['hourly'];times=hourly['time']
    if len(times)!=144 or any(len(hourly[key])!=len(times) for key in expected):raise ValueError('Incomplete hourly record')
    parsed=[datetime.fromisoformat(t) for t in times]
    if any(b-a!=timedelta(hours=1) for a,b in zip(parsed,parsed[1:])):raise ValueError('Irregular timestamps')
    rows=[]
    for index,t in enumerate(times):
        values={key:hourly[key][index] for key in expected}
        if any(v is not None and not math.isfinite(v) for v in values.values()):raise ValueError('Nonfinite weather')
        humidity=values['relative_humidity_2m']
        if humidity is not None and not 0<=humidity<=100:raise ValueError('Invalid air humidity')
        u,v=wind_components(values['wind_speed_10m'],values['wind_direction_10m'])
        rows.append({'time_utc':t+'Z','time_ecuador':local_time(t),**values,'u_true_east_ms':u,'v_true_north_ms':v})
    with (OUT/'hourly.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    receipt={'source':'ERA5 via Open-Meteo','role':'regional_reanalysis_NOT_station_or_midflame_wind',
             'query':PARAMETERS,'endpoint':URL,'source_sha256':hashlib.sha256(raw).hexdigest(),
             'accessed_utc':datetime.now(timezone.utc).isoformat(),
             'returned_grid_center':[data['longitude'],data['latitude']],
             'grid_elevation_m':data.get('elevation'),'spatial_resolution':'ERA5 API grid0.25deg, approx25km',
             'downscaling_disabled':True,'hours':len(rows),'field_validated':False,
             'source_reference':'https://open-meteo.com/en/docs/historical-weather-api',
             'credit':'ERA5 / Copernicus Climate Change Service, delivered by Open-Meteo',
             'limits':['Not station measurements','Terrain wind effects unresolved at DSM30m scale',
                       '10m wind not midflame; no automatic reduction factor',
                       'Air humidity not fuel moisture','UTC interval differs from Ecuador local calendar days',
                       'Reanalysis uses retrospective information; not an archived forecast',
                       'Components use true geographic east/north, not UTM grid axes',
                       'Not connected automatically to a historical fire reconstruction'],
             'range':{key:[min(v for v in hourly[key] if v is not None),max(v for v in hourly[key] if v is not None)]
                      for key in expected if any(v is not None for v in hourly[key])}}
    (OUT/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'hours':len(rows),'grid_center':receipt['returned_grid_center'],'range':receipt['range']}))

if __name__=='__main__':main()
