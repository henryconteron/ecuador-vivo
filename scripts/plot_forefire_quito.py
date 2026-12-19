"""Diagnostic overview and zoom of the computed front; no fire-effect artwork."""
import hashlib
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Rectangle
import pyforefire.helpers as helpers

ROOT=Path(__file__).resolve().parents[1]


def main():
    folder=ROOT/'_local/fire-landscapes/quito-forefire-sh1'
    report=json.loads((folder/'case.json').read_text(encoding='utf-8'))
    source=ROOT/'data/fire/quito-terrain.json'
    if hashlib.sha256(source.read_bytes()).hexdigest()!=report['source_sha256']:
        raise ValueError('The DSM changed; refuse to associate it with older results')
    terrain=json.loads(source.read_text(encoding='utf-8'))
    z=np.flipud(np.asarray(terrain['elevations']).reshape(terrain['height'],terrain['width']))
    width=terrain['width']*terrain['cellSize'];height=terrain['height']*terrain['cellSize']
    frames=report['frames'];last=frames[-1]['elapsed_seconds']
    figure,axes=plt.subplots(1,2,figsize=(13,6),layout='constrained')
    paths=[(frame,helpers.printToPathe(frame['raw_state'])) for frame in frames]
    bounds=[path.get_extents() for _,items in paths for path in items]
    west=min(b.xmin for b in bounds)-80;east=max(b.xmax for b in bounds)+80
    south=min(b.ymin for b in bounds)-80;north=max(b.ymax for b in bounds)+80
    for axis in axes:
        axis.imshow(z,origin='lower',extent=[0,width,0,height],cmap='terrain',interpolation='nearest')
        for frame,items in paths:
            for path in items:
                axis.add_patch(PathPatch(path,fill=False,color=plt.cm.plasma(frame['elapsed_seconds']/last),lw=1.6))
        axis.set(xlabel='Este desde origen local (m)',ylabel='Norte desde origen local (m)',aspect='equal')
    axes[0].add_patch(Rectangle((west,south),east-west,north-south,fill=False,edgecolor='black',lw=1))
    axes[0].set_title('Contexto: DSM real de Quito · 30 m')
    axes[1].set(xlim=(west,east),ylim=(south,north),title='Detalle del frente calculado · no observado')
    figure.suptitle('Ecuador Vivo · primera integración espacial ForeFire\nSH1 y viento supuestos; NO es un pronóstico ni una reconstrucción',fontsize=14)
    color=plt.cm.ScalarMappable(norm=plt.Normalize(0,last/60),cmap='plasma')
    figure.colorbar(color,ax=axes[1],label='Tiempo informado por el motor (min)',shrink=.65)
    figure.savefig(folder/'preview.png',dpi=150)
    plt.close(figure)
    print(folder/'preview.png')


if __name__=='__main__':main()
