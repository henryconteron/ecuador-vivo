# Mazar: agua, generación y cortes — investigación en curso

## Continuación vigente: mapas derivados y dirección del video (20/10/2026)

Guion/dirección: `documentation/MAZAR-GUION-Y-DIRECCION.md`. Resultado→pregunta sobre apagones→método→sensores→hidroelectricidad→límites. Estilo de videos existente, no el estilo crema del visor. HyperFrames leído y actualizado; uso consultado. NO se ha creado composición nueva ni render final. Figma encontrado en catálogo, no conectado; se propuso el complemento.

`scripts/derive_mazar_water.py` descarga ventanas B03/B08/SCL de Collection 1 para las cuatro fechas ópticas/dos tramos, calibra y genera NDWI/GeoTIFF/GeoJSON experimentales. Se detectó una probable inconsistencia de calibración legacy; NO USAR los primeros productos `ndwi/` o `ndwi-receipt.json`. Reemplazos en `ndwi-c1/`, metadatos `ndwi-c1-receipt.json`, originales `spectral-c1-crops/`. Incluso C1 conserva reflectancias negativas en parte del agua: NDWI queda incompleto y no permite área total defendible. Puerta de calidad detallada en `_local/mazar-research/NDWI-QUALITY-GATE.md`.

Visor ofrece además mapa SCL orientativo azul/rayado, explícitamente distinto del NDWI. No se sustituyen sectores inciertos por agua ni por suelo seco. Falta resolver calibración/soporte o cambiar la estrategia antes de afirmar extensión y correlación con cortes. Pruebas: cinco unitarias Mazar pasan; `node scripts/check_mazar_review.cjs` pasa. Correlación eléctrica y causalidad siguen NO demostradas. No publicar cifras derivadas del área.

Estado: 20/10/2026, no video final ni correlación validada.

### Avance vigente: ensayo AWEI y escena de sensores

`scripts/compare_mazar_water_indices.py` adquirió recortes adicionales B02/B11/B12 y calculó AWEIsh con reflectancia firmada sin truncar. Bandas10m promediadas a grilla SWIR20m, QA vecino próximo SCL4/5/6. Salidas separadas `awei-experimental/` y `awei-experimental-receipt.json`; no sustituyen máscaras NDWI/SCL. Sensibilidad umbral −0.02/0/+0.02 registrada como diagnóstico, NO exactitud. Agosto2026 detecta solo3/0 píxeles a umbral0 en presa/aguasarriba: método no aprobado como delimitación temporal. No inferir ausencia de agua. Siete pruebas unitarias pasan.

Proyecto HyperFrames creado: `_local/science-videos/mazar-agua-electricidad/hyperframes/`. BRIEF, frame y STORYBOARD persistidos. `index.html` es SOLO la escena animada de comparación sensores de22s, sin narración ni resto del montaje. Primera comprobación real0 errores,52/52 contrastes,300 muestras de movimiento; captura inspeccionada. Advertencia estructural: escena monolítica, convertir en subcomposición al ensamblar. Preview persistente puerto3041 responde HTTP200, no publicación web.

La selección de métodos sigue en curso; conservar gate científico. No existe video final de Mazar ni causalidad con apagones demostrada.

### Bloque radar2026 disponible, separado del histórico

preview_mazar_radar.py --block2026 adquiere4 ventanas VV de Sentinel1C,
órbita18ascendente:5agosto,29agosto,4octubre,16octubre2026. Son fechas reales
más próximas a anclas solicitadas, NO1agosto/1septiembre/1octubre/19octubre.
Originales/recibo/hashes en radar-20261020T053524Z/pixels-2026-s1c/.
frame_mazar_radar_sequences.py --block2026 genera8 imágenes y2manifiestos,
en detail-frame y upstream-frame /radar-sequence-2026, además de revisión
dos-tramos-radar-2026.png. Misma grilla por encuadre, escala−30…5dB.
Solo comparación visual dentro de este bloque; NO calibración cruzada conS1A
2024–2025. Persisten sombras/layover sin máscara y falta validación de orilla;
ningún valor oscuro se etiquetó como agua confirmada. Datos2026 ya no están
ausentes, pero sigue pendiente la composición/timelapse y revisión geométrica.

### Dos secuencias de encuadre fijadas por usuario

