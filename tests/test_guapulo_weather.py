import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from prepare_guapulo_weather import wind_components,local_time

class WeatherTests(unittest.TestCase):
    def test_wind_direction_is_from_not_towards(self):
        u,v=wind_components(10,0)
        self.assertAlmostEqual(u,0);self.assertAlmostEqual(v,-10)
        u,v=wind_components(10,90)
        self.assertAlmostEqual(u,-10);self.assertAlmostEqual(v,0,places=10)
        self.assertEqual(wind_components(None,90),(None,None))
        with self.assertRaises(ValueError):wind_components(-1,0)

    def test_ecuador_local_date_rollover(self):
        self.assertEqual(local_time('2024-09-24T02:00'),'2024-09-23T21:00:00-05:00')
