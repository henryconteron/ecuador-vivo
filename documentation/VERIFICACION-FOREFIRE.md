# Verificación numérica con recursos públicos — 19 octubre 2026

Se adopta la decisión del usuario: **no enviar solicitudes ni contactar
instituciones**. Trabajar con datos y documentación públicos. El borrador
anterior queda sin enviar y no forma parte de una tarea pendiente de contacto.

## Primer benchmark ejecutado

Motor instalado ForeFire2.5.0, modelo Iso. La implementación pública
IsotropicIsospeed.cpp devuelve una velocidad normal constante, configurable
mediante Iso.speed. Referencia matemática: para un frente circular en terreno
plano que avanza normalmente a velocidad constante, R(t)=R0+v·t.

Este benchmark es una prueba analítica diseñada aquí a partir de esa ley,
**no una reproducción certificada de un experimento de campo publicado**.
Usa las interfaces del quickstart y comandos oficiales de ForeFire.

Configuración declarada antes de ejecutar: R0=100m, v=0,1m/s, círculo
discretizado con72nodos, dominio5×5km; salidas0/100/300/600s. Dos ejecuciones
en procesos Linux separados para aislar el estado global:

| Configuración | spatialIncrement | perimeterResolution | Error radial máximo en las cuatro salidas |
|---|---:|---:|---:|
| coarse | 1m | 10m | 0,443893m |
| fine | 0,5m | 5m | 0,363931m |

Ampliación ejecutada, mismo criterio previo≤2m y mismos tiempos, velocidad
constante0,3m/s: fast-coarse error máximo0,951458m; fast-fine0,748543m.
AmbasPASS; radio analítico final280m. Cuatro ejecuciones distintas en total.
Los recibos originales permanecen intactos. Sigue sin ser validación de
combustibles/Rothermel ni de un incendio real. Advertencia fuels.ff ausente
también presente en estos dos ensayos Iso, registrada aquí sin ocultarla.

## Meteorología pública histórica adquirida

Scripts prepare_guapulo_weather.py y plot_guapulo_weather.py; salida privada
_local/fire-history/guapulo-20240924/weather-era5. Se descargó ERA5 por
Open-Meteo, modelo fijado era5,23–28septiembre2024 inclusive enUTC:144horas.
Celda entregada[-78,5;-0,25], frente al contexto pedido[-78,472;-0,199].
Resolución API0,25°≈25km, selección nearest, elevation=nan para desactivar
downscaling. No se solicitan cuentas, credenciales ni procesamiento de pago.

CSV horario, JSON fuente original y recibo conSHA256, unidades, modelo y consulta.
Horas UTC y EcuadorUTC−05 explícitas: el intervalo UTC no coincide exactamente
con los días calendario locales. Vacíos se conservan, no se reemplazan por cero.
Dirección de procedencia meteorológica convertida a componentes u/v respecto
a este/norte verdaderos; todavía no rotadas a ejes UTM del motor.

Rangos en esas144horas: temperatura2m7,3–20,4°C; humedad del aire42–97%;
viento10m0,11–2,5m/s; precipitación horaria0–2,8mm. Son valores de reanálisis,
no prueba de condiciones medidas en Guápulo ni contradicción de ráfagas locales.
La humedad del aire no se utiliza como humedad del combustible, ni el viento10m
se copia al modelo como viento a media llama. No se aplicó un factor de reducción
arbitrario ni se actualizó retrospectivamente el ensayoSH1 como reconstrucción.

Reanálisis incorpora información retrospectiva: no equivale a un pronóstico
archivado emitido antes del incendio. Gráfica revisada context.png; dos pruebas
específicas de dirección/unidades temporales y valores faltantes aprobadas.
Fuente: https://open-meteo.com/en/docs/historical-weather-api .

Criterio local fijado previamente: máximo error radial≤2m en cada salida.
Ambas ejecuciones lo cumplen; no se modificó el umbral después de observarlas.
**No es un estándar regulatorio ni una precisión garantizada en otros casos.**
El círculo inicial se aproxima mediante un polígono; su error geométrico entre
vértices es hasta R0·(1−cos(pi/72))≈0,0952m. La salida textual redondea posiciones
y también contribuye al error medido. Dos resoluciones no bastan para establecer
orden formal de convergencia ni comportamiento en frentes complejos.

