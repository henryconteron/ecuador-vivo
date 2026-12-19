"""Execute the official ForeFire quick-start in the isolated WSL environment.

This is an installation smoke test, NOT Ecuador validation or a terrain fire run.
Official reference: https://forefire.readthedocs.io/en/latest/getting_started/quickstart.html
"""
import importlib.metadata
import json
from pathlib import Path
import platform
import pyforefire as forefire


def main():
    engine=forefire.ForeFire()
    engine.execute('FireDomain[sw=(0,0,0);ne=(10000,10000,0);t=0]')
    engine.addLayer('propagation','Iso','propagationModel')
    engine.execute('startFire[loc=(5000,5000,0.0)]')
    engine.execute('step[dt=1000]')
    state=engine.execute('print[]')
    if not isinstance(state,str) or 'FireNode' not in state:
        raise RuntimeError('Official example did not return front nodes')
    report={'status':'official_quickstart_executed_not_field_validated',
            'reference':'https://forefire.readthedocs.io/en/latest/getting_started/quickstart.html',
            'python':platform.python_version(),'platform':platform.platform(),
            'packages':{d.metadata['Name']:d.version for d in importlib.metadata.distributions()},
            'model':'Iso (official installation example, not Rothermel)',
            'terrain_used':False,'ecuador_validation':False,
            'node_record_count':state.count('FireNode'),'raw_state':state}
    output=Path(__file__).resolve().parents[1]/'_local/fire-engine-linux/official-smoke.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x',encoding='utf-8') as stream:
        json.dump(report,stream,ensure_ascii=False,indent=2)
    print(json.dumps({'receipt':str(output),'forefire_version':importlib.metadata.version('forefire'),
                      'node_record_count':report['node_record_count'],'ecuador_validation':False}))


if __name__=='__main__':main()
