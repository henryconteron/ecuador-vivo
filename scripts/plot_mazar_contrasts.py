"""Separate historical panels, shared elevation scale; never bridge absent months."""
import hashlib
import json
from pathlib import Path
from datetime import date,timedelta
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from analyze_mazar_series import parse_items

ROOT=Path(__file__).resolve().parents[1]
FOLDERS=['series-2024-20261020T052257Z','series-2025-20261020T052311Z','series-20261020T051243Z']

def main():
    values={}
    for name in FOLDERS:
        folder=ROOT/'_local/mazar-research'/name
        for entry in json.loads((folder/'receipt.json').read_bytes())['sources']:
            if entry['name']!='cota':continue
            raw=(folder/entry['file']).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=entry['sha256']:raise ValueError('Source changed')
            records=parse_items(json.loads(raw)['items'])
            if values.keys()&records.keys():raise ValueError('Overlap')
            values.update(records)
    periods=[('Nivel bajo · abril 2024','2024-04-01','2024-04-30'),
             ('Nivel alto · junio–julio 2024','2024-06-01','2024-07-31'),
             ('Recuperación · febrero 2025','2025-02-01','2025-02-28'),
             ('Descenso · agosto–octubre 2026','2026-08-01','2026-10-19')]
    fig,axes=plt.subplots(2,2,figsize=(13,8),sharey=True,layout='constrained');fig.patch.set_facecolor('#f7f0df')
    summary=[]
    for ax,(label,start,end) in zip(axes.flat,periods):
        dates=[];current=date.fromisoformat(start)
        while current<=date.fromisoformat(end):dates.append(current);current+=timedelta(days=1)
        data=[values.get(d.isoformat()) for d in dates]
        ax.set_facecolor('#fffaf0');ax.plot(dates,data,lw=2.5,color='#176e65',label='Nivel del agua · promedio diario reportado');ax.set_title(label,color='#193c45')
        ax.axhline(2153,color='#b87b33',ls='--',lw=1,label='2153 m · máximo nominal de operación')
        ax.set_ylim(2100,2157);ax.grid(alpha=.18);ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=3,maxticks=5));ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
        ax.set_ylabel('Cota media · m s. n. m.')
        valid=[(d.isoformat(),v) for d,v in zip(dates,data) if v is not None]
        summary.append(dict(period=label,days=len(valid),minimum=min(valid,key=lambda p:p[1]),maximum=max(valid,key=lambda p:p[1])))
    fig.suptitle('MAZAR · un embalse, situaciones distintas',fontsize=22,color='#193c45',fontweight='bold')
    for ax in axes.flat:ax.legend(fontsize=8,loc='lower left',framealpha=.95)
    fig.supxlabel('Escala vertical idéntica · fechas distintas por panel · no son extremos anuales',fontsize=11)
    fig.text(.5,-.065,'Cota = altura de la superficie del agua sobre el nivel del mar; NO profundidad ni porcentaje de llenado.\nLínea discontinua = referencia nominal, NO umbral automático de apagones o emergencia. Fechas: día/mes.\nEcuador Vivo / Andes Pulso · Henry P. Conteron Moreta · Fuente: CELEC SUR\nPromedios reportados, no lecturas instantáneas. Nivel alto ≠ desbordamiento demostrado.',ha='center',fontsize=10,color='#193c45')
    out=ROOT/'_local/mazar-research/contrasts';out.mkdir(exist_ok=True)
    fig.savefig(out/'contrastes.png',dpi=150,bbox_inches='tight');plt.close(fig)
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__':main()
