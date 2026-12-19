import sys
import unittest
from pathlib import Path
import numpy as np
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_guapulo_scenes import quality_counts

class QualityTests(unittest.TestCase):
    def test_clouds_unknown_and_nodata_not_clear(self):
        result=quality_counts(np.array([[0,4,5],[6,7,9]],dtype='uint8'))
        self.assertEqual(result['candidate_clear_cells'],3)
        self.assertEqual(result['candidate_clear_fraction'],0.5)
        self.assertEqual(result['classes']['0'],1)
        self.assertFalse(result['smoke_free_verified'])

    def test_unknown_classes_rejected(self):
        with self.assertRaises(ValueError):quality_counts(np.array([[12]],dtype='uint8'))

    def test_historical_record_does_not_claim_reconstruction(self):
        path=Path(__file__).resolve().parents[1]/'data/fire/guapulo-2024-evidence.json'
        data=json.loads(path.read_text(encoding='utf-8'))
        self.assertFalse(data['field_validated'])
        self.assertIsNone(data['observed_ignition_coordinate'])
        self.assertEqual(data['timed_observed_perimeters'],[])
        sources={s['id'] for s in data['sources']}
        for event in data['timeline']:self.assertIn(event['source_id'],sources)
