"""Descriptive audit only: CELEC daily source labels, no blackout causality."""
import hashlib
import json
import math
from datetime import datetime,timedelta,timezone
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'_local/mazar-research/series-20261020T051243Z'
LOCAL=timezone(timedelta(hours=-5))

def parse_items(items):
    result={}
    for item in items:
        stamp=datetime.fromisoformat(item['loctimestamp'].replace('Z','+00:00'))
        if stamp.utcoffset() is None:raise ValueError('Timezone required')
        date=stamp.astimezone(LOCAL).date().isoformat()
        if date in result:raise ValueError('Duplicate local source day')
        value=item['valueedit']
        if value is not None and (type(value) not in (int,float) or not math.isfinite(value)):
            raise ValueError('Nonfinite/non-numeric measurement')
        result[date]=value
    return result

def main():
    receipt=json.loads((SOURCE/'receipt.json').read_bytes());series={name:{} for name in ('cota','caudal','energia')}
    for source in receipt['sources']:
        raw=(SOURCE/source['file']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=source['sha256']:raise ValueError('Source hash mismatch')
        data=json.loads(raw)
        if data['hasMore']:raise ValueError('Incomplete pagination')
        parsed=parse_items(data['items']);target=series[source['name']]
        if target.keys()&parsed.keys():raise ValueError('Overlapping source months')
        target.update(parsed)
    days=sorted(set.union(*(set(values) for values in series.values())))
    common=[day for day in days if day<='2026-10-19' and all(series[name].get(day) is not None for name in series)]
    if len(common)!=80:raise ValueError('Unexpected common support; review source')
    out=SOURCE/'analysis';out.mkdir(exist_ok=True)
    rows=[dict(source_day_ec=day,**{name:series[name][day] for name in series}) for day in common]
    start=next(r for r in rows if r['source_day_ec']=='2026-09-07');last=rows[-1]
    stats=dict(status='descriptive_only_not_blackout_correlation',common_days=len(common),
      first=rows[0],last=last,comparison_start=start,
      level_change_m=last['cota']-start['cota'],
      zero_energy_days=[r['source_day_ec'] for r in rows if r['energia']==0],
      limits=['Date is UTC timestamp converted to Ecuador; operational interval closure not independently verified',
              'Cota/caudal endpoint daily averages, not instantaneous press readings',
              'Energy is MWh, not MW; caudal is provider variable, not assumed turbine discharge',
              'No daily completeness sample counts available; reported averages not independently quality validated',
              'No blackout series acquired; no causal or correlation claim'])
    (out/'aligned.json').write_text(json.dumps(dict(rows=rows,statistics=stats),ensure_ascii=False,indent=2),encoding='utf-8')
    fig,axes=plt.subplots(3,1,figsize=(12,9),sharex=True,layout='constrained')
    fig.patch.set_facecolor('#f7f0df')
    dates=[datetime.fromisoformat(r['source_day_ec']) for r in rows]
    for ax,key,label,color in zip(axes,series,['Cota media reportada · m s. n. m.','Caudal medio reportado · m³/s','Generación diaria reportada · MWh'],['#176e65','#277fa3','#bd7434']):
        meaning={'cota':'Altura de la superficie del agua, no profundidad',
                 'caudal':'Caudal reportado por CELEC, no asumido como flujo por turbinas',
                 'energia':'Energía producida durante el día; MWh no equivale a MW'}
        ax.set_facecolor('#fffaf0');ax.plot(dates,[r[key] for r in rows],color=color,lw=2,label=meaning[key])
        ax.legend(loc='upper right',fontsize=8,framealpha=.95)
        ax.set_ylabel(label,color='#193c45');ax.grid(alpha=.18);ax.spines[['top','right']].set_visible(False)
        if key!='cota':ax.set_ylim(bottom=0)
    axes[-1].xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
    fig.suptitle('MAZAR · agua y generación\n1 agosto–19 octubre 2026 | 80 días comunes',fontsize=19,color='#193c45',fontweight='bold')
    fig.supxlabel('Fecha de etiqueta fuente convertida a Ecuador (UTC−05) · Sin interpolación de días ausentes',fontsize=10)
    fig.text(.5,-.035,'Ecuador Vivo / Andes Pulso · Henry P. Conteron Moreta\nFuente: CELEC SUR · Descriptivo; no demuestra causas ni correlación con apagones.',ha='center',color='#193c45',fontsize=10)
    fig.savefig(out/'mazar-series.png',dpi=160,bbox_inches='tight');plt.close(fig)
    print(json.dumps(stats,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
