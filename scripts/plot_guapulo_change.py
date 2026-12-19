"""Read-only analysis review plot; changes only the generated comparison image."""
from pathlib import Path
import numpy as np
import rasterio
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.ticker import MaxNLocator

CASE=Path(__file__).resolve().parents[1]/'_local/fire-history/guapulo-20240924/spectral-change'

def main():
    with rasterio.open(CASE/'nbr-pre-post-difference.tif') as src:
        difference=src.read(3,masked=True);bounds=src.bounds
    fig,axes=plt.subplots(1,3,figsize=(16,6),layout='constrained')
    extent=[bounds.left,bounds.right,bounds.bottom,bounds.top]
    for axis,identifier,title in zip(axes[:2],['S2A_17MQV_20240917_0_L2A','S2A_17MQV_20241007_0_L2A'],
                                      ['17 sep 2024 · antes','7 oct 2024 · después']):
        with rasterio.open(CASE/(identifier+'-visual.tif')) as src:visual=np.moveaxis(src.read(),0,-1)
        axis.imshow(visual,extent=extent,interpolation='nearest')
        axis.set_title(title+'\nRGB del proveedor · sin máscara visual')
    cmap=plt.get_cmap('RdBu_r').copy();cmap.set_bad('#bcbcbc')
    im=axes[2].imshow(difference,extent=extent,cmap=cmap,norm=TwoSlopeNorm(vmin=-1,vcenter=0,vmax=1),interpolation='nearest')
    axes[2].set_title('Cambio espectral dNBR · 20 m\nGris: excluido por QA/NoData')
    for axis in axes:
        axis.set_xlabel('Este UTM17S (m)');axis.xaxis.set_major_locator(MaxNLocator(3))
        axis.yaxis.set_major_locator(MaxNLocator(4));axis.ticklabel_format(style='plain',useOffset=False)
    axes[0].set_ylabel('Norte UTM17S (m)')
    fig.colorbar(im,ax=axes[2],shrink=.65,label='NBR antes − NBR después; escala visual ±1')
    fig.suptitle('Guápulo · Sentinel-2 / Copernicus · Earth Search\nCambio espectral: NO reconstrucción, área quemada ni severidad validada',fontsize=15)
    coverage=100*difference.count()/difference.size
    fig.supxlabel(f'Cobertura conjunta QA: {coverage:.2f} % del recorte. Bruma/humo residual no descartados; no se rellenan huecos.',fontsize=11)
    fig.savefig(CASE/'comparison.png',dpi=150);plt.close(fig)

if __name__=='__main__':main()
