import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from derive_mazar_water import ndwi


class MazarWaterTests(unittest.TestCase):
    def test_known_ratio_and_real_zero(self):
        result = ndwi(np.array([.3, .1]), np.array([.1, .1]), np.array([True, True]))
        np.testing.assert_allclose(result, [.5, 0], atol=1e-7)

    def test_cloud_zero_denominator_and_negative_reflectance_remain_unknown(self):
        result = ndwi(np.array([.3, 0, .01, np.nan]), np.array([.1, 0, -.02, .2]),
                      np.array([False, True, True, True]))
        self.assertTrue(np.isnan(result).all())

    def test_input_shape_mismatch_is_rejected(self):
        with self.assertRaises(ValueError):
            ndwi(np.ones((2, 2)), np.ones((2, 1)), np.ones((2, 2), dtype=bool))


if __name__ == '__main__':
    unittest.main()
