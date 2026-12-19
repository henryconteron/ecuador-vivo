# Primer caso histórico: Guápulo–Auqui, septiembre de 2024

Estado: evidencia adquirida y revisada; **no reconstrucción ni validación del
ensayo ForeFire anterior**. Fecha de revisión: 19 octubre 2026.

## Actualización: vectores originales del geoportal municipal

Localizada la fuente oficial GeoQuito, servicio Hosted/incendios_forestales_dmq_a.
Se adquirieron capa1 (61 polígonos de afectación) y capa2 (6 cuadrantes de
intervención), metadatos de servicio/capas e ítem del portal. Snapshot privado
en `_local/fire-history/guapulo-20240924/municipal-vectors/`, audit.json con
peticiones, hashes, atributos y limitaciones. Script prepare_guapulo_vectors.py.

No fue necesario georreferenciar a ojo el mapa PDF. Los vectores están
publicados con CRS4326; se transformaron con ejes explícitos a UTM17S para
el análisis. **La capa de afectación no contiene identificadores de incendio
ni fechas de observación** (campos objectid, nam, area y campos geométricos;
nam vacío). Fecha de creación/modificación del servicio no equivale a captura.
No se ha demostrado qué polígonos pertenecen exactamente a este evento.

25 objetos intersectan el recorte actual. Los originales60 y61 tienen
autointersecciones; se conservaron intactos. Solo en copia de análisis se
aplicó Shapely2.1.2/GEOS make_valid(method=linework), registrando motivo,
área antes/después y versión. Ambas copias resultaron poligonales válidas,
sin cambio de área significativo a la precisión mostrada. Eso no demuestra
exactitud posicional ni autoriza usarlas como perímetro independiente fechado.

Unión de los25 candidatos:170,858 ha en UTM17S,166,775 dentro del recorte.
Estos son valores geométricos de la selección, **no hectáreas quemadas
atribuidas a Guápulo**. El97,61% dentro del recorte solo describe esta selección:
objetos totalmente externos no entraron, así que no prueba cobertura del evento.
Tampoco se fuerza su coincidencia con193,65ha del informe SNGR.

Contraste visual revisado en municipal-vectors/comparison.png, generado por
plot_guapulo_vectors.py: amarillo=afectación candidata; cian discontinuo=
cuadrantes operativos, que NO se usan como área quemada. Soporte espectral
conjunto en3193 de4175 celdas cuyo centro está en la unión y dentro del recorte
(76,48%). Es disponibilidad segúnQA, NO exactitud, acuerdo o habilidad predictiva.

La procedencia oficial permite avanzar, pero faltan identidad/tiempos/precisión
de captura de esos polígonos. El ítem no declara licencia ni crédito en sus
campos de metadatos: originales y derivados quedan locales, sin redistribución
automática. No se contactó a instituciones ni se modificó el motor/visor.

## Actualización: imágenes y cambio espectral procesados

Ejecutado `scripts/prepare_guapulo_change.py` sobre las adquisiciones del
17 septiembre y 7 octubre. Recortes nativos B8A/B12 de 20 m, misma grilla
EPSG:32717, 181×180 celdas. RGB del proveedor descargado solo como contexto
visual (selección nearest de 10 a 20 m, no banda analítica ni máscara).

Calibración explícita por activo: escala STAC 0,0001, offset original -0,1,
indicador `earthsearch:boa_offset_applied=true` en las dos escenas. Siguiendo
la política del proveedor para esta colección COG original, offset efectivo0;
no restar otra vez0,1. Rasterio lee DN sin calibrar automáticamente; escalas
y offsets del propio TIFF (1/0), valores STAC y decisión efectiva quedan en
el recibo. Esto sigue la declaración del proveedor: no es una calibración
independiente de laboratorio ni una regla para todas las colecciones Sentinel.

NBR=(B8A−B12)/(B8A+B12), dNBR=NBR_antes−NBR_después. B8A es NIR estrecho,
no idéntico a B8 o NBR Landsat. No se trasladan umbrales de severidad externos.
Se usa la intersección terrestre SCL4/5 de ambas fechas, excluyendo agua y clases
dudosas; se erosiona con vecindario cuadrado de radio2 celdas (40 m por eje).
NoData y denominadores no válidos permanecen excluidos; sin rellenar huecos.

Resultado: 24.118 celdas con soporte conjunto, 74,027 % del recorte. dNBR
aproximado entre -0,3613 y0,7098. Es cobertura según QA, NO porcentaje de
exactitud. No equivale a hectáreas quemadas. No se verificó ausencia de humo;
la imagen posterior presenta posible bruma residual. Cambios de humedad,
iluminación y otros cambios en 20 días también pueden intervenir.

Derivados privados en `_local/fire-history/guapulo-20240924/spectral-change/`:
`nbr-pre-post-difference.tif` (3 bandas float32, NoData -9999), `comparison.png`,
recortes fuente y `analysis.json` con URLs, calibración y hashes.
Vista regenerable: `scripts/plot_guapulo_change.py`.
Verificados en el TIFF real CRS, grilla, máscaras iguales, resta, número de
celdas y SHA256; seis pruebas focales aprobadas. No cambio del visor ni del
caso hipotético SH1, no publicación. El texto posterior que decía que faltaban
bandas refleja el estado previo a este procesamiento.

## Evidencia oficial

Se conservaron los originales de los informes SNGR 01, 03 y 09 con sus hashes,
URLs, número de páginas y fecha de descarga. Registro reproducible:
`scripts/prepare_guapulo_history.py`. Archivos privados en
`_local/fire-history/guapulo-20240924/`; índice `acquisition.json`.