Cada nodo se compara con R0+v·t_nodo usando el tiempo informado en su registro,
no suponiendo que coincida con el tiempo pedido al dominio. En estos ensayos
los tiempos de nodos coinciden con las salidas solicitadas. La comprobación de
la ley de radios es más limitada que una norma de error de todo el contorno,
su topología o área; no se afirma que se hayan probado todas ellas.

Ambas ejecuciones avisan que no existe ./ForeFire/fuels.ff. Se conserva esta
advertencia: Iso no usa combustible, así que no invalida esta prueba, pero
**tampoco demuestra que Rothermel o un paisaje con combustible estén validados**.

Scripts: benchmark_forefire_iso.py y plot_forefire_benchmark.py. Recibos nativos
inmutables: _local/fire-benchmarks/iso-circle-{coarse,fine}/receipt.json, con
configuración, versiones, estados crudos, errores y alcance. El ejecutor rechaza
sobrescribir ensayos existentes. Figura revisada: iso-verification.png.
Dos pruebas focales del evaluador aprueban tiempos asíncronos y rechazo de
salidas vacías. Son pruebas de software, no evidencia empírica de incendios.

## Continuación sin solicitudes

1. Ampliar benchmarks de geometría/condiciones y leyes de propagación con
   casos abiertos y expectativas independientes. No llamar validación física
   a comparar dos implementaciones que comparten ecuaciones.
2. Incorporar meteorología pública histórica o reanálisis, distinguiéndolos
   de estaciones y viento local a media llama. Mostrar sensibilidad a insumos.
3. Conservar Guápulo como caso exploratorio satelital, sin forzar identidad
   de polígonos o tiempos que sus metadatos no proporcionan.
4. Producto actual: simulador experimental de escenarios e investigación;
   no herramienta operacional, evacuación o pronóstico acreditado.

## Escenarios ERA5 de sensibilidad (19/10/2026)

Se ejecutaron era5-f025, era5-f050 y era5-f075 con el DSM Quito original,
RothermelAndrews2018, tabla SH1 uniforme e ignición central hipotética.
Cada caso contiene 25 salidas solicitadas cada 300 s hasta 7200 s.
Finales nativos respectivos: 7201, 7202 y 7201 s; 82, 99 y 117 nodos.
La comparación alinea solicitudes y muestra el intervalo de tiempos nativos;
no presenta los contornos como simultáneos exactos ni interpola geometrías.

Entradas regionales ERA5 públicas de 24/09/2024: 18 UTC, 0,64 m/s desde309°;
19 UTC, 1,03 m/s desde321°. Las direcciones verdaderas se rotan a UTM17S
preservando la norma. Se programó el segundo viento a t=3600 s; se mantiene
constante entre registros. No se ha verificado independientemente el campo
interno de viento del motor en cada instante. Los multiplicadores 0,25/0,50/
0,75 son hipótesis arbitrarias de sensibilidad, NO conversión medida a media
llama ni distribución de probabilidad. Tampoco se deduce humedad del
combustible a partir de humedad relativa del aire: el 6% usado es hipotético.

Los planes y casos guardan hashes del insumo meteorológico y DSM; las
exportaciones incluyen hash del caso. Los frentes no alcanzan el margen
de seguridad de15 m del dominio. Ninguno de estos controles equivale a
validación física de Guápulo: faltan combustible, humedad e ignición
observados, supresión y perímetros independientes fechados.

Visor local: selector individual/comparado, reproducción, pausa y ocultación.
Naranja ×0,25; turquesa ×0,50; violeta ×0,75. Son líneas calculadas, NO área
quemada ni límites de confianza. La imagen de fondo no es el DSM del motor.
Se conserva el caso anterior de10 minutos. No se enviaron solicitudes,
no se publicaron resultados y no se cambió la decisión de NO VALIDADO.

## Fuentes técnicas públicas

- [Modelo Iso, fuente fijada](https://github.com/forefireAPI/forefire/blob/0c0fa267fa0e6c0041c5802d3a92a2c3ceaae27a/src/propagation/IsotropicIsospeed.cpp).
- [Quickstart oficial](https://forefire.readthedocs.io/en/latest/getting_started/quickstart.html).
- [Comandos de frentes y nodos](https://forefire.readthedocs.io/en/latest/reference/commands.html).
