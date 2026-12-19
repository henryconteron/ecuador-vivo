"""Bounded, offline surface-fire calculations. NOT a geographic fire forecast.

Usage: isolated-python -I scripts/fire_engine.py --verify
       isolated-python -I scripts/fire_engine.py < inputs.json
The optional runtime is prepared by tools/fire/setup-engine.ps1.
"""
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_local/fire-engine/site'))
import pyrothermel as p


def _number(data, name, default, minimum, maximum):
    value = data.get(name, default)
    if type(value) not in (int, float) or not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError(f'{name}: finite number in [{minimum}, {maximum}] required')
    return value


def calculate(data):
    if not isinstance(data, dict) or set(data) - {'fuel', 'wind_kmh', 'minutes', 'wind_from_degrees', 'moisture_percent', 'slope_degrees', 'aspect_degrees'}:
        raise ValueError('Unsupported fire scenario fields')
    fuel = data.get('fuel', 'TL8')
    if fuel not in ('TL8', 'GR1'):
        raise ValueError('Fuel must be TL8 or GR1 (hypothetical standard model)')
    wind = _number(data, 'wind_kmh', 10, 0, 40)
    minutes = _number(data, 'minutes', 60, 1, 180)
    direction = _number(data, 'wind_from_degrees', 0, 0, 359)
    slope = _number(data, 'slope_degrees', 0, 0, 45)
    if slope > 0 and 'aspect_degrees' not in data:
        raise ValueError('A non-flat slope requires an explicit downslope aspect')
    aspect = _number(data, 'aspect_degrees', 0, 0, 359)
    defaults = {'dead_1h': 6, 'dead_10h': 7, 'dead_100h': 8, 'live_herb': 90, 'live_woody': 120}
    moisture_input = data.get('moisture_percent', defaults)
    if not isinstance(moisture_input, dict) or set(moisture_input) != set(defaults):
        raise ValueError('All five fuel moisture classes are required')
    moisture_values = {key: _number(moisture_input, key, value, 1, 60 if key.startswith('dead_') else 300)
                       for key, value in defaults.items()}
    moisture = p.MoistureScenario(*(moisture_values[key] / 100 for key in defaults))
    run = p.PyrothermelRun(p.FuelModel.from_existing(fuel), moisture, wind,
                          wind_input_mode='direct_midflame', slope=slope, aspect=aspect, wind_direction=direction)
    results = run.run_surface_fire_in_direction_of_max_spread()
    if any(not math.isfinite(value) or value < 0 for value in results.values()):
        raise ValueError('Engine produced an invalid result')
    surface_distance = results['spread_rate'] * 1000 * minutes / 60
    # Constant plane: vertical/horizontal gradient along the heading, then
    # horizontal = surface / sqrt(1 + directional_gradient**2).
    directional_gradient = math.tan(math.radians(slope)) * math.cos(math.radians(results['direction'] - aspect))
    horizontal_distance = surface_distance / math.sqrt(1 + directional_gradient ** 2)
    return {
        'schema_version': 1, 'engine': 'Pyrothermel 0.1.4 / Behave',
        'status': 'hypothetical_homogeneous_surface_fire', 'operational': False,
        'inputs': {'fuel': fuel, 'wind_kmh': wind, 'minutes': minutes,
                   'wind_from_degrees': direction, 'moisture_percent': moisture_values,
                   'slope_degrees': slope, 'aspect_degrees': aspect if slope else None},
        'assumptions': {'slope_degrees': slope, 'uniform_fuel': True,
                        'slope_source': 'user_hypothesis_constant_not_dem',
                        'aspect_convention': 'downslope clockwise from north; undefined when flat',
                        'wind_height': 'midflame; NOT 10 m station wind',
                        'moisture_source': 'user_hypothesis' if 'moisture_percent' in data else 'standard_default',
                        'moisture_fraction_dry_mass': {
                            name: getattr(moisture, name) for name in (
                                'moisture_one_hour', 'moisture_ten_hour',
                                'moisture_hundred_hour', 'moisture_live_herbaceous',
                                'moisture_live_woody')}},
        'units': {'spread_rate': 'km/h', 'flame_length': 'm',
                  'fireline_intensity': 'kW/m', 'reaction_intensity': 'kW/m²',
                  'scorch_height': 'm', 'midflame_windspeed': 'km/h', 'direction': 'degrees'},
        'results': results,
        'head_distance_m': surface_distance,
        'head_horizontal_distance_m': horizontal_distance,
        'distance_convention': 'engine surface distance; horizontal projection on hypothetical constant plane',
        'warnings': ['Not calibrated for Ecuador; standard US fuel models are hypothetical.',
                     'Steady-state head distance, not an observed perimeter or burned area.',
                     'Does not use the displayed DEM, weather observations, spotting or suppression.',
                     'Do not use for evacuation or emergency decisions.'],
    }


def verify_reference():
    """Reproduce pinned upstream example.md FINAL crown routine, surface regime.

    Do not compare these numbers with the separate surface-only routine: the
    upstream final crown calculation gives different results even in surface mode.
    This is a reproducibility check, NOT independent field validation.
    """
    moisture = p.MoistureScenario.from_existing(
        dead_fuel_moisture_class='low', live_fuel_moisture_class='moderate')
    fuel = p.FuelModel.from_existing('TL8')
    rows = []
    for wind, expected in ((0, (.035297, .850504, 182.940784)),
                           (10, (.047152, .971693, 244.386618)),
                           (20, (.067316, 1.144599, 348.895334))):
        run = p.PyrothermelRun(fuel, moisture, wind, wind_input_mode='ten_meter',
                              canopy_base_height=2.5, canopy_bulk_density=.1,
                              canopy_cover=.5, canopy_height=20, canopy_ratio=.6)
        run.run_surface_fire_in_direction_of_max_spread()
        result = run.run_crown_fire_scott_and_reinhardt()
        actual = [result[k] for k in ('spread_rate', 'flame_length', 'fireline_intensity')]
        rows.append({'wind_kmh_at_10m': wind, 'actual': actual, 'expected': expected,
                     'passed': result['fire_type'] == 'surface' and all(
                         abs(a-b) <= .00000051 for a, b in zip(actual, expected))})
    return {'passed': all(row['passed'] for row in rows), 'field_validation': False,
            'reference': 'pyrothermel-0.1.4/example.md, results_final',
            'absolute_tolerance': .00000051, 'rows': rows}


if __name__ == '__main__':
    try:
        if sys.argv[1:] == ['--verify']:
            output = verify_reference()
        elif not sys.argv[1:]:
            raw = sys.stdin.buffer.read(4097)
            if len(raw) > 4096:
                raise ValueError('Input exceeds 4096 bytes')
            output = calculate(json.loads(raw))
        else:
            raise ValueError('Only --verify or JSON on stdin supported')
        print(json.dumps(output, ensure_ascii=True, allow_nan=False))
        if output.get('passed') is False:
            sys.exit(1)
    except (ValueError, TypeError) as error:
        print(json.dumps({'error': str(error)}), file=sys.stderr)
        sys.exit(2)