Cronología curada y referencias por página en
`data/fire/guapulo-2024-evidence.json`. Se distinguen el inicio del período de
reporte, los cortes de información, la publicación y la liquidación. La hora
de inicio de un informe NO se utiliza como medición de la ignición.

Los informes 01 y 03 mantienen una estimación preliminar de 146 ha; el 09
reporta 193,65 ha. Estos valores pueden incluir revisiones y no proporcionan
por sí solos una curva horaria de crecimiento. No se interpolan como tal.

El informe 09, página 5, incluye un mapa atribuido al informe ejecutivo PMU
de Bomberos Quito del 30 septiembre. Revisado visualmente con Poppler:
`sitrep09-page5.png`. Muestra una huella territorial, pero no hemos adquirido
su vector original, CRS, precisión ni horas de captura. La fecha del informe
NO se asigna automáticamente a la adquisición de las imágenes del mapa.

El informe 03, página 1, reproduce un boletín meteorológico de predicción
INAMHI. Revisado visualmente (`sitrep03-page1.png`): es un **pronóstico**, no
una serie de estaciones medidas ni viento automáticamente apto para el motor.

## Búsqueda y calidad satelital realmente ejecutadas

Catálogo público Earth Search, Sentinel-2 L2A, consulta 15 septiembre–10 octubre
2024 sobre un área de búsqueda amplia de Quito. Cinco escenas encontradas;
metadatos completos y página siguiente vacía conservados, sin inventar escenas.

Se descargaron únicamente ventanas pequeñas de SCL nativo a 20 m sobre el
dominio del DSM existente. `scripts/audit_guapulo_scenes.py` conserva TIFF,
transformada, dimensiones y SHA256 por escena, con conteos en scene-quality.json.
La ventana se ajusta hacia afuera a celdas nativas: puede exceder marginalmente
el rectángulo de 3,6 km. No se ha verificado que cubra toda la huella histórica.

| Adquisición | Fracción local candidata despejada (SCL 4/5/6) |
|---|---:|
| 17 septiembre | 89,69 % |
| 22 septiembre | 0 % |
| 27 septiembre | 57,81 % |
| 2 octubre | 78,15 % |
| 7 octubre | 99,07 % |

Son resultados de la clasificación SCL, no porcentajes de exactitud ni garantía
de ausencia de humo. Se excluyen NoData, clases inciertas, sombras, nubes y
cirros; no se aplicó todavía buffer de borde de nubes ni inspección espectral.
La cobertura conjunta pre/post debe calcularse por intersección de máscaras;
no se deduce multiplicando o promediando estas fracciones.

Primer par candidato: 17 septiembre / 7 octubre. La fecha posterior incorpora
un intervalo de cambios tras el incendio; un futuro dNBR no puede atribuirse
automáticamente todo al fuego. No se descargaron aún bandas de reflectancia
ni se calculó dNBR: antes hay que verificar escala/offset de estos activos.
La clasificación de uso de suelo tampoco equivale a parámetros de combustible.

## Próxima secuencia y criterios de avance

1. Obtener y revisar reflectancias pre/post y QA; generar cambio espectral
   en la intersección válida, sin rellenar huecos ni usar umbral universal para
   declarar área quemada o severidad. Extender dominio si la huella lo requiere.
2. Buscar el perímetro original de Bomberos/PMU, primer frente con hora y
   evolución. Si solo hay mapas, georreferenciación con puntos independientes,
   error medido y advertencia: no convertir una captura en verdad de campo.
3. Adquirir estaciones/viento horario y humedad de combustible; reanálisis puede
   servir como escenario auxiliar, no como observación local equivalente.
4. Definir combustibles del evento, supresión y condiciones iniciales antes de
   ejecutar una reconstrucción. No calibrar todos los parámetros al contorno final.
5. Comparar a tiempos coincidentes y reservar datos/casos independientes para
   evaluar errores. Hasta entonces no comunicar habilidad predictiva validada.

No se contactó a instituciones ni se usaron credenciales. No hay gastos,
publicación GitHub, cambio al caso SH1 o afirmación de validación.

## Fuentes

- [Índice SNGR de informes 2024](https://www.gestionderiesgos.gob.ec/incendios-forestales-2024/).
- [Informe 01](https://www.gestionderiesgos.gob.ec/wp-content/uploads/2024/09/SitRep-No.-01-Incendios-Forestales-24092024-al-24092024-4.pdf).
- [Informe 03](https://www.gestionderiesgos.gob.ec/wp-content/uploads/2024/09/SitRep-No.-03-Incendios-Forestales-24092024-al-25092024-1.pdf).
- [Informe 09](https://www.gestionderiesgos.gob.ec/wp-content/uploads/2024/09/SitRep-No.-09-Incendios-Forestales-24092024-al-30092024.pdf).
- [Earth Search](https://element84.com/geospatial/introducing-earth-search-v1-new-datasets-now-available/).
- [Política de offsets del proveedor](https://github.com/Element84/earth-search/discussions/26).
- [Definición dNBR, USGS](https://burnseverity.cr.usgs.gov/glossary).
- [GeoQuito: servicio municipal de incendios](https://geoquito.quito.gob.ec/server/rest/services/Hosted/incendios_forestales_dmq_a/FeatureServer).
- [GeoQuito: capa de afectación](https://geoquito.quito.gob.ec/server/rest/services/Hosted/incendios_forestales_dmq_a/FeatureServer/1).
- [GeoQuito: cuadrantes de intervención](https://geoquito.quito.gob.ec/server/rest/services/Hosted/incendios_forestales_dmq_a/FeatureServer/2).

Las copias completas originales se conservan localmente para auditoría; la ficha
es una síntesis, no una reproducción del informe ni aval de las instituciones.
