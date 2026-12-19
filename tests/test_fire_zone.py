import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from fire_zone_model import validate_zone, zone_grid, tile_urls
from run_fire_scenario import requested_times


class ZoneTests(unittest.TestCase):
    def test_non_multiple_of_five_minutes_includes_final_state(self):
        self.assertEqual(requested_times(420),[0,300,420])
        self.assertEqual(requested_times(600),[0,300,600])

    def request(self):
        return dict(center=[-78.5,-.22],ignition=[-78.5,-.22],side_m=2400,
                    minutes=10,wind_ms=1,wind_from=270)

    def test_metric_grid_and_ignition_are_aligned(self):
        request=validate_zone(self.request()); grid=zone_grid(request)
        self.assertEqual(grid['width'],80)
        self.assertEqual(grid['height'],80)
        self.assertEqual(grid['cellSize'],30)
        self.assertTrue(all(100<v<2300 for v in grid['ignition_local_xy']))
        self.assertEqual(grid['ring'][0],grid['ring'][-1])

    def test_rejects_unsupported_extent_and_unbounded_work(self):
        for key,value in [('center',[-79,-2]),('side_m',100000),('minutes',61),
                          ('wind_ms',float('nan')),('wind_from',True),
                          ('ignition',[-78.6,-.3])]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                validate_zone({**self.request(),key:value})
        with self.assertRaises(ValueError):validate_zone({**self.request(),'url':'https://evil.test'})

    def test_only_fixed_public_tile_endpoint(self):
        urls=tile_urls([ -78.52,-.24,-78.48,-.2 ])
        self.assertEqual(len(urls),1)
        self.assertIn('S01_00_W079_00',urls[0])
        self.assertTrue(urls[0].startswith('https://copernicus-dem-30m.s3.amazonaws.com/'))

    def test_ignition_requires_margin_from_boundary(self):
        r=self.request(); r['ignition']=[-78.4893,-.22]
        with self.assertRaises(ValueError):validate_zone(r)

if __name__=='__main__':unittest.main()
