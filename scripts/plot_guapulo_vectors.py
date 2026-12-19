"""Compare official-source candidates with satellite evidence, never score accuracy."""
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from pyproj import Transformer
from shapely.geometry import shape,box,mapping
from shapely.ops import transform,unary_union
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

CASE=Path(__file__).resolve().parents[1]/'_local/fire-history/guapulo-20240924'

def outlines(axis,geometry,**style):
    parts=list(geometry.geoms) if geometry.geom_type=='MultiPolygon' else [geometry]
    for polygon in parts:
        x,y=polygon.exterior.xy;axis.plot(x,y,**style)
        for hole in polygon.interiors:
            x,y=hole.xy;axis.plot(x,y,**style)

def main():
    folder=CASE/'municipal-vectors'
    candidates=json.loads((folder/'analysis-candidates.geojson').read_text(encoding='utf-8'))
    quadrants=json.loads((folder/'intervention-quadrants.geojson').read_text(encoding='utf-8'))
    project=Transformer.from_crs(4326,32717,always_xy=True).transform
    geometries=[transform(project,shape(f['geometry'])) for f in candidates['features']]
    union=unary_union(geometries)
    with rasterio.open(CASE/'spectral-change/nbr-pre-post-difference.tif') as src:
        difference=src.read(3,masked=True);bounds=src.bounds;affine=src.transform
    with rasterio.open(CASE/'spectral-change/S2A_17MQV_20241007_0_L2A-visual.tif') as src:
        visual=np.moveaxis(src.read(),0,-1)
    inside=geometry_mask([mapping(union)],out_shape=difference.shape,transform=affine,invert=True,all_touched=False)
    support=inside&~np.ma.getmaskarray(difference)
    receipt={'role':'coverage_diagnostic_NOT_accuracy_or_burned_area','case_identity_verified':False,
             'pixel_membership':'pixel center; union of municipal spatial candidates',
             'candidate_cells_inside_crop':int(inside.sum()),'candidate_cells_with_joint_spectral_support':int(support.sum()),
             'joint_support_fraction_in_candidate_cells':float(support.sum()/inside.sum()),
             'inference':'No event attribution, severity, perimeter agreement score or threshold classification'}
    (folder/'spectral-support.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    fig,axes=plt.subplots(1,2,figsize=(14,7),layout='constrained')
    extent=[bounds.left,bounds.right,bounds.bottom,bounds.top]
    axes[0].imshow(visual,extent=extent,interpolation='nearest')
    cmap=plt.get_cmap('RdBu_r').copy();cmap.set_bad('#bcbcbc')
    im=axes[1].imshow(difference,extent=extent,cmap=cmap,norm=TwoSlopeNorm(vmin=-1,vcenter=0,vmax=1),interpolation='nearest')
    for axis in axes:
        for polygon in geometries:outlines(axis,polygon,color='#ffca28',linewidth=1.3)
        axis.set_xlim(bounds.left,bounds.right);axis.set_ylim(bounds.bottom,bounds.top)
        axis.xaxis.set_major_locator(MaxNLocator(3));axis.yaxis.set_major_locator(MaxNLocator(4))
        axis.ticklabel_format(style='plain',useOffset=False);axis.set_xlabel('Este UTM17S (m)')
    # Operational quadrants only on the reference panel, visibly distinguished.
    for feature in quadrants['features']:
        polygon=transform(project,shape(feature['geometry']))
        if polygon.intersects(box(*bounds)):outlines(axes[0],polygon,color='#00e5e5',linewidth=1.1,linestyle='--')
    axes[0].set_title('7 oct 2024 · RGB de contexto\nCuadrantes de intervención ≠ área quemada')
    axes[1].set_title('dNBR 17 sep → 7 oct · soporte20m\nGris: excluido; no es acuerdo/precisión')
    axes[0].set_ylabel('Norte UTM17S (m)')
    fig.colorbar(im,ax=axes[1],shrink=.6,label='NBR antes − después; escala visual ±1')
    fig.legend(handles=[Line2D([0],[0],color='#ffca28',lw=2,label='Afectación municipal: candidatos sin fecha/evento verificados'),
                        Line2D([0],[0],color='#00aaaa',lw=2,ls='--',label='Cuadrantes de intervención (no perímetro)')],
               loc='outside lower center',ncol=1)
    fig.suptitle('Guápulo · contraste exploratorio con GeoQuito\nNO valida ForeFire ni identifica por sí solo la huella del incendio',fontsize=15)
    fig.savefig(folder/'comparison.png',dpi=150);plt.close(fig)
    print(json.dumps(receipt))

if __name__=='__main__':main()
