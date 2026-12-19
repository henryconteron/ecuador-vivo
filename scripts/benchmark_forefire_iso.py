"""Analytical verification of ForeFire Iso, NOT Rothermel/field validation.

Pinned source IsotropicIsospeed.cpp: Iso.speed is constant normal speed (m/s).
Circular initial condition has exact continuum radius R0+v*t. Numerical nodes
are asynchronous: evaluate each at its own reported native t, not requested t.
Predeclared radial tolerance: 2m; diagnostic, not a regulatory threshold.
"""
import importlib.metadata
import json
import math
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
SPEED=0.1
RADIUS=100.
CENTER=[2500.,2500.]
TOLERANCE=2.

def native_nodes(state):
    result=[]
    for line in state.splitlines():
        if not line.strip().startswith('FireNode['):continue
        loc=re.search(r'loc=\(([^)]+)\)',line)
        time=re.search(r';t=([^;\]]+)',line)
        if not loc or not time:raise ValueError('Missing native node position/time')
        xyz=list(map(float,loc.group(1).split(',')));t=float(time.group(1))
        if len(xyz)!=3 or not all(map(math.isfinite,[*xyz,t])) or t<0:raise ValueError('Invalid native node')
        result.append((xyz,t))
    if not result:raise ValueError('No native nodes')
    return result

def node_errors(state,center,radius,speed):
    nodes=native_nodes(state)
    errors=[math.hypot(xyz[0]-center[0],xyz[1]-center[1])-(radius+speed*t) for xyz,t in nodes]
    return {'nodes':len(nodes),'max_abs_radial_error_m':max(map(abs,errors)),
            'mean_signed_radial_error_m':sum(errors)/len(errors),
            'native_node_time_range_s':[min(t for _,t in nodes),max(t for _,t in nodes)]}

def main():
    import pyforefire as forefire
    if sys.argv[1:] not in (['coarse'],['fine'],['fast-coarse'],['fast-fine']):raise ValueError('Choose coarse/fine or fast-coarse/fast-fine')
    name=sys.argv[1];increment,resolution=(1.,10.) if name.endswith('coarse') else (.5,5.)
    speed=.3 if name.startswith('fast-') else SPEED
    output=ROOT/'_local/fire-benchmarks'/('iso-circle-'+name)
    if output.exists():raise FileExistsError('Existing benchmark retained')
    output.mkdir(parents=True)
    engine=forefire.ForeFire()
    for key,value in {'Iso.speed':speed,'spatialIncrement':increment,'perimeterResolution':resolution,
                      'initialFrontDepth':20.,'minimalPropagativeFrontDepth':1.,
                      'smoothing':0.,'relax':1.,'minSpeed':0.}.items():engine[key]=value
    engine.execute('FireDomain[sw=(0,0,0);ne=(5000,5000,0);t=0]')
    engine.addLayer('propagation','Iso','propagationModel')
    # Clockwise exterior, following the startFire exterior orientation.
    engine.execute('    FireFront[id=2;domain=0;t=0]')
    for number in range(72):
        angle=-2*math.pi*number/72;ux,uy=math.cos(angle),math.sin(angle)
        engine.execute(f'        FireNode[domain=0;id={number+10};frontId=2;fdepth=20;'
                       f'loc=({CENTER[0]+RADIUS*ux:.12f},{CENTER[1]+RADIUS*uy:.12f},0);'
                       f'vel=({speed*ux:.12f},{speed*uy:.12f},0);t=0;state=init]')
    frames=[]
    for requested in (0,100,300,600):
        if requested:engine.execute(f'goTo[t={requested}]')
        raw=engine.execute('print[]')
        frames.append({'requested_seconds':requested,'raw_state':raw,
                       **node_errors(raw,CENTER,RADIUS,speed)})
    passed=all(frame['max_abs_radial_error_m']<=TOLERANCE for frame in frames)
    receipt={'status':'ANALYTICAL_ISO_VERIFICATION_PASS' if passed else 'ANALYTICAL_ISO_VERIFICATION_FAIL',
             'engine_version':importlib.metadata.version('forefire'),'mode':name,
             'spatial_increment_m':increment,'perimeter_resolution_m':resolution,
             'reference':f'R(t)=100m+{speed}m/s*t; continuum circular constant-normal-speed front',
             'center_m':CENTER,'radius0_m':RADIUS,'speed_m_s':speed,
             'predeclared_max_radial_error_m':TOLERANCE,'criteria_changed_after_run':False,
             'frames':frames,'field_validated':False,'rothermel_validated':False,
             'limits':['Idealized synthetic circle only','Nodewise asynchronous radial comparison',
                       'No historical fire or fuel/weather law tested','Not independent accreditation'],
             'upstream_source':'https://github.com/forefireAPI/forefire/blob/0c0fa267fa0e6c0041c5802d3a92a2c3ceaae27a/src/propagation/IsotropicIsospeed.cpp'}
    (output/'receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps({'status':receipt['status'],'max_error_m':max(f['max_abs_radial_error_m'] for f in frames),
                      'frames':[{k:v for k,v in f.items() if k!='raw_state'} for f in frames]}))
    if not passed:raise SystemExit(1)

if __name__=='__main__':main()
