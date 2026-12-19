import unittest
import numpy as np
from scripts.run_forefire_quito import case_arrays, domain_time


class ForeFireCaseTests(unittest.TestCase):
    def test_preserves_native_reported_time_not_requested_time(self):
        self.assertEqual(domain_time('FireDomain[sw=(0,0,0);ne=(100,100,0);t=601]\n FireFront[]'),601)
        with self.assertRaises(ValueError):domain_time('No domain')

    def test_north_up_raster_becomes_south_first_without_transposing(self):
        terrain={'crs':'EPSG:32717','units':'m','width':4,'height':3,'cellSize':30,
                 'origin':[780000,9980000],'elevations':list(range(12))}
        case=case_arrays(terrain)
        self.assertEqual(case['altitude'].shape,(1,1,3,4))
        np.testing.assert_array_equal(case['altitude'][0,0,0],[8,9,10,11])
        np.testing.assert_array_equal(case['altitude'][0,0,-1],[0,1,2,3])
        self.assertEqual(case['southwest_utm'],[780000,9979910])
        self.assertEqual(case['width_m'],120)
        with self.assertRaises(ValueError):case_arrays({**terrain,'elevations':[None]*12})
        with self.assertRaises(ValueError):case_arrays({**terrain,'crs':'EPSG:4326'})


if __name__=='__main__':unittest.main()
