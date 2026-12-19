import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from prepare_fire_scenarios import grid_wind

class ScenarioPlanTests(unittest.TestCase):
    def test_from_east_flows_west_on_central_meridian(self):
        u,v=grid_wind(4,90,.5,-81,-.2)
        self.assertAlmostEqual(u,-2,places=5)
        self.assertAlmostEqual(v,0,places=5)

    def test_rotation_preserves_speed_and_rejects_unknown_factor(self):
        import math
        u,v=grid_wind(4,0,.25,-78.472,-.199)
        self.assertAlmostEqual(math.hypot(u,v),1)
        self.assertLess(v,0)
        with self.assertRaises(ValueError):grid_wind(4,0,2,-78.472,-.199)
