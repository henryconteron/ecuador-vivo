import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from compare_mazar_water_indices import awei_shadow


class AweiTests(unittest.TestCase):
    def test_signed_reflectance_is_not_clipped_and_cloud_remains_nan(self):
        result = awei_shadow(*[np.array([v, v]) for v in [.02, .03, -.01, .01, .02]], np.array([True, False]))
        self.assertAlmostEqual(result[0], .09, places=6)
        self.assertTrue(np.isnan(result[1]))

    def test_mismatched_grids_rejected(self):
        with self.assertRaises(ValueError):
            awei_shadow(np.ones(2), np.ones(3), np.ones(2), np.ones(2), np.ones(2), np.ones(2, dtype=bool))


if __name__ == '__main__':
    unittest.main()
