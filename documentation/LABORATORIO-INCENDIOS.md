# Laboratorio de incendios: estado y contrato de datos

19 octubre 2026. Implementación local, no publicada automáticamente.

## Caso espacial Quito ejecutado — actualización más reciente

Actualización del visor: el caso ahora se puede cargar desde Escenario →
ForeFire · caso espacial Quito, después de activar la exploración geográfica.
Selector discreto, reproducción/pausa y ocultar comprobados en navegador local.
Fuente local fija /api/fire/quito-fronts; no publica recibos ni carpetas privadas.
Exportador export_forefire_case.py: UTM17S→WGS84, ejes explícitos, cada frente
como línea cerrada independiente. No infiere huecos ni superficies quemadas.
Alturas DSM en propiedades, no afirmadas como alturas elipsoidales GeoJSON.
El ensayo uniforme conserva sus controles independientes: no modifica este caso
precalculado. Las frases posteriores sobre falta de conexión son históricas.

ForeFire 2.5.0 con RothermelAndrews2018 recibió el DSM real completo de Quito
(120×120 celdas de 30 m) mediante bindings NumPy. Se verificó devolución
exacta de alturas y registro por centros, con filas sur→norte. No fue necesario
construir un NetCDF según la documentación antigua. Scripts reproducibles:
`scripts/run_forefire_quito.py` y `scripts/plot_forefire_quito.py`.

SH1 uniforme, viento local (3,0) m/s e ignición son supuestos de integración,
NO combustible cartografiado, tiempo observado ni reconstrucción histórica.
Once estados guardados, 17 nodos finales. Tiempo final informado por ForeFire:
601 s frente a 600 s solicitados; ambos se conservan. Control plano separado:
16 nodos a 606 s, por lo que no es contraste estricto a tiempo idéntico.

Salida íntegra y procedencia: `_local/fire-landscapes/quito-forefire-sh1/case.json`;
control: `_local/fire-landscapes/quito-flat-control-sh1/case.json`.
El recibo conserva estados nativos, tabla SH1, versiones y hash del DSM.
`preview.png` del primer directorio muestra únicamente frentes calculados y
relieve real, con advertencia explícita. Dos pruebas focales aprobadas para
orientación, dimensiones, NoData/CRS y lectura del tiempo nativo.

El visor web NO consume aún estos frentes: conserva su trayectoria de cabeza
anterior. Pendiente adaptador geográfico de frentes/huecos y controles; después,
combustibles y meteorología observados y validación independiente local.
Los apartados históricos siguientes no deben interpretarse como estado vigente
cuando contradigan esta actualización. No es herramienta operacional.

## Preparación para motor espacial (último incremento)

### Verificación tras reiniciar Windows

