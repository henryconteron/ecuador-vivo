"""Run one fixed experimental wind plan in isolated WSL ForeFire process."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import sys
import numpy as np
from run_forefire_quito import case_arrays,domain_time

ROOT=Path(__file__).resolve().parents[1]

def requested_times(duration):
    if type(duration) is not int or duration<=0:raise ValueError('Positive integer duration required')
    return list(range(0,duration,300))+[duration]

def simulate(data,plan,source_bytes,plan_bytes,ignition=None):
    import pyforefire as forefire
    import pyforefire.helpers as helpers
    name=plan['id'];case=case_arrays(data)
    altitude=case['altitude'];height,width=altitude.shape[-2:];lx,ly=float(case['width_m']),float(case['height_m'])
    engine=forefire.ForeFire();table=helpers.get_fuels_table('RothermelAndrews2018')()
    engine['fuelsTable']=table;engine['propagationModel']='RothermelAndrews2018'
    for key,value in {'spatialIncrement':3.,'perimeterResolution':15.,'initialFrontDepth':20.,
                      'minimalPropagativeFrontDepth':10.,'minSpeed':0.,'windReductionFactor':1.,
                      'atmoNX':width,'atmoNY':height}.items():engine[key]=value
    engine.execute(f'FireDomain[sw=(0,0,0);ne=({lx},{ly},0);t=0]')
    engine.addScalarLayer('data','altitude',0.,0.,0.,lx,ly,0.,altitude)
    np.testing.assert_allclose(engine.getDoubleArray('altitude'),altitude,rtol=0,atol=0)
    engine.addIndexLayer('table','fuel',0.,0.,0.,lx,ly,0.,np.ones((1,1,height,width),dtype=np.int32))
    wind_u=np.zeros((1,2,height,width));wind_u[:,0,:,:]=1.
    wind_v=np.zeros_like(wind_u);wind_v[:,1,:,:]=1.
    engine.addScalarLayer('windScalDir','windU',0.,0.,0.,lx,ly,0.,wind_u)
    engine.addScalarLayer('windScalDir','windV',0.,0.,0.,lx,ly,0.,wind_v)
    engine.addLayer('propagation','RothermelAndrews2018','propagationModel')
    for step in plan['wind_steps']:
        command=f"trigger[wind;loc=(0,0,0);vel=({step['grid_u_ms']},{step['grid_v_ms']},0)]"
        if step['elapsed_seconds']:command+=f"@t={step['elapsed_seconds']}"
        engine.execute(command)
    if ignition is None:ignition=[(width//2+.5)*data['cellSize'],(height-height//2-.5)*data['cellSize']]
    engine.execute(f'startFire[loc=({ignition[0]},{ignition[1]},0);t=0]')
    frames=[]
    for second in requested_times(plan['duration_seconds']):
        if second:engine.execute(f'goTo[t={second}]')
        raw=engine.execute('print[]')
        positions=[tuple(map(float,m.split(','))) for m in re.findall(r'loc=\(([^)]+)\)',raw)]
        if not positions or any(not 15<x<lx-15 or not 15<y<ly-15 for x,y,_ in positions):
            raise ValueError('Front absent or approaches domain boundary; expand domain before display')
        frames.append({'requested_elapsed_seconds':second,'elapsed_seconds':domain_time(raw),
                       'raw_state':raw,'nodes':raw.count('FireNode')})
    report={'status':'experimental_scenario_NOT_historical_reconstruction',
            'id':name,'plan':plan,'plan_sha256':hashlib.sha256(plan_bytes).hexdigest(),
            'operational':False,'field_validated':False,'engine':'ForeFire '+importlib.metadata.version('forefire'),
            'propagation_model':'RothermelAndrews2018','source':data['source'],
            'source_sha256':hashlib.sha256(source_bytes).hexdigest(),
            'grid':{k:data[k] for k in ('crs','width','height','cellSize','origin')},
            'southwest_utm':case['southwest_utm'],'ignition_local_xy':ignition,
            'altitude_roundtrip_verified':True,'fuel':'SH1 everywhere, helper moisture6%; hypothesis, NOT mapped/observed',
            'fuel_table':table,'wind':plan.get('wind_description',f"ERA5 regional hourly ×{plan.get('factor')}; uncalibrated sensitivity proxy, not measured midflame wind"),
            'boundary_margin_m':15,'frames':frames}
    return report


def main():
    if len(sys.argv)!=2 or sys.argv[1] not in ('era5-f025','era5-f050','era5-f075'):raise ValueError('Fixed scenario required')
    name=sys.argv[1];base=ROOT/'_local/fire-scenarios';output=base/name
    if output.exists():raise FileExistsError('Existing run retained')
    plan_source=base/(name+'-plan.json');source=ROOT/'data/fire/quito-terrain.json'
    report=simulate(json.loads(source.read_bytes()),json.loads(plan_source.read_bytes()),source.read_bytes(),plan_source.read_bytes())
    frames=report['frames']
    output.mkdir();(output/'case.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'id':name,'frames':len(frames),'final_native_seconds':frames[-1]['elapsed_seconds'],
                      'final_nodes':frames[-1]['nodes'],'field_validated':False}))

if __name__=='__main__':main()