Orden aprobado:1presa/infraestructura,2tramo aguas arriba. Radar complementa
fechas ópticas nubladas, con sensor/fecha/leyenda propios, NO eliminación óptica
de nubes ni cambio silencioso de modalidad. frame_mazar_radar_sequences.py
prepara ambas grillas idénticas a frame.json de cada encuadre con3 observaciones
Sentinel1A VV órbita18:16abril2024,15junio2024,10febrero2025; sin interpolación.
ArchivosPNG y sequence.json en detail-frame/radar-sequence y
upstream-frame/radar-sequence. Fuente/hash/fechas/grilla y límites preservados;
revisión conjunta dos-tramos-radar.png. No son dos timelapses finales: faltan
más fechas y2026 comparable; no existe máscara geométrica shadow/layover ni
orilla validada. La secuencia debe mostrar saltos de fecha/año explícitamente.

### Segundo detalle candidato aguas arriba

Usuario solicita otro tramo donde se aprecie el cambio. frame_mazar_detail.py
--reach upstream genera upstream-frame/detalle-optico.png y frame.json,
centro−78.623/−2.622,1800×2600m,mismo CRS/resolución/fechas/orientación que
el detalle de presa, sin sobrescribirlo. Inspección visual: recodo y margen
occidental visibles en2025/2026; candidato secundario útil para orientar
el relato, NO prueba cuantitativa aún. Abril2024 sigue cubierto y junio tiene
nube en una parte de la orilla. No afirmar cambio de superficie a partir de
estos paneles sin soporte común; falta seleccionar ópticas mejores/radar.
Mantener dos funciones: presa=infraestructura/referencia,recodo=orillas.

### Encuadre de detalle aprobado en torno a infraestructura

Usuario prefiere una zona clara próxima a presa/infraestructura, no todo el
embalse. frame_mazar_detail.py reutiliza los4 RGB originales y los lleva a
grilla fijaUTM17S/10m,180×260pixeles,1800×2600m,centro−78.623/−2.606,
norte arriba. Remuestreo nearest solo de visualizaciónRGB; no altera datos
hidrológicos ni crea mediciones de orilla. Salida detail-frame/detalle-optico.png
y frame.json con transform/extensión/hashes. Revisión visual: presa arriba,
tramo de agua centrado; abril aún tiene nube intensa y no es usable completo.
Referencia2026 es13agosto, NO octubre ni el mínimo. No inferir evolución2026
de ese panel único. Etiquetas fecha dd/mm/aaaa, norte,500m y fuente.
No se añadieron rótulos de toma/turbinas sin verificación. Falta aplicar el
mismo encuadre al radar y seleccionar ópticas con orillas más despejadas.

### Recortes radar reales adquiridos

preview_mazar_radar.py descargó ventanas VV RTC gamma0 Sentinel1A órbita18
ascendente:16abril2024,15junio2024,10febrero2025. Solo ventanas, no escenas
de1–2GB completas. Acceso SAS público efímero no guardado ni impreso; recibos
con URL original sin token, hashes locales, polarización, fecha y percentiles.
Salida radar-20261020T053524Z/pixels/radar-review.png, escala común−30…5dB.
Conversión10log10 solo para potencias positivas finitas; no relleno NoData.
Soporte positivo100% no equivale a ausencia de sombra geométrica ni precisión.
No máscara shadow/layover ni clasificación de agua: esto es inspección visual.

2026: el catálogo devuelve plataformas sentinel-1c/1d en órbitas18/142; no
hay Sentinel1A entre esas27 escenas consultadas. El ejecutor deja panel2026
pendiente y NO sustituye silenciosamente por otra plataforma. Comprobar
homogeneidad/calibración cruzada o usar esos productos en panel separado.
No inferir que Sentinel1A no exista en otros catálogos o fechas.

### Radar autorizado y catálogo RTC adquirido

Usuario autoriza usar radar donde hay mucha nube. Se consultó Sentinel1RTC
PlanetaryComputer:5 escenas abril2024,9 junio–julio2024,4 febrero2025 y27
agosto–19octubre2026. Metadatos originales/hashes/órbitas/activos en
_local/mazar-research/radar-20261020T053524Z/. Script catalog_mazar_radar.py.
Hay órbitas18ascendente y142descendente; NO mezclarlas para medir evolución.
Activo VV descrito por proveedor como gamma0 con corrección radiométrica de
terreno, grilla10m, resolución radar20×22m. No confundir espaciado con resolución.
Activos disponibles VV/VH; no se encontró máscara shadow/layover entre ellos.
Píxeles radar todavía NO adquiridos, no hay máscara de agua validada. Alternativa
CDSE Process documenta gamma0-terrain y shadowMask, pero requiere comprobar
credencial/cuota antes de ejecutar. No se usaron secretos ni servicios pagos.
EarthSearchGRD alternativo es requester-pays y crudo: NO usarlo automáticamente.
https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/S1GRD.html