Ubuntu instalado y Python3.14.4 funcional en WSL. Entorno exclusivo Linux
`/opt/ecuador-vivo/forefire`, con ForeFire2.5.0 y dependencias en ruedas binarias.
No modifica el Python de Studio. `scripts/verify_forefire.py` ejecutó el
[quickstart oficial](https://forefire.readthedocs.io/en/latest/getting_started/quickstart.html)
con modelo **Iso**: dominio10km, inicio(5000,5000), tiempo1000s y122nodos de frente
en la salida. `pip check` aprobó. Recibo local:
`_local/fire-engine-linux/official-smoke.json`, con salida cruda y versiones.

Esto verifica instalación/ejecución, NO exactitud física ni un incendio ecuatoriano.
El motor avisó que no encontró `./ForeFire/fuels.ff`; Iso no necesita la tabla de
combustibles, pero Rothermel sí exige preparar su parametrización antes de usarlo.
No se oculta ni interpreta el ejemplo como validación de Rothermel. La prueba no
utiliza el DEM de Quito. No se inició servicioLinux permanente ni apertura de red;
se requiere cuenta sin privilegios antes de desplegar un servicio persistente.

`scripts/prepare_fire_landscape.py`, ejecutado con el venvGIS existente, exportó
`_local/fire-landscapes/quito-glo30/`: elevación, pendiente, orientación de cuadrícula
y orientación verdadera en GeoTIFF georreferenciados, con manifest y SHA256.
Mismo DSM real120x120/30m ya documentado; NO se obtuvo nueva observación1m/5m.
Los4rasters comparten extensión, transformación, CRS y máscara de soporte.
14,400alturas y13,924derivadas válidas. La orientación verdadera se calcula con
inversaUTM y azimutWGS84 hacia un desplazamiento1m de cuadrícula cuesta abajo.
No se confunden signos de filas, nortegrid o nortetrue; plano queda sin aspecto.
No se corrige el factor de escala local para pendiente. Script crea nueva carpeta,
rehúsa sobrescribir. Preparación topográfica solamente, NO casoForeFire ejecutable
ni mapa de combustible ni pronóstico de incendio.

Fuentes verificadas para siguiente etapa:
- [Instalación oficial ForeFire](https://forefire.readthedocs.io/en/latest/getting_started/installation.html):
  wheels Linux/macOS; Windows requiere ruta Linux/WSL o Docker.
- [IGM geovisor raster](https://www.geoportaligm.gob.ec/visor_raster/index.html):
  productos de elevación y servicios de visualización; no se ha verificado un
  archivo de alturas de mayor resolución descargable y licenciado para esta zona.
- [JAXA AW3D](https://earth.jaxa.jp/en/data/2552/index.html): versión gratuita~30m,
  no se anuncia como mejora de resolución sobreGLO30.

Usuario autorizó instalaciónWSL+Ubuntu sin reiniciar automáticamente. Instalador
elevado lanzado, verificación funcional pendiente. No se instala ForeFire hasta
disponer del entorno; no afirmar que la interfaz actual ya usa su motor espacial.

Actualización: WSL3.0.3.0/kernel6.18.54.1 instalado; Windows informa éxito con
cambios pendientes de REINICIO. No reiniciado automáticamente. Ubuntu y ForeFire
no operativos/verificados todavía. Después del reinicio comprobar distribución
antes de instalar el motor. No cambiar BIOS por un mensaje de virtualización
durante esta transición: el sistema informa HypervisorPresent=True.

## Ensayo numérico local (continuación)

### Ladera uniforme, sin duplicar parámetros

En Datos puede cargarse el DSM de Quito o un DEM preparado. Al seleccionar una
celda, **Usar solo pendiente de la celda del DEM** copia su inclinación al ensayo.
Derivadas centrales con cuatro vecinos cardinales en grilla métrica; sin vecinos
válidos/bordes se bloquea, igual si supera45°. Es una estimación local dependiente
del soporte del DSM (incluye superficie, no necesariamente terreno desnudo).
No se corrigen factores locales de escala de la proyección ni se afirma precisión
geodésica/catastral. La celda real se extiende como hipótesis uniforme, no como
un campo espacial de propagación.

La orientación mostrada se refiere al norte UTM, no al norte geográfico: la
convención de filas hacia el sur se corrige en atan2(-dz/dx,dz/drow). Se deja null
en plano. No se transfiere al motor sin resolver convergencia de meridianos; la
orientación geográfica permanece manual e hipotética. El JSON de resultado añade
input_context.slope con celda, coordenadas UTM, fuente, paso, método y orientación
de cuadrícula informativa. Editar la pendiente retira esa atribución. Cargar otro
DEM la invalida y exige volver a copiar o asumir manualmente.

Hay un solo conjunto de viento/duración; los exportadores de exploración y DEM
lo reutilizan. En **Ladera uniforme · ajustar**, pendiente0–45° y orientación
cuesta abajo0–359° representan hipótesis constantes, no un DSM espacial. En plano
la orientación no tiene significado y se exporta null. Pendiente positiva sin
aspecto explícito se rechaza en la API. Prueba de orientación: sin viento, ladera20°
en cuatro aspectos cardinales produce dirección de cabeza cuesta arriba.

La distancia del motor sobre ladera no se confunde con la distancia horizontal.
Para un plano uniforme, gradiente en dirección de avance = tan(pendiente) ×
cos(dirección−aspecto); distancia horizontal = distancia sobre ladera /
sqrt(1+gradiente²). Se conservan ambas en JSON y la línea usa la horizontal.
En terreno real heterogéneo esta conversión no sustituye un solver de propagación.
Referencia primaria: [USFS BehavePlus Design and Features, sección14.2](https://www.fs.usda.gov/rm/pubs/rmrs_gtr249.pdf),
herramienta de conversión entre distancia de ladera y distancia horizontal.
No se infiere dirección preferente si tanto viento como pendiente son cero.

En **Humedad del combustible · ajustar** pueden introducirse las cinco clases.
Son porcentajes sobre masa seca:100×masa de agua/masa seca, no humedad relativa
del aire. Las clases1h/10h/100h son clases de respuesta de combustible muerto,
no su edad. Combustible vivo puede superar100%. La API transforma porcentajes a
fracciones una sola vez. Límites de interfaz del ensayo: muertos1–60%, vivos1–300%;
estos límites de entrada no constituyen validación científica del modelo.
El JSON conserva los cinco valores y su origen hipotético. Si falta alguna clase
en una solicitud personalizada, se rechaza en vez de completar silenciosamente.
La ausencia del objeto completo mantiene los defaults6/7/8/90/120% para compatibilidad.
Prueba de sensibilidad TL8/viento10kmh: muertos20/22/24%, vivos90/120% produce
195.8m/h frente a378.3m/h con6/7/8%, en el modelo homogéneo. No extrapolar esta
comparación a cualquier vegetación, ni interpretarla como evaluación de riesgo local.

El ensayo ahora admite procedencia del viento en grados desde el norte. El motor
se comprobó en los cuatro puntos cardinales: la dirección de cabeza queda a180°
de la procedencia, en estos casos uniformes y planos. Al marcar Inicio en el mapa
y calcular, una línea amarilla discontinua muestra únicamente esa distancia en
dirección de cabeza. Se transforma a coordenadas mediante geodésica esférica
(radio6371008.8m); es una representación, no un cálculo sobre el DSM ni un frente.
El deslizador de minutos escala distancia con tiempo sin pedir cálculos al servidor.
Está separado del registro de detecciones fechadas. Sin viento no se dibuja una
dirección preferente. La vista Planta evita ocultamiento detrás del relieve.
Cambiar entradas/inicio retira la proyección anterior y exige recalcular; resultados
asíncronos obsoletos se descartan. No existe aún propagación espacial heterogénea.

Abrir http://127.0.0.1:8543/incendios.html y entrar en **Escenario**. El puerto8542
solo sirve archivos: para calcular se usa el nuevo servidor local8543.
Arranque desde PowerShell: `& './tools/fire/start-lab.ps1'`.
Instalación opcional reproducible: `& './tools/fire/setup-engine.ps1'`.

El ensayo usa [Pyrothermel0.1.4](https://pypi.org/project/pyrothermel/0.1.4/),
envoltura de Behave, en runtime separado Python3.12.15. Dependencias oficiales
fijadas por SHA256; ~199MB locales, no subidos a Git. Licencia MIT y avisos del
paquete permanecen en `_local/fire-engine/site/pyrothermel-0.1.4.dist-info/licenses`.
No se afirma licencia propia sobre este motor.

Supuestos: superficie plana, combustible uniforme estándar estadounidense TL8 o
GR1, viento constante **a media llama** (no viento meteorológico a10m). Humedades
en fracción de masa seca: muertos1h=.06,10h=.07,100h=.08; herbáceo vivo=.90,
leñoso vivo=1.20. No son mediciones ni clasificación de vegetación de Ecuador.
Se calcula velocidad de cabeza (motor km/h, interfaz m/h), longitud de llama m,
intensidad kW/m y distancia idealizada velocidad×tiempo. No es una superficie
quemada, perímetro, reconstrucción histórica ni pronóstico para el punto del mapa.
El relieve y los parámetros geográficos siguen independientes. No usar para
evacuaciones ni decisiones de emergencia.

Comprobación de software: `scripts/fire_engine.py --verify` reproduce las tres
filas0/10/20km/h del `example.md` publicado en el sdist0.1.4, tabla results_final,
con tolerancia absoluta5.1e-7 (publicado a6decimales). Usa exactamente la rutina
combinada de copas de ese ejemplo, que clasifica esos casos como superficiales.
El ensayo de la interfaz usa **solo la rutina superficial**, cuyos valores no son
intercambiables con la rutina combinada. Esta reproducción no valida el modelo
en campo ni su transferencia al Ecuador.

Límite de confianza: navegador → JSON local ≤4096B → proceso fijo con timeout10s.
Solo127.0.0.1, Host/Origin exactos, sin CORS, sin rutas/comandos arbitrarios ni
guardado de entradas. Una tarea a la vez. Runtime/_local/.git no se sirven;
solo páginas públicas, assets, data/fire y documentación. Sin directorios listables.
No es un servicio para desplegar públicamente: le faltarían autenticación y límites
de infraestructura adecuados a múltiples usuarios.

## Revisión de navegación e interfaz (sustituye el visor inicial)

`incendios.html` ahora abre un espacio cartográfico a pantalla completa, con
barra de navegación superior, herramientas flotantes, inspector Capas/Escenario/
Datos/Guía y registro temporal inferior. No se presenta como simulador terminado.
El modo predeterminado Territorio usa MapLibre GL JS6.14.0 vendorizado (~1,16MB
JS+CSS) con licencia/avisos conservados; el modo DEM local conserva Three.js.

La navegación conectada se activa expresamente con un botón. Solicita imágenes
de referencia Esri World Imagery, relieve Mapzen Terrarium en AWS y, al seleccionar
Calles, OpenStreetMap. No se mandan archivos locales, credenciales ni GPS del
dispositivo; los proveedores reciben solicitudes de teselas/vistas y metadatos
normales de conexión. No hay telemetría propia. No se cachean ni descargan zonas
masivas. Deben revisarse sus términos/cuotas antes de desplegar a gran escala.
Las fuentes externas no se ofrecen como datos abiertos redistribuibles nuestros.

Funciones: desplazamiento continuo, rueda/pellizco, orientación/inclinación con
botón derecho, controles de cámara planta/oblicua/baja, WASD/QE con foco en mapa,
lugares predefinidos, coordenadas WGS84, norte, pantalla completa e inspector
ocultable. Vista baja no es Street View, colisión física, fotogrametría ni árboles
3D. No tiene el detalle de objetos reconstruidos mostrado en el video de referencia.

Inicio hipotético en coordenadas geográficas separado del inicio por celda DSM.
Medición geodésica con Haversine/esfera6371008.8m, no distancia sobre terreno ni
ruta de evacuación. Ambas se exportan como hipótesis, sin motor. Detecciones
GeoJSON cargadas se superponen y filtran acumulativamente por tiempo; se puede
reproducir únicamente sus fechas existentes, nunca un frente de fuego interpolado.
No hay detecciones precargadas ni inferencia de áreas quemadas.

Terreno Mapzen: `encoding:terrarium`, alturas sin exageración, resolución y datum
de fuentes variables; no se confunde con Copernicus DSM del modo local. Imágenes
Esri de fechas variables: no se usan como estado histórico de combustible.
Créditos visibles en control del mapa y enlaces de proveedor:
- https://maplibre.org/maplibre-gl-js/docs/examples/3d-terrain/
- https://registry.opendata.aws/terrain-tiles/
- https://github.com/tilezen/joerd/blob/master/docs/attribution.md
- https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
- https://www.openstreetmap.org/copyright

Comprobado en navegador local: mapa satelital/relieve cargado; arrastre cambió
centro -78.47200,-0.19900→-78.46677,-0.19656; inicio geográfico en
-78.46811,-0.20264, medición2vértices1.310km, pestañas y vista baja. No es una
validación de exactitud de imágenes, alturas, posiciones o predicciones.
También se verificó navegación por coordenadas hasta Galápagos (-90.32,-0.65),
fuera del recorte original. Inspector cerrado inicialmente en anchuras≤900px.
Pruebas `test-fire-navigation.mjs` y `test-fire-workspace.mjs`, ESLint; sin nuevas
dependencias Python ni instalación de motor. Guardado/exportación sin publicar.
`npm run check` completo aprobado:37 archivos de prueba JS descubiertos y7
validadores;4 advertencias documentadas preexistentes del catálogo geológico.

## Continuación: relieve real disponible

Botón «Explorar relieve real de Quito»: `data/fire/quito-terrain.json`, 143506bytes,
120×120celdas a paso30m, 3,6×3,6km, 14400alturas válidas. Contexto cercano a
Guápulo, NO coordenada de ignición observada ni reconstrucción del incendio2024.
Fuente Copernicus DEM GLO-30, COG AWS release2021, tile
Copernicus_DSM_COG_10_S01_00_W079_00_DEM. Ventana pequeña remota mediante GDAL,
sin guardar el mosaico completo; reproyección bilineal EPSG4326→32717.
Procesamiento reproducible: `scripts/prepare_quito_fire_terrain.py`.
Se conserva URL, ventana fuente, transformación, fecha de consulta y tratamiento
de NoData en `provenance`. No hay transformación de datum vertical; revisar la
especificación original antes de fusionar alturas con otra fuente.
Fuente/documentación: https://registry.opendata.aws/copernicus-dem/ y
https://copernicus-dem-30m.s3.amazonaws.com/readme.html.
DSM no equivale a terreno desnudo ni representa vegetación/edificios individuales.

Prueba real navegador local puerto8542: carga WebGL, marco, zoom y estado del
terreno comprobados. Doble clic selecciona celda; alternativa accesible fila/columna.
Pendiente derivada por diferencias centradas de vecinos axiales, sin rellenar
NoData; nula en borde/sin soporte. No es velocidad ni intensidad de fuego.

## Alternativas de motor examinadas

- ELMFIRE: Linux/WSL y condiciones comerciales específicas; no instalado.
- Pyretechnics: LICENSE.md actual también exige licencia para uso comercial;
  no se incorporó código ni se instaló. https://github.com/pyregence/pyretechnics/blob/main/LICENSE.md
- ForeFire: GPLv3 según repositorio; candidato de propagación, compilación y
  obligaciones de distribución aún por evaluar. https://github.com/forefireAPI/forefire
- Pyrothermel0.1.4: MIT declarado en PyPI, wrapper Behave/Rothermel; wheel Windows
  disponible para CPython3.12, pero este equipo tiene3.13/3.14. No instalado.
  No equivale por sí solo a solver de propagación sobre paisaje.
  https://pypi.org/project/pyrothermel/.

No se aceptan términos ni instalan runtimes pesados durante esta revisión.
No se garantiza compatibilidad comercial de un producto final sin revisar toda
la cadena de licencias y las condiciones de integración concretas.

## Funciona

`incendios.html`: inspección 3D de DEM preparado, rotación/zoom/teclado,
inicio hipotético por celda, parámetros hipotéticos, exportación JSON y consulta
cronológica de detecciones GeoJSON. Archivos solo en memoria del navegador.
Three.js r180 ya existente, sin dependencias nuevas ni servicios externos.
Sin superposición geográfica de detecciones al DEM todavía.

## No implementado ni afirmado

Motor de propagación, pronóstico, mapa de combustible validado, humedad,
meteorología histórica, reconstrucción de Quito, detecciones precargadas,
validación local, alertas operativas, evacuación y exportación a Studio.
No se sustituyen esos elementos por animaciones ficticias.

## DEM JSON v1

Preparar desde un DEM cuya fuente, licencia, datum vertical y NoData se hayan
comprobado. EPSG:32717 solo es el CRS horizontal; no identifica datum vertical.
Esta primera versión exige metros y no reproyecta ni corrige alturas.
`origin` es esquina superior izquierda [este, norte]; filas de norte a sur.
`elevations` es un vector por filas, con `null` para NoData. Paso cuadrado.
Hasta 200×200 celdas y 5 MB. No se rellenan huecos; se omiten sus triángulos.

```json
{"version":1,"crs":"EPSG:32717","units":"m","width":2,"height":2,
 "cellSize":30,"origin":[780000,9980000],"elevations":[100,110,null,130],
 "source":"EJEMPLO SINTÉTICO DE FORMATO, NO DEM ECUATORIANO"}
```

NoData excluido del inicio. Esfera naranja marca una hipótesis, no un incendio.
Se representan centros de celdas, sin exageración vertical; no es ortofoto ni
reconstrucción de árboles o edificios. Marco horizontal local, sin basemap.

Conversor disponible con Rasterio en el entorno existente:
`python scripts/prepare_fire_dem.py entrada.tif salida.json --provenance "Fuente, licencia, metros y datum vertical verificados" --col 0 --row 0 --width 150 --height 150`.
Requiere DEM monobanda ya preparado EPSG32717, norte arriba, celdas cuadradas;
rechaza escalas/offsets no aplicados. No reproyecta, no remuestrea, preserva NoData
y rechaza sobrescribir salidas. La declaración de unidades verticales es
responsabilidad de quien prepara el DEM; no se deduce del CRS horizontal.

## Detecciones

GeoJSON FeatureCollection WGS84 con hasta5000 puntos [longitud,latitud],
`properties.observed_at` ISO8601 con zona horaria y `properties.source`.
Ámbito acotado -93…-74 lon, -6…2 lat incluye Ecuador y entorno, no valida que el
punto esté dentro de frontera. Se ordenan por tiempo, sin interpolar propagación.
No se infieren perímetros, área quemada ni confirmación de incendio de cada punto.
La exportación incluye esas coordenadas: es una descarga local, no publicación.

## Motor: revisión antes de instalar

Documentación consultada https://elmfire.io/ y
https://github.com/lautenberger/elmfire, 19oct2026: Linux/WSL2,
compilador/MPI/GDAL; licencia AGPLv3 con Commons Clause y condiciones comerciales.
No se asumió autorización comercial ni se aceptaron términos. WSL no instalado
en este equipo. No se instalaron runtimes pesados ni se alteró seguridad.
Próximo paso: elegir motor con licencia apropiada y ejecutar un caso oficial
de verificación antes de datos ecuatorianos. Después: fuentes DEM, combustibles,
meteorología y perímetros independientes de un incendio histórico concreto.

Fuente para interpretar detecciones: https://firms.modaps.eosdis.nasa.gov/.
Pruebas: `node tests/test-fire-workspace.mjs` y ESLint de los dos módulos.
