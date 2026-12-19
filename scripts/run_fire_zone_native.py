"""WSL entry point: internally generated hex job ID, never shell input."""
import json
from pathlib import Path
import re
import sys
from run_fire_scenario import simulate

ROOT=Path(__file__).resolve().parents[1]

def main():
    if len(sys.argv)!=2 or not re.fullmatch(r'[0-9a-f]{32}',sys.argv[1]):raise ValueError('Invalid job ID')
    folder=ROOT/'_local/fire-jobs'/sys.argv[1]
    terrain=(folder/'terrain.json').read_bytes();plan=(folder/'plan.json').read_bytes()
    grid=json.loads(terrain)
    report=simulate(grid,json.loads(plan),terrain,plan,grid['ignition_local_xy'])
    with (folder/'case.json').open('x',encoding='utf-8') as stream:
        json.dump(report,stream,ensure_ascii=False,allow_nan=False)

if __name__=='__main__':main()