En paralelo preview_mazar_rgb.py prepara cuatro recortes visuales ópticos del
proveedor, mismos límites, fechas reales. No son reflectancia cuantitativa ni
un timelapse final. Originales/hashes en satellite-screen/rgb/.

### Primeras ventanas satelitales adquiridas (QA, no clasificación final)

scripts/screen_mazar_satellite.py descargó16 recortes SCL nativos20m,4 candidatos
por periodo previamente ordenados por nubosidad global. Ventana cerca de presa
[-78.66,-2.635,-78.615,-2.59], NO extensión completa ni polígono del embalse.
Hashes, clases y soporte local en _local/mazar-research/satellite-screen/receipt.json;
qa-review.png muestra leyenda de agua candidataSCL6,vegetación/sueloSCL4/5,
otras clases/sin soporte. No convertir esos porcentajes en porcentaje de llenado.

El mejor soporte4/5/6 entre candidatos de abril2024 es31,6%; junio–julio65,0%;
febrero2025 79,8%; agosto–octubre2026 86,2%. No garantizan que la orilla esté
despejada: faltan RGB, revisión de sombras y límite del agua. Abril requiere
otras fechas/candidatos o radar; no completar nubes con agua/tierra inventada.
La fecha19febrero2025, con cota muy alta reportada, tiene0% de soporte en esta
ventana: no usarla como prueba óptica del agua. No hay timelapse final todavía.

### Leyendas y catálogo completo de la búsqueda

Gráficos regenerados con leyenda de nivel medio reportado, referencia nominal
2153m, fechas día/mes y explicación de cota (no profundidad/volumen/porcentaje).
Gráfico2026 distingue caudal reportado de caudal turbinado y energía MWh de
potencia MW. Referencia nominal NO umbral automático de apagones/emergencia.

Catálogo actualizado satellite-catalog-20261020T053016Z: paginación completada
en las cuatro consultas; las páginas siguientes resultaron vacías y confirmaron
los conteos12/24/10/50. Sin IDs repetidos. Alcance: esa colección, ventana y
periodos; NO todas las misiones ni garantía de píxeles válidos. Aún pendiente
descarga y evaluación RGB/SCL sobre el embalse.

Contrato de leyendas para mapas futuros: imagen natural=referencia observada;
agua clasificada=estimación con método/QA; tierra válida≠nube/sombra/NoData;
estas últimas deben tener patrón/color independiente. Fecha de adquisición real,
fuente y escala siempre visibles. No presentar la caja de búsqueda como límite
del embalse ni ilustraciones generadas como imágenes satelitales.

## Contrastes gráficos y descubrimiento satelital

scripts/plot_mazar_contrasts.py genera cuatro paneles separados con idéntica
escala vertical, sin conectar años ni meses ausentes. Imagen revisada en
_local/mazar-research/contrasts/contrastes.png y resumen summary.json.
En los periodos seleccionados: mínimo abril2024 de2107,327m el18abril;
máximo junio–julio2024 de2153,061m el22junio; febrero2025 reporta2154,322m
el19febrero. Este último supera el máximo nominal2153: conservar como dato
reportado pendiente de contraste con lecturas horarias/control operativo, NO
afirmar desbordamiento ni error instrumental sin evidencia.

scripts/catalog_mazar_scenes.py consultó Sentinel2L2A EarthSearch con ventana
aproximada[-78.69,-2.74,-78.60,-2.58], NO polígono validado del embalse.
Respuestas crudas/hashes en
_local/mazar-research/satellite-catalog-20261020T052713Z/.
Primera página:12 escenas abril2024,24 junio–julio2024,10 febrero2025,
50 agosto–19octubre2026; el servicio ofrece next en las cuatro búsquedas,
por lo que todavía NO es un catálogo exhaustivo. Incluye teselas solapadas.
No se descargaron píxeles ni se evaluó QA local; no llamar escenas despejadas
a las de menor nubosidad global. Próximo: completar paginación acotada,
verificar figura de ubicación CELEC y preparar ventanas RGB/SCL alineadas.

## Ampliación aprobada: nivel alto y bajo en una sola pieza

