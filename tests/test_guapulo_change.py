import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from prepare_guapulo_change import reflectance,nbr,joint_mask

class ChangeTests(unittest.TestCase):
    def test_declared_applied_offset_not_applied_twice(self):
        value=reflectance(np.array([0,2000]),0.0001,-0.1,True)
        self.assertTrue(np.isnan(value[0]))
        self.assertAlmostEqual(value[1],0.2)
        self.assertAlmostEqual(reflectance(np.array([2000]),0.0001,-0.1,False)[0],0.1)
        with self.assertRaises(ValueError):reflectance(np.array([2000]),0.0001,-0.1,None)

    def test_nbr_change_sign_and_invalid_denominator(self):
        before=nbr(np.array([0.6,0.,np.nan]),np.array([0.2,0.,0.1]))
        after=nbr(np.array([0.2]),np.array([0.4]))
        self.assertAlmostEqual((before[:1]-after)[0],5/6)
        self.assertTrue(np.isnan(before[1:]).all())
        with self.assertRaises(ValueError):nbr(np.ones((2,2)),np.ones((2,1)))

    def test_joint_mask_excludes_water_clouds_and_buffer(self):
        pre=np.full((9,9),4,dtype='uint8');post=pre.copy();post[4,4]=9
        pre[1,1]=6
        mask=joint_mask(pre,post,radius=1)
        self.assertFalse(mask[4,3]);self.assertFalse(mask[1,1])
        self.assertTrue(mask[6,6]);self.assertFalse(mask[0,6])
