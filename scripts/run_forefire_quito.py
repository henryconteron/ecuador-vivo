"""Spatial engine integration on REAL Quito DSM, with HYPOTHETICAL SH1 fuel/wind.

Not a forecast, reconstruction, Ecuador calibration or reproduction of the reel.
Run in WSL's /opt/ecuador-vivo/forefire environment. No HTTP server or inputs.
References: ForeFire2.5.0 bindings/helpers; upstream source audit commit
0c0fa267fa0e6c0041c5802d3a92a2c3ceaae27a (tests/python/percolation.py,
bindings/python/src/pyforefire/_pyforefire.cpp, src/NCXYZTDataLayer.h).
"""
import hashlib
import importlib.metadata
import json
import re
import sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]


def domain_time(state):
    match=re.search(r'^FireDomain\[.*;t=([+\d.eE-]+)\]',state)
    if not match or not np.isfinite(float(match.group(1))):raise ValueError('Missing native domain time')
    return float(match.group(1))


def case_arrays(data):
    if data.get('crs')!='EPSG:32717' or data.get('units')!='m':
        raise ValueError('Explicit metric UTM17S source required')
    width,height,step=data['width'],data['height'],data['cellSize']
    if not all(type(v) is int and 3<=v<=200 for v in (width,height)) or not np.isfinite(step) or step<=0:
        raise ValueError('Grid outside the bounded case budget')
    if any(value is None for value in data['elevations']):
        raise ValueError('NoData cannot be invented as zero altitude; masked case adapter required')
    north_up=np.asarray(data['elevations'],dtype=np.float64).reshape(height,width)
    if not np.isfinite(north_up).all():raise ValueError('Invalid elevations')
    return {'altitude':np.ascontiguousarray(np.flipud(north_up)[None,None,:,:]),
            'southwest_utm':[data['origin'][0],data['origin'][1]-height*step],
            'width_m':width*step,'height_m':height*step}


def main():
    import pyforefire as forefire
    import pyforefire.helpers as helpers
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    source=ROOT/'data/fire/quito-terrain.json'
    if sys.argv[1:] not in ([],['--flat-control']):raise ValueError('Only --flat-control is supported')
    flat=bool(sys.argv[1:])
    output=ROOT/('_local/fire-landscapes/quito-flat-control-sh1' if flat else '_local/fire-landscapes/quito-forefire-sh1')
    if output.exists():raise FileExistsError('Existing case retained; refuse overwrite')
    data=json.loads(source.read_text(encoding='utf-8'));case=case_arrays(data)
    altitude=case['altitude'];height,width=altitude.shape[-2:]
    if flat:altitude=np.full_like(altitude,float(altitude.mean()))
    lx,ly=float(case['width_m']),float(case['height_m'])
    engine=forefire.ForeFire()
    fuel_table=helpers.get_fuels_table('RothermelAndrews2018')()
    engine['fuelsTable']=fuel_table
    engine['propagationModel']='RothermelAndrews2018'
    for key,value in {'spatialIncrement':3.,'perimeterResolution':15.,
                      'initialFrontDepth':20.,'minimalPropagativeFrontDepth':10.,
                      'minSpeed':0.,'windReductionFactor':1.,'atmoNX':width,'atmoNY':height}.items():
        engine[key]=value
    engine.execute(f'FireDomain[sw=(0,0,0);ne=({lx},{ly},0);t=0]')
    engine.addScalarLayer('data','altitude',0.,0.,0.,lx,ly,0.,altitude)
    # Verify native round-trip axis/order before registering the propagation law.
    returned=engine.getDoubleArray('altitude')
    np.testing.assert_allclose(returned,altitude,rtol=0,atol=0)
    fuel=np.ones((1,1,height,width),dtype=np.int32)  # SH1 everywhere: hypothesis, NOT land cover
    engine.addIndexLayer('table','fuel',0.,0.,0.,lx,ly,0.,fuel)
    wind_u=np.zeros((1,2,height,width),dtype=np.float64);wind_u[:,0,:,:]=1.
    wind_v=np.zeros_like(wind_u);wind_v[:,1,:,:]=1.
    engine.addScalarLayer('windScalDir','windU',0.,0.,0.,lx,ly,0.,wind_u)
    engine.addScalarLayer('windScalDir','windV',0.,0.,0.,lx,ly,0.,wind_v)
    engine.addLayer('propagation','RothermelAndrews2018','propagationModel')
    engine.execute('trigger[wind;loc=(0,0,0);vel=(3,0,0);t=0]')
    ignition=[(width//2+.5)*data['cellSize'],(height-height//2-.5)*data['cellSize']]
    engine.execute(f'startFire[loc=({ignition[0]},{ignition[1]},0);t=0]')
    frames=[]
    for second in range(0,601,60):
        if second:engine.execute(f'goTo[t={second}]')
        state=engine.execute('print[]')
        if 'FireNode' not in state:raise RuntimeError('Front missing; do not publish a successful case')
        frames.append({'requested_elapsed_seconds':second,'elapsed_seconds':domain_time(state),
                       'raw_state':state,'nodes':state.count('FireNode')})
    report={'status':'spatial_integration_REAL_DSM_HYPOTHETICAL_FUEL_WEATHER',
            'operational':False,'field_validated':False,'engine':'ForeFire '+importlib.metadata.version('forefire'),
            'terrain_mode':'FLAT_CONTROL_NOT_OBSERVED_TERRAIN' if flat else 'REAL_DSM',
            'propagation_model':'RothermelAndrews2018','source':data['source'],
            'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'grid':{k:data[k] for k in ('crs','width','height','cellSize','origin')},
            'southwest_utm':case['southwest_utm'],'ignition_local_xy':ignition,
            'altitude_roundtrip_verified':True,'grid_registration':'cell centres; rows south-to-north in engine',
            'fuel':'SH1 everywhere, published helper table; NOT measured Ecuador fuel',
            'wind':'constant local-grid velocity (3,0)m/s, hypothetical; reduction factor1',
            'fuel_table':fuel_table,'initial_front_depth_m':20,
            'limits':['No observed ignition/time','No measured fuel map or weather',
                      'Not compared with a historical fire','Native outputs need geographic front adapter'],
            'frames':frames}
    output.mkdir(parents=True)
    (output/'case.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    # Use the native helper only for this diagnostic plot; preserve all raw states
    # for a separately tested multi-front/holes geographic exporter.
    figure,axis=plt.subplots(figsize=(9,8))
    axis.imshow(altitude[0,0],origin='lower',extent=[0,lx,0,ly],cmap='gist_earth')
    from matplotlib.patches import PathPatch
    for frame in frames:
        for path in helpers.printToPathe(frame['raw_state']):
            axis.add_patch(PathPatch(path,fill=False,color=plt.cm.autumn(frame['elapsed_seconds']/600),linewidth=1))
    axis.set(xlabel='East from local origin (m)',ylabel='North from local origin (m)',
             title=('FLAT CONTROL' if flat else 'REAL Quito DSM')+' / HYPOTHETICAL SH1 + wind\nForeFire integration test — NOT a forecast')
    figure.tight_layout();figure.savefig(output/'preview.png',dpi=160);plt.close(figure)
    print(json.dumps({'output':str(output),'frames':len(frames),'final_nodes':frames[-1]['nodes'],
                      'altitude_roundtrip_verified':True,'field_validated':False}))


if __name__=='__main__':main()
