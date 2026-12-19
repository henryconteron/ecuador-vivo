"""Fail-closed readiness audit. Integrity checks never imply forecast validation."""
import hashlib
import json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import rasterio

ROOT=Path(__file__).resolve().parents[1]
CASE=ROOT/'_local/fire-history/guapulo-20240924'

def main():
    acquisition=json.loads((CASE/'acquisition.json').read_text(encoding='utf-8'))
    analysis=json.loads((CASE/'spectral-change/analysis.json').read_text(encoding='utf-8'))
    municipal=json.loads((CASE/'municipal-vectors/audit.json').read_text(encoding='utf-8'))
    checked=[]
    for folder,records in [(CASE,acquisition['sources']),
                           (CASE/'spectral-change',analysis['inputs']),
                           (CASE/'municipal-vectors',municipal['sources'])]:
        for record in records:
            path=folder/record['file']
            if path.parent.resolve()!=folder.resolve():raise ValueError('Unexpected source path')
            if hashlib.sha256(path.read_bytes()).hexdigest()!=record['sha256']:
                raise ValueError('Source checksum mismatch: '+record['file'])
            checked.append(str(path.relative_to(ROOT)))
    output=CASE/'spectral-change/nbr-pre-post-difference.tif'
    if hashlib.sha256(output.read_bytes()).hexdigest()!=analysis['output_sha256']:
        raise ValueError('Analysis checksum mismatch')
    with rasterio.open(output) as src:
        if src.crs.to_epsg()!=32717 or src.res!=(20,20):raise ValueError('Grid mismatch')
        array=src.read(masked=True)
        if not np.array_equal(array.mask[0],array.mask[1]) or not np.array_equal(array.mask[0],array.mask[2]):
            raise ValueError('Support mismatch')
        np.testing.assert_allclose((array[0]-array[1]).compressed(),array[2].compressed(),atol=1e-7)
        if array[2].count()!=analysis['joint_valid_cells']:raise ValueError('Count mismatch')
    report={'reviewed_utc':datetime.now(timezone.utc).isoformat(),
            'decision':'NOT_VALIDATED_FOR_FIRE_SPREAD_FORECAST',
            'verified_scope':'local source hashes, grid, common masks, subtraction and support count ONLY',
            'source_files_verified':checked,'source_file_count':len(checked),
            'verified_spectral_cells':analysis['joint_valid_cells'],
            'field_validated':False,'independent_forecast_skill_evaluation':False,
            'missing':['Confirmed event-linked timed observed perimeters with positional uncertainty',
                       'Observed ignition or dated initial perimeter',
                       'Representative historical fuel and moisture inputs',
                       'Verified hourly wind/weather and suppression history',
                       'Predeclared acceptance criteria and held-out evaluation',
                       'Independent specialist review and intended-use scope'],
            'not_evidence_of_validation':['Passing software unit tests','Official-source attribution alone',
                                         'Visual correspondence of contours','Matching reported total hectares',
                                         'Same data used both to tune and evaluate the model']}
    (CASE/'validation-status.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'decision':report['decision'],'verified_source_files':len(checked),
                      'verified_spectral_cells':report['verified_spectral_cells']}))

if __name__=='__main__':main()
