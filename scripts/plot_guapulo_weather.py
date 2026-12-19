"""Regional reanalysis context, no station or midflame interpretation."""
import csv
from datetime import datetime
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

OUT=Path(__file__).resolve().parents[1]/'_local/fire-history/guapulo-20240924/weather-era5'

def main():
    receipt=json.loads((OUT/'receipt.json').read_text(encoding='utf-8'))
    with (OUT/'hourly.csv').open(encoding='utf-8') as stream:rows=list(csv.DictReader(stream))
    times=[datetime.fromisoformat(row['time_ecuador']) for row in rows]
    def values(key):return [float(row[key]) if row[key] else np.nan for row in rows]
    fig,axes=plt.subplots(4,1,figsize=(12,9),sharex=True,layout='constrained')
    axes[0].plot(times,values('temperature_2m'),color='#cb653e');axes[0].set_ylabel('Temperatura2m\n°C')
    axes[1].plot(times,values('relative_humidity_2m'),color='#157e82');axes[1].set_ylabel('Humedad del aire\n% (no combustible)')
    axes[2].plot(times,values('wind_speed_10m'),color='#3d5e9a');axes[2].set_ylabel('Viento10m\nm/s (no media llama)')
    axes[3].bar(times,values('precipitation'),width=1/24,color='#4191ad');axes[3].set_ylabel('Precipitación\nmm por hora')
    for axis in axes:axis.grid(alpha=.2)
    axes[-1].xaxis.set_major_locator(mdates.DayLocator(tz=times[0].tzinfo))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter('%d sep\n%H:%M',tz=times[0].tzinfo))
    axes[-1].set_xlabel('Hora Ecuador continental (UTC−05:00); sin interpolar huecos')
    fig.suptitle('Guápulo · contexto regional ERA5 / Copernicus vía Open-Meteo\nReanálisis ≈25km; NO estación, viento de ladera ni validación de incendio',fontsize=14)
    fig.supxlabel(f"Celda entregada: lon{receipt['returned_grid_center'][0]}, lat{receipt['returned_grid_center'][1]} · downscaling desactivado",fontsize=10)
    fig.savefig(OUT/'context.png',dpi=140);plt.close(fig)

if __name__=='__main__':main()
