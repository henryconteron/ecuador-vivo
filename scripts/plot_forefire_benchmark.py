"""Plot immutable native benchmark receipts against analytical circular reference."""
import json
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from benchmark_forefire_iso import native_nodes

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'_local/fire-benchmarks'

def main():
    fig,axes=plt.subplots(1,2,figsize=(12,6),layout='constrained')
    theta=np.linspace(0,2*math.pi,600)
    for name,color in [('coarse','#d76535'),('fine','#168577')]:
        receipt=json.loads((OUT/('iso-circle-'+name)/'receipt.json').read_text(encoding='utf-8'))
        center=receipt['center_m'];last=receipt['frames'][-1]
        nodes=native_nodes(last['raw_state'])
        # This plotted frame is synchronous; fail instead of drawing an incorrect
        # analytical circle at an assumed common timestamp.
        if any(t!=600 for _,t in nodes):raise ValueError('Plot requires synchronous600s frame')
        xy=np.asarray([p[:2] for p,_ in nodes]);xy=np.vstack([xy,xy[0]])-center
        axes[0].plot(xy[:,0],xy[:,1],color=color,label=name,linewidth=1.5)
        axes[1].plot([f['requested_seconds'] for f in receipt['frames']],
                     [f['max_abs_radial_error_m'] for f in receipt['frames']],
                     marker='o',color=color,label=name)
    radius=100+.1*600
    axes[0].plot(radius*np.cos(theta),radius*np.sin(theta),'k--',label='Referencia analítica · R=160 m',linewidth=1)
    axes[0].set(aspect='equal',xlabel='Este desde centro (m)',ylabel='Norte desde centro (m)',title='Contorno calculado a600s')
    axes[1].axhline(2,color='#665b55',linestyle='--',label='Criterio local previo:2m')
    axes[1].set(xlabel='Tiempo solicitado (s)',ylabel='Error radial máximo por nodo (m)',
                title='Error frente a R(t)=100+0,1t',ylim=(0,2.2))
    for axis in axes:axis.legend(fontsize=9);axis.grid(alpha=.2)
    fig.suptitle('Ecuador Vivo · verificación numérica de ForeFire Iso\nCaso sintético; NO validación de Rothermel ni pronóstico de Ecuador',fontsize=14)
    fig.savefig(OUT/'iso-verification.png',dpi=150);plt.close(fig)

if __name__=='__main__':main()