Adquiridas respuestas oficiales CELEC de cota/caudal/energía para abril,junio,
julio,septiembre,octubre,noviembre,diciembre2024 (213 días por variable), y
febrero2025 (28 días por variable). No es todo2024: no llamar extremos anuales
a los mínimos/máximos de esta selección. Carpetas:
_local/mazar-research/series-2024-20261020T052257Z/
_local/mazar-research/series-2025-20261020T052311Z/
Script collect_mazar_series.py admite --year y --months; diciembre cruza a enero
del año siguiente. Originales conservados; no se modificaron los de2026.

CELEC documenta cota máxima2153msnm el10febrero2025. La página muestra fecha de
publicación7abril2025 pero el cuerpo identifica el evento10febrero; distinguirlos.
https://www.celec.gob.ec/cocacodo/noticias/presa-mazar-alcanza-su-cota-maxima-y-el-gobierno-del-nuevo-ecuador-reafirma-un-servicio-energetico-eficiente/
Contraste narrativo: descenso2024 → recuperación/nivel alto2025 → descenso2026,
con años rotulados y huecos honestos. Nivel alto no equivale a desastre; distinguir
generación, almacenamiento disponible y vertimiento. No se verificó aún una serie
de vertimientos ni un episodio de desbordamiento: NO afirmarlos.

CENACE informe anual2024 indexado, página impresa87: reporta racionamientos
16–30abril y22septiembre–19diciembre2024, y1922,69GWh por racionamientos.
Los78224,8MWh por fallas/mantenimientos son otra categoría, NO intercambiable.
Pendiente descargar PDF y revisar página/tabla original antes de guion final:
https://www.cenace.gob.ec/wp-content/plugins/download-monitor/download.php?force=1&id=4754
No repartir el total anual entre días ni convertirlo en curva diaria inventada.
Acceso a pestaña del usuario falló por preferencia de navegador deshabilitada;
no se afirma haber leído la pestaña aunque el usuario sí la tenga abierta.

## Avance: series alineadas y gráfico revisado

Ejecutado scripts/analyze_mazar_series.py: hashes originales verificados,
sin páginas pendientes ni fechas duplicadas. 80 días comunes consecutivos,
1agosto–19octubre2026, mediante conversión explícita UTC−05 de etiquetas fuente.
No se verificó independientemente la convención de cierre del día operativo ni
los conteos de muestras de cada promedio; conservar esa limitación.

Promedios de cota reportados: 7septiembre2145,35125m; 19octubre2122,11114m.
Diferencia−23,24011m. NO comparación de dos lecturas instantáneas. El portal
reporta ceroMWh los días3–4octubre; no se interpreta por sí solo como apagón,
falla o mantenimiento. La generación tiene variación diaria y no reproduce
simplemente la pendiente del nivel: explicar almacenamiento/operación antes
de sugerir una correlación. Sin cálculo de correlación con racionamientos.

Salidas privadas en _local/mazar-research/series-20261020T051243Z/analysis/:
aligned.json con datos/estadísticas/limitaciones y mazar-series.png revisado
visualmente. Gráficos separados y eje temporal común, sin dobles escalas.
Pruebas tests/test_mazar_series.py: null distinto de cero, conversión de día,
rechazo de duplicados, no finitos y timestamps sin zona; ambas aprobaron.

CENACE nuevamente devolvió502/timeout el20octubre; no se ignoró TLS.
Se localizó además un documento CELEC de interconexión FV Mazar con referencia
geográfica al embalse, pendiente lectura y verificación de figura antes de
fijar el AOI de imágenes (no confundir Mazar con Amaluza):
https://www.celec.gob.ec/celecsur/wp-content/uploads/2026/01/ANEXO-4-Informe-Tecnico-Interconexion-PGF-Mazar-Flotante.pdf
Todavía no hay imágenes Sentinel descargadas ni timelapse final.
Pregunta aprobada: «¿Qué pasa con la electricidad cuando baja el agua de Mazar?».
Una sola pieza explicativa, estilo vigente Ecuador Vivo / Andes Pulso, créditos
Henry P. Conteron Moreta. No atribuir automáticamente apagones al embalse.

## Adquisición real completada

Portal oficial CELEC SUR:
https://www.celec.gob.ec/celecsur/produccion-en-linea-detalle/
enlaza https://generacioncsr.celec.gob.ec/graficasproduccion/.
El cliente público identifica para MAZAR cota30031 y caudal30538; generación
mazEnerMes en MWh. Respuestas públicas sin autenticación descargadas y hashes
conservados; no scraping de cuentas ni solicitudes institucionales.

