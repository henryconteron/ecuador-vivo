"""Bounded north-up metric DEM crop for the local fire workspace; no resampling."""
import argparse
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window

def prepare(source, output, label, col=0, row=0, width=150, height=150):
    if not label.strip() or len(label)>500:
        raise ValueError('Provide a source/vertical datum statement up to 500 characters')
    if any(not isinstance(v,int) for v in (col,row,width,height)) or col<0 or row<0 or not 2<=width<=200 or not 2<=height<=200:
        raise ValueError('Bounded integer crop required: 2..200 cells')
    with rasterio.open(source) as src:
        t=src.transform
        if src.crs is None or src.crs.to_epsg()!=32717 or t.b!=0 or t.d!=0 or t.a<=0 or t.e!=-t.a or not 1<=t.a<=1000:
            raise ValueError('Requires north-up square metric grid EPSG:32717; reproject separately with verified settings')
        if src.count!=1 or col+width>src.width or row+height>src.height:
            raise ValueError('Requires one-band DEM and crop entirely within its extent')
        if src.scales[0]!=1 or src.offsets[0]!=0:
            raise ValueError('Apply documented height calibration before conversion')
        window=Window(col,row,width,height); data=src.read(1,window=window,masked=True).astype('float64')
        mask=np.ma.getmaskarray(data)|~np.isfinite(data.data)
        if not (~mask).any() or np.any((~mask)&((data.data < -500)|(data.data>9000))):
            raise ValueError('No valid elevations or heights outside supported range')
        origin=src.window_transform(window)
        values=[None if bad else float(value) for value,bad in zip(data.data.ravel(),mask.ravel())]
        result={'version':1,'crs':'EPSG:32717','units':'m','width':width,'height':height,
            'cellSize':t.a,'origin':[origin.c,origin.f],'elevations':values,'source':label}
    with Path(output).open('x',encoding='utf-8',newline='\n') as stream:
        json.dump(result,stream,ensure_ascii=False,allow_nan=False)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('source'); p.add_argument('output')
    p.add_argument('--provenance',required=True,help='Source, license, height units and vertical datum, verified by operator')
    for name,default in [('col',0),('row',0),('width',150),('height',150)]:p.add_argument('--'+name,type=int,default=default)
    args=p.parse_args(); prepare(args.source,args.output,args.provenance,args.col,args.row,args.width,args.height)
    print('Bounded DEM prepared without resampling; not a fire simulation.')
