import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from benchmark_forefire_iso import node_errors

class IsoBenchmarkTests(unittest.TestCase):
    def test_analytical_radius_uses_each_native_node_time(self):
        state='FireDomain[sw=(0,0,0);t=100]\n    FireFront[t=0]\n        FireNode[loc=(111,0,0);vel=(0.1,0,0);t=110;state=moving]\n        FireNode[loc=(0,110,0);vel=(0,0.1,0);t=100;state=moving]'
        result=node_errors(state,[0,0],100,0.1)
        self.assertEqual(result['max_abs_radial_error_m'],0)
        self.assertEqual(result['nodes'],2)

    def test_invalid_output_does_not_pass(self):
        with self.assertRaises(ValueError):node_errors('FireDomain[t=100]',[0,0],100,0.1)