Carpeta de descubrimiento: _local/mazar-research/20261020T051204Z/.
Series originales: _local/mazar-research/series-20261020T051243Z/.
Scripts reproducibles: collect_mazar_sources.py, collect_mazar_series.py.

Para cada variable (cota, caudal, energía) se adquirieron agosto31 registros
no nulos, septiembre30 y octubre31 con19 no nulos. Son80 registros no nulos
por variable; la coincidencia de conteos NO demuestra todavía alineación exacta.
hasMore y timestamps se conservan en originales. Cota/caudal se consultaron con
pointValuesMesAvg (promedios diarios según el cliente); energía con mazEnerMes.
No confundir promedios diarios con la cota instantánea citada en noticias.
No sustituir null por cero. Un cero de energía debe conservarse como valor
reportado, sujeto a revisión de semántica/operación, no etiquetarse como fallo.
Las fechas crudas usan Z; comprobar frontera y convención del día operativo
antes de agregar por fecha Ecuador UTC−05. No usar el día20 incompleto.

CENACE: las solicitudes directas HTTPS dieron SSLError y el navegador web
502/timeout. NO se deshabilitó verificación TLS. Pendiente una vía pública
segura para demanda, generación por fuente, importaciones y energía no servida.
No calcular correlación con apagones sin esa serie y sus definiciones.

## Advertencias científicas que gobiernan la pieza

- Presa=estructura; embalse=agua almacenada. Nivel, área y volumen son distintos.
- Cota de diseño mínima2098 y máxima2153msnm según ficha técnica CELEC.
  La prensa cita2115 como límite operativo. No dibujar2115 como mínimo universal
  ni prometer apagones al alcanzarlo sin verificar directiva operativa vigente.
- El nivel responde a entradas y salidas, incluida operación; no es lluvia sola.
- Potencia depende de caudal turbinado, salto neto y rendimiento. Caudal de
  entrada de cuenca NO equivale a caudal por turbinas. No inferir MW desde esa
  serie con una multiplicación injustificada ni equiparar MWh con MW.
- El agua continúa aguas abajo: explicar la cascada Mazar–Molino–Sopladora,
  sin sumar potencias como si fueran una medición de producción simultánea.
- Una caída puede acompañarse temporalmente de más generación por desembalse.
  Nivel bajo y baja generación no tienen una relación instantánea obligatoria.
- Para apagones distinguir indisponibilidad, demanda, importaciones, cortes
  programados, cortes efectivos y energía no suministrada. No convertir horas
  máximas de corte local en una serie nacional homogénea.
- 2026 e historia2024 separados; no unirlos como una sola serie continua.

## Secuencia de producción

1. Auditar fechas/duplicados/nulls/unidades y cruzar días comunes de las tres
   series CELEC. Producir gráficos separados con eje temporal compartido.
2. Recuperar contexto CENACE por acceso seguro. Solo entonces evaluar si procede
   correlación exploratoria, con tendencias, rezagos y autocorrelación explícitos;
   sin selección de rezago por resultado atractivo ni causalidad inferida.
3. Localizar límite del embalse con fuente verificable y catalogar Sentinel2
   agosto–19octubre2026; aún NO adquiridos ni auditados en este avance.
4. Control de nubes/sombras por píxel y misma grilla/encuadre. Sentinel1 como
   complemento solo con órbita/geometría comparables, corrección y máscara de
   sombra/layover; no asumir que todo píxel oscuro es agua.
5. Timelapse únicamente de observaciones válidas, fecha real visible y huecos
   temporales honestos. Suavizado visual no altera clasificación ni mediciones.
6. Guion y storyboard con datos aprobados, luego composición HyperFrames y
   revisión visual antes de render. No inventar mapas para cubrir faltantes.

## Arco narrativo preliminar (no listo para grabar)

Pregunta → evolución observada del embalse → balance entradas/salidas →
turbina/salto/caudal → gráficos de generación → otras fuentes y demanda →
qué permite concluir la evidencia sobre cortes y qué no.
Esquemas identificados como conceptuales, mapas como observaciones y gráficos
con variable, unidad, frecuencia y fuente. Duración se decide tras el guion,
no comprimiendo explicaciones para encajar una cifra arbitraria.

## Fuentes primarias

