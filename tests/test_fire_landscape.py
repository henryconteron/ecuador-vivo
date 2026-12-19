import unittest
import numpy as np
from scripts.prepare_fire_landscape import terrain_layers


class LandscapeTests(unittest.TestCase):
    def test_slopes_aspects_masks_and_grid_convergence(self):
        elevations=np.array([[0,30,60],[0,30,60],[0,30,60]],dtype=float)
        layers=terrain_layers(elevations,30,[779580,9979770])
        self.assertAlmostEqual(layers['slope_degrees'][1,1],45)
        self.assertEqual(layers['aspect_grid_degrees'][1,1],270)
        self.assertLess(abs(layers['aspect_true_degrees'][1,1]-270),1)
        self.assertTrue(np.isnan(layers['slope_degrees'][0,0]))
        elevations[0,1]=np.nan
        self.assertTrue(np.isnan(terrain_layers(elevations,30,[779580,9979770])['slope_degrees'][1,1]))

    def test_flat_surface_has_no_aspect(self):
        layers=terrain_layers(np.ones((3,3))*100,30,[779580,9979770])
        self.assertEqual(layers['slope_degrees'][1,1],0)
        self.assertTrue(np.isnan(layers['aspect_true_degrees'][1,1]))


if __name__=='__main__':unittest.main()
