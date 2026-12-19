"""Run with the isolated engine Python; no network or Studio dependencies."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENGINE_PYTHON = ROOT / '_local/fire-engine/runtime312/python/python.exe' if sys.platform == 'win32' else sys.executable


def execute(data=None, verify=False):
    return subprocess.run([
        str(ENGINE_PYTHON), '-I',
        str(ROOT / 'scripts/fire_engine.py'), *(['--verify'] if verify else [])],
        input=None if verify else json.dumps(data).encode(), capture_output=True, timeout=15)


class FireEngineTests(unittest.TestCase):
    def test_constant_slope_without_wind_advances_upslope(self):
        for aspect in (0, 90, 180, 270):
            process = execute({'wind_kmh': 0, 'slope_degrees': 20, 'aspect_degrees': aspect})
            self.assertEqual(process.returncode, 0, process.stderr)
            result = json.loads(process.stdout)
            self.assertAlmostEqual(result['results']['direction'], (aspect + 180) % 360)
            self.assertEqual(result['assumptions']['slope_degrees'], 20)
            self.assertEqual(result['inputs']['aspect_degrees'], aspect)
            self.assertAlmostEqual(result['head_horizontal_distance_m'],
                                   result['head_distance_m'] * __import__('math').cos(__import__('math').radians(20)))

    def test_slope_rejects_missing_orientation_and_invalid_values(self):
        for data in [{'slope_degrees': 20}, {'slope_degrees': -1},
                     {'slope_degrees': 60, 'aspect_degrees': 0},
                     {'slope_degrees': 20, 'aspect_degrees': True}]:
            self.assertEqual(execute(data).returncode, 2)

    def test_custom_moisture_is_preserved_and_changes_tl8_spread(self):
        dry = {'dead_1h': 6, 'dead_10h': 7, 'dead_100h': 8, 'live_herb': 90, 'live_woody': 120}
        wet = {**dry, 'dead_1h': 20, 'dead_10h': 22, 'dead_100h': 24}
        first = execute({'moisture_percent': dry})
        second = execute({'moisture_percent': wet})
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        a, b = json.loads(first.stdout), json.loads(second.stdout)
        self.assertEqual(b['inputs']['moisture_percent'], wet)
        self.assertEqual(b['assumptions']['moisture_fraction_dry_mass']['moisture_one_hour'], .2)
        self.assertLess(b['results']['spread_rate'], a['results']['spread_rate'])

    def test_partial_or_invalid_moisture_is_not_silently_defaulted(self):
        for data in [None, {}, {'dead_1h': 10}, {'dead_1h': '6'}, []]:
            self.assertEqual(execute({'moisture_percent': data}).returncode, 2)

    def test_meteorological_wind_from_north_advances_south(self):
        for origin in (0, 90, 180, 270):
            process = execute({'wind_from_degrees': origin, 'wind_kmh': 10})
            self.assertEqual(process.returncode, 0, process.stderr)
            result = json.loads(process.stdout)
            self.assertAlmostEqual(result['results']['direction'], (origin + 180) % 360)

    def test_reproduces_published_example_not_ecuador_validation(self):
        process = execute(verify=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        report = json.loads(process.stdout)
        self.assertTrue(report['passed'])
        self.assertFalse(report['field_validation'])

    def test_uniform_case_has_units_and_no_geographic_forecast(self):
        process = execute({'fuel': 'TL8', 'wind_kmh': 10, 'minutes': 60})
        self.assertEqual(process.returncode, 0, process.stderr)
        result = json.loads(process.stdout)
        self.assertFalse(result['operational'])
        self.assertEqual(result['units']['spread_rate'], 'km/h')
        self.assertAlmostEqual(result['head_distance_m'], result['results']['spread_rate'] * 1000)
        self.assertEqual(result['assumptions']['slope_degrees'], 0)
        self.assertNotIn('geometry', result)

    def test_rejects_untrusted_or_nonphysical_inputs(self):
        for value in [{'fuel': '../x'}, {'wind_kmh': True}, {'wind_kmh': float('nan')},
                      {'wind_kmh': -1}, {'minutes': 0}, {'minutes': 10000},
                      {'command': 'anything'}, {'wind_kmh': '10'}, []]:
            with self.subTest(value=value):
                self.assertEqual(execute(value).returncode, 2)


if __name__ == '__main__':
    unittest.main()
