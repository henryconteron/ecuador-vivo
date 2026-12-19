"""Explicit sensitivity hypotheses, not calibrated midflame conversion or hindcast."""
import csv
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
from pyproj import Geod,Transformer

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'_local/fire-scenarios'

def grid_wind(speed,from_degrees,factor,lon,lat):
    if not all(map(math.isfinite,(speed,from_degrees,factor,lon,lat))) or speed<0 or not 0<=from_degrees<=360 or factor not in (.25,.5,.75):
        raise ValueError('Unsupported sensitivity hypothesis')
    if speed==0:return 0.,0.
    # Geodesic towards the downwind bearing, then normalize projected direction:
    # rotate true-north wind into UTM axes without applying map-scale to speed.
    end_lon,end_lat,_=Geod(ellps='WGS84').fwd(lon,lat,(from_degrees+180)%360,100)
    project=Transformer.from_crs(4326,32717,always_xy=True)
    x,y=project.transform(lon,lat);end_x,end_y=project.transform(end_lon,end_lat)
    dx,dy=end_x-x,end_y-y;length=math.hypot(dx,dy)
    return speed*factor*dx/length,speed*factor*dy/length

def main():
    weather=ROOT/'_local/fire-history/guapulo-20240924/weather-era5'
    source=weather/'source.json';receipt=json.loads((weather/'receipt.json').read_text(encoding='utf-8'))
    if hashlib.sha256(source.read_bytes()).hexdigest()!=receipt['source_sha256']:raise ValueError('Weather changed')
    with (weather/'hourly.csv').open(encoding='utf-8') as stream:
        rows={datetime.fromisoformat(row['time_utc'].replace('Z','+00:00')).isoformat():row for row in csv.DictReader(stream)}
    OUT.mkdir(exist_ok=True)
    for name,factor in [('era5-f025',.25),('era5-f050',.5),('era5-f075',.75)]:
        destination=OUT/(name+'-plan.json')
        if destination.exists():raise FileExistsError('Existing plan retained')
        entries=[]
        for elapsed,time in [(0,'2024-09-24T18:00:00Z'),(3600,'2024-09-24T19:00:00Z')]:
            row=rows[datetime.fromisoformat(time.replace('Z','+00:00')).isoformat()];speed=float(row['wind_speed_10m']);direction=float(row['wind_direction_10m'])
            u,v=grid_wind(speed,direction,factor,-78.472,-.199)
            entries.append({'elapsed_seconds':elapsed,'source_time_utc':time,'source_speed_10m_ms':speed,
                            'source_from_true_north_degrees':direction,'grid_u_ms':u,'grid_v_ms':v})
        plan={'id':name,'factor':factor,'duration_seconds':7200,'wind_steps':entries,
              'weather_source_sha256':receipt['source_sha256'],
              'role':'sensitivity_NOT_reconstruction_or_forecast','field_validated':False,
              'ignition_time_hypothetical':True,'weather_anchor_utc':'2024-09-24T18:00:00Z',
              'limits':['Regional ERA5 spatially uniform','Factor is arbitrary sensitivity hypothesis, not measured reduction',
                        'Not probability/confidence interval','SH1 and fuel moisture hypothetical',
                        'No suppression or observed initial perimeter','Hourly winds held constant until next entry']}
        destination.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Three explicit public-weather sensitivity plans prepared')

if __name__=='__main__':main()