- CELEC ficha técnica:
  https://www.celec.gob.ec/celecsur/informacion-tecnica/central-hidroelectrica-paute-mazar/
- CELEC portal de producción citado arriba.
- CENACE operación: https://www.cenace.gob.ec/info-operativa/InformacionOperativa.htm
- CENACE informes: https://www.cenace.gob.ec/informes-mensuales-de-gestion/
- DOE, caudal y salto en generación:
  https://www.energy.gov/cmei/water/how-hydropower-works
- ESA WorldWater, superficie y niveles como observaciones distintas:
  https://eo4society.esa.int/projects/worldwater-surface-water-dynamics/
# Revisión navegable local de los dos tramos — 20/10/2026

- Abrir `_local/mazar-research/revision/index.html` directamente, sin servidor ni acceso a cuentas.
- Generador reproducible: `scripts/build_mazar_review.py`; plantilla: `scripts/mazar_review_template.html`.
- Dos encuadres sincronizados, siete fechas observadas, separados en bloques Sentinel-1A y Sentinel-1C. Controles anterior/siguiente, deslizador discreto y reproducción voluntaria de dos segundos por observación (no tiempo físico).
- Cota diaria CELEC asociada al día UTC−05 de la serie; no se presenta como nivel instantáneo del paso satelital. No hay estimación de superficie, volumen ni causalidad con apagones.
- Verificación: 14 huellas SHA-256 de imágenes comprobadas y sintaxis JavaScript aceptada por `node --check`. La inspección interactiva queda pendiente: la herramienta devuelve «Local browser use is disabled in Work settings».
- Esta revisión no es todavía un video final ni una clasificación validada del agua.

# Color radar y Sentinel-2 natural — 20/10/2026

Se añadió a la revisión local una paleta radar azul–arena con escala fija −30 a +5 dB, alternativa en grises y un bloque Sentinel-2 RGB con cuatro fechas propias. No son fechas coincidentes con Sentinel-1. Se conservan las nubes, sin fusión óptico-radar ni generación artificial de detalles. El color azul representa retorno débil, no una clasificación de agua. Productos regenerables mediante `scripts/prepare_mazar_display.py` y `scripts/build_mazar_review.py`.

NDWI evaluado: `(B03-B08)/(B03+B08)` según https://github.com/sentinel-hub/custom-scripts/blob/main/sentinel-2/ndwi/README.md . No calculado sobre TCI/RGB: faltan las bandas reflectivas calibradas y su QA alineada. Su cálculo y validación quedan pendientes. Limitaciones SAR: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/S1GRD.html .

# Máscara contextual sobre fondo óptico — 20/10/2026

La revisión permite activar/desactivar radar sobre RGB Sentinel-2 del 13/08/2026. No se usa ni se afirma disponer de Google Earth actual. Máscara orientativa: unión de candidatos de agua SCL clase 6 de las cuatro escenas ópticas seleccionadas, remuestreo categórico vecino próximo en la misma grilla UTM; corredor de visualización de 100 m con vecindad cuadrada. Amarillo delimita candidatos de referencia, NO orilla de cada fecha. No se altera la clasificación ni se calculan áreas. Nubes, errores SCL y vacíos conservan sus limitaciones. Fondo y radar son de fechas distintas, indicado en pantalla. Procedencia guardada en `reference-mask.json` para ambos encuadres. Inspección de PNG realizada; prueba JavaScript con DOM simulado verifica cambio entre bloques y existencia de imágenes, no sustituye revisión en navegador.

# Revisión para público no especialista — 20/10/2026

Se sustituyó la plantilla acumulativa por una vista única y sencilla: dos fechas del mismo tramo, selector de lugar, señal orientativa «Agua», escala de 500 m y norte. Una leyenda distingue agua oscura, laderas y nubes. La diferencia de nivel se calcula exclusivamente con la serie diaria CELEC y se explica que no es profundidad ni estimación desde la fotografía. Se advierte expresamente sobre las nubes de agosto y abril; no se promete comparación de orillas en sectores ocultos. Radar permanece disponible en una sección técnica desplegable, sin mezclarlo con el RGB. Máscaras experimentales no se muestran en esta presentación; sus archivos originales se conservan.

Verificación: inspección de RGB de ambos tramos, `node --check` y `node scripts/check_mazar_review.cjs` (fechas, tramos, cifras, aviso de nubes, ayudas y rutas radar). Revisión de diseño en navegador pendiente: `cua.getState()` sigue devolviendo que el uso local del navegador está deshabilitado.

