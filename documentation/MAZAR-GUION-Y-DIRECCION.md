# Mazar: ¿un embalse bajo explica un apagón?

Estado: dirección de video y guion de trabajo. No es un montaje final ni una correlación estadística aprobada.

## Decisiones

Un solo video principal vertical para TikTok e Instagram, en español para público de Ecuador sin formación técnica. Duración orientativa 2:30–3:00, ajustable al narrarlo; no alargar con pasos de interfaz. El usuario pidió abrir con el resultado y aprovechar el proceso, las dos zonas y las diferencias Sentinel-1/2. La propuesta conecta todo con preguntas, no con una lista de herramientas.

Conservar el diseño de videos existente, no el crema del visor de investigación: fondo #04151e, texto #edf5f7, menta #58e4ce, azul #58b8f8, naranja #fd643b solo para conceptos. Barlow Condensed Regular/ExtraBold, titulares en mayúsculas. Crédito: Ecuador Vivo / Andes Pulso · Henry P. Conteron Moreta, Ing. Geociencias. Instagram @henry_conteron / TikTok @elgeocientifico. Una idea por plano y fuentes legibles. Mantener margen para subtítulos y controles de las plataformas.

HyperFrames es el destino del montaje. Figma conectado y autenticación verificada el 20/10/2026; informa asiento View y Code Layers desactivado. No se ha verificado edición en un archivo concreto ni se ha creado archivo Figma para Mazar. No confundir conexión con permiso de edición.

## Apertura y arco

1. **Resultado y pregunta.** Mismo tramo, dos fechas, mapa claro y nivel CELEC independiente. «Cuando baja el agua de Mazar, ¿significa que vienen apagones? Para responder, primero tenemos que separar tres cosas: el agua que vemos, el nivel que medimos y la electricidad que podemos producir».
2. **Qué muestra el resultado.** Primero presa/infraestructura, luego recodo aguas arriba. Nunca sustituir nubes por terreno seco. Presentar contornos temporales solo cuando la delimitación esté revisada; no usar el mapa SCL preliminar como prueba cuantitativa.
3. **Cómo vemos el agua.** «Pero ¿cómo sabemos que esa mancha es agua? Sentinel-2 registra luz reflejada en varias bandas. Una imagen natural nos orienta; comparar el verde con el infrarrojo cercano nos ayuda a buscar agua».
4. **Índice y máscara.** Animación en tres pasos con la MISMA observación real: fotografía, índice, candidatos azules sobre mapa. «El agua suele absorber fuertemente el infrarrojo cercano. El NDWI compara esa señal con la del verde. Pero un índice no es una verdad automática: hay que revisar sombras, nubes y los valores de las bandas». Fórmula pequeña opcional; no narrar álgebra ni grabar menús de SNAP. Rótulo siempre: clasificación preliminar hasta validación.
5. **Qué pasa con las nubes.** «¿Y si una nube tapa el embalse? Aquí entra Sentinel-1. En vez de esperar luz solar, envía pulsos de microondas y mide su eco. Puede observar de día y de noche y atravesar la nubosidad habitual. Pero mide algo distinto: no nos entrega una fotografía a color». Animación conceptual de dos recorridos: luz solar→superficie→Sentinel-2, con nube que oculta; pulso Sentinel-1→superficie→eco, cruzando nube. No insinuar que atraviesa montañas o que mide profundidad. Nube y pulso son esquema, no datos reales.
6. **Volvemos a Mazar y a la electricidad.** «Ahora sí: una imagen nos ayuda a ver dónde hay agua, y CELEC nos da otra pieza: su nivel. Pero el contorno no nos dice por sí solo cuánta electricidad puede producirse. También importan el caudal que atraviesa las turbinas y el desnivel disponible». Esquema conceptual de presa, conducción, turbina y generador. Caudal de entrada no se etiqueta como caudal turbinado. No usar la cota como altura hidráulica directa.
7. **Respuesta al gancho.** «Por eso, comparar Mazar con los apagones exige mirar también la generación, la demanda y el resto del sistema. Que dos curvas cambien a la vez no demuestra que una sea la única causa de la otra. El satélite cuenta una parte de la historia; los registros eléctricos completan la explicación».
8. **Cierre.** «La pregunta no es solo cuánto bajó Mazar, sino qué margen tenía todo el sistema para responder». Recuperar el mapa inicial, ahora con cada fuente y límite entendidos. Cierre de autor, sin alarma ni predicción de cortes.

