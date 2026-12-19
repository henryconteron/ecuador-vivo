import sys
import unittest
from pathlib import Path
from shapely.geometry import box,Polygon
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from prepare_guapulo_vectors import overlap_metrics,analysis_geometry

class VectorTests(unittest.TestCase):
    def test_overlap_uses_union_and_reports_missing_extent(self):
        result=overlap_metrics([box(0,0,100,100),box(50,0,150,100)],box(0,0,100,100),'EPSG:32717')
        self.assertAlmostEqual(result['candidate_union_area_ha'],1.5)
        self.assertAlmostEqual(result['inside_crop_ha'],1)
        self.assertAlmostEqual(result['fraction_inside_crop'],2/3)
        self.assertFalse(result['case_identity_verified'])
        self.assertIsNone(result['observed_at'])

    def test_unknown_or_geographic_crs_not_used_for_hectares(self):
        with self.assertRaises(ValueError):overlap_metrics([box(0,0,1,1)],box(0,0,1,1),'EPSG:4326')

    def test_invalid_original_is_retained_and_repair_documented(self):
        original=Polygon([(0,0),(2,2),(0,2),(2,0),(0,0)])
        result,receipt=analysis_geometry(original)
        self.assertFalse(original.is_valid)
        self.assertTrue(result.is_valid)
        self.assertAlmostEqual(result.area,2)
        self.assertTrue(receipt['repair_applied'])
        self.assertFalse(receipt['independent_positional_validation'])
