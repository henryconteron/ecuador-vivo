import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from export_forefire_case import front_lines

class ExportTests(unittest.TestCase):
    def test_separate_fronts_keep_node_order_and_height(self):
        raw='FireDomain[x]\n    FireFront[id=2]\n        FireNode[loc=(0,0,100)]\n        FireNode[loc=(30,0,110)]\n        FireNode[loc=(0,30,120)]\n    FireFront[id=3]\n        FireNode[loc=(10,10,101)]\n        FireNode[loc=(15,10,102)]\n        FireNode[loc=(10,15,103)]'
        lines=front_lines(raw,[779580,9976170])
        self.assertEqual(len(lines),2)
        self.assertEqual(len(lines[0]),4)
        self.assertEqual(lines[0][0],lines[0][-1])
        self.assertEqual(lines[0][0][2],100)
        from pyproj import Transformer
        east,north=Transformer.from_crs(4326,32717,always_xy=True).transform(*lines[0][0][:2])
        self.assertAlmostEqual(east,779580,places=5)
        self.assertAlmostEqual(north,9976170,places=5)

    def test_reject_incomplete_front(self):
        with self.assertRaises(ValueError):front_lines('    FireFront[id=2]\n        FireNode[loc=(0,0,1)]',[0,0])