## Correlación: puerta de control

La serie CELEC de cota, caudal entrante y energía de Mazar no equivale a horas de corte ni energía no suministrada nacional. No dibujar una curva de apagones a partir de noticias, fallos/mantenimiento o fechas sueltas. Antes de calcular coeficientes, disponer de registros comparables en frecuencia, ámbito y periodo, documentar vacíos, separar épocas y revisar tendencias/autocorrelación. No mezclar meses discontinuos como secuencia diaria continua. Hasta entonces, usar el apagón como pregunta, no como una conclusión demostrada.

## Estado científico de los mapas

Se descargaron recortes de B03/B08/SCL de cuatro fechas, dos zonas. La primera colección legacy produjo una incoherencia entre metadatos y valores esperados; los resultados `ndwi/` y `ndwi-receipt.json` NO deben publicarse ni usarse como evidencia.

El ejecutor se cambió explícitamente a `sentinel-2-c1-l2a`, con nuevos recortes y procedencia en `spectral-c1-crops/`, `ndwi-c1/`, `ndwi-c1-receipt.json`. Aplicación de escala y offset explícita. Aparecen reflectancias negativas en parte del agua: se mantienen como inciertas para el candidato NDWI, sin recortar a cero ni rellenar. Los productos Sentinel-2 pueden codificar reflectancias negativas sobre superficies oscuras; su existencia NO demuestra por sí sola un error de calibración (SentiWiki, S2 Products). La exclusión de negativos es una regla conservadora de este análisis, no una máscara oficial de nubes. Reduce la cobertura y no permite todavía una superficie total confiable. El mapa SCL es una capa DIFERENTE, orientativa, no un reemplazo silencioso ni una validación del NDWI.

## Fuentes técnicas consultadas

- ESA, Sentinel-1/2 y sus sensores: https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Space_Component
- Copernicus, productos y negativos sobre superficies oscuras: https://sentiwiki.copernicus.eu/web/s2-products
- ESA, nubes y distinta naturaleza radar/óptica: https://philab.esa.int/usecases/seeing-through-clouds-challenge/
- Element84, colecciones y escala/offset: https://raw.githubusercontent.com/Element84/earth-search/main/docs/collections/sentinel-2-l2a.md
- Incidencia de usuario sobre metadatos legacy (no demuestra por sí sola el caso local): https://github.com/Element84/earth-search/issues/66
- CELEC, datos operativos: https://www.celec.gob.ec/celecsur/produccion-en-linea-detalle/
- DOE, mecanismo hidroeléctrico: https://www.energy.gov/cmei/water/how-hydropower-works

## Próximas entregas, sin confundirlas con trabajo terminado

Actualización 20/10/2026: los puntos 4 y 5 tienen ahora montaje para revisión en `videos/mazar-agua-y-apagones/`: 172 segundos, seis escenas, identidad crema/jade, Lora/Atkinson, dos secuencias ópticas, esquemas de sensores e hidroeléctrica y series CELEC. README, FUENTES y NARRACION de esa carpeta son el estado vigente del video. La locución, aprobación y render final siguen pendientes. El intento AWEI tampoco supera el control de calidad; no se publicó una superficie. Los puntos 1–3 no deben interpretarse como completados.

1. Verificar calibración y negativos con producto original y bandas alternativas; sensibilidad del umbral y control independiente de orillas. No convertir el cambio de NDWI en cambio de área sin soporte común.
2. Sustituir la capa orientativa por delimitación revisada; si no es defendible, limitar el video a cambios de nivel medidos y explicar la incertidumbre satelital.
3. Obtener y contrastar serie eléctrica/CENACE para decidir si hay un segmento de comparación temporal o solo contexto del mecanismo.
4. Crear composición HyperFrames con BRIEF/STORYBOARD y diseño heredado; animación conceptual rotulada para sensores y turbina. No duplicar voces ni inventar narración de Henry.
5. Revisar fotogramas, rótulos, unidades, fuentes y animación; entregar previsualización editable antes del render final y de publicar.
