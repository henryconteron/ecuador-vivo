# Ecuador Vivo · incendios, uso local

Esta herramienta permanece en tu computadora. No se subió a GitHub ni se
publicó en la web. Es experimental y no debe usarse para emergencias.

## Abrir

En la carpeta del proyecto, haz doble clic en **INICIAR-INCENDIOS.cmd**.
El lanzador comprueba los entornos instalados y deja el servidor en esa ventana.
No requiere instalar paquetes ni abrir una terminal Linux manualmente.

Cuando aparezca la dirección, abre en Edge:

**http://127.0.0.1:8543/incendios.html**

Mantén abierta la ventana del lanzador mientras uses el laboratorio. Si ya
estaba funcionando, el lanzador lo detectará sin iniciar otra copia.

Alternativa desde PowerShell:

```powershell
Set-Location -LiteralPath 'C:\Users\JHONY CONTERON\OneDrive\Documentos\GitHub\fallas-ecuador'
& '.\tools\fire\start-lab.ps1'
```

Para comprobar requisitos sin iniciar el servidor:

```powershell
& '.\tools\fire\start-lab.ps1' -CheckOnly
```

## Hacer una prueba

1. Pulsa **Abrir exploración geográfica**.
2. En **Escenario → Simular otra zona de Quito**, elige un lado de zona.
3. Pulsa **Elegir zona en el mapa** y haz clic para centrar el cuadrado.
4. Pulsa **Colocar ignición en el mapa** y marca un punto interior.
5. Ajusta duración y viento y pulsa **Calcular con ForeFire**.
6. Espera a que termine; luego reproduce los estados o usa el deslizador.
7. Pulsa **Exportar resultado y parámetros** antes de recargar/cerrar la página.

También puedes escribir las coordenadas: longitud primero, latitud después,
separadas por coma. Ejemplo probado: **−78.43, −0.26** cerca del Ilaló. Al escribir
usa el signo menos normal del teclado: `-78.43, -0.26`, tanto para centro como
para ignición, y pulsa **Ver límites** antes de calcular.

Para comenzar: lado **2,4 km**, duración **10 o 30 min**, viento supuesto **1 m/s**,
procedencia **270°** (desde el oeste). Son parámetros de prueba, NO condiciones
meteorológicas actuales ni una recomendación para un incendio real.

## Alcance actual

- Área piloto de Quito centro/sur y valles, no todo el DMQ. Coordenadas admitidas:
  longitud −78,65…−78,30; latitud −0,45…−0,03.
- Zonas cuadradas de 1,8, 2,4 o 3,6 km; duración 5–60 minutos; un cálculo a la vez.
- Relieve Copernicus real de 30 m. Combustible SH1 uniforme, humedad6%, viento
  constante e ignición son supuestos. No representa correctamente todos los
  edificios, carreteras, combustibles o labores de extinción del lugar.
- Ignición a más de150m del borde. Si el frente alcanza el margen de seguridad,
  se rechaza la simulación: ampliar la zona o reducir duración/viento.
- Necesita Internet para nuevas imágenes y recortes de relieve. El procesamiento
  se hace en el equipo con WSL/ForeFire; local no significa totalmente sin conexión.

## Guardado y cierre

Los cálculos completos quedan en `_local/fire-jobs/<identificador>/`: parámetros,
relieve, estados crudos, resultado y registros. No se sobrescriben los anteriores.
La página conserva el resultado visible durante la sesión; no tiene todavía una
biblioteca para reabrir todos los cálculos guardados. Exporta el JSON antes de
recargar. Los originales en disco permanecen aunque cierres el navegador.

Para detener: espera a que no haya cálculo en curso y pulsa **Ctrl+C** en la
ventana que ejecuta el servidor. Cerrar solo la pestaña no apaga el servidor.
No hace falta apagar toda la distribución WSL ni reiniciar Windows.

## Si algo falla

- **Conexión rechazada:** ejecuta el lanzador y mantén su ventana abierta. La URL
  no funciona por sí sola después de reiniciar; no abras incendios.html como file://.
- **Puerto ocupado:** el lanzador no mata procesos. Si identifica nuestro visor,
  usa la dirección indicada. Si es otro programa, revisa qué ocupa8543; no cierres
  procesos desconocidos ni cambies puertos sin adaptar la configuración.
- **Falta un entorno:** conserva el mensaje y pide revisar la instalación existente.
  No es necesario reinstalar Studio, WSL o Python automáticamente.
- **Fuera del piloto/inicio inválido:** cambia coordenadas o coloca el inicio más
  adentro; al cambiar tamaño vuelve a pulsar Ver límites y coloca la ignición.
- **Descarga o motor fallidos:** comprueba conexión/WSL y reduce duración o viento.
  Los registros de esa ejecución están en su carpeta `_local/fire-jobs/`.
- **Se perdió la consulta:** usa **Consultar cálculo pendiente**, sin lanzar otro.

La guía técnica completa está en
[SIMULAR-ZONA-QUITO.md](documentation/SIMULAR-ZONA-QUITO.md).
