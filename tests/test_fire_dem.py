import tempfile
from pathlib import Path
import unittest
import numpy as np
import rasterio
from rasterio.transform import from_origin
from scripts.prepare_fire_dem import prepare

class FireDemTests(unittest.TestCase):
    def test_crop_keeps_grid_and_nodata_without_overwriting(self):
        with tempfile.TemporaryDirectory() as folder:
            src=Path(folder)/'fixture.tif'; out=Path(folder)/'terrain.json'
            with rasterio.open(src,'w',driver='GTiff',width=3,height=3,count=1,dtype='float32',
                crs='EPSG:32717',transform=from_origin(780000,9980000,30,30),nodata=-9999) as raster:
                raster.write(np.array([[100,101,102],[110,-9999,112],[120,121,122]],dtype='float32'),1)
            result=prepare(src,out,'Synthetic test fixture, not field observations',1,1,2,2)
            self.assertEqual(result['origin'],[780030,9979970])
            self.assertEqual(result['elevations'],[None,112.,121.,122.])
            self.assertEqual(result['cellSize'],30)
            with self.assertRaises(FileExistsError):prepare(src,out,'Fixture',1,1,2,2)

    def test_rejects_unbounded_crop(self):
        with self.assertRaises(ValueError):prepare('unused.tif','unused.json','Fixture',width=201)

if __name__=='__main__':unittest.main()
