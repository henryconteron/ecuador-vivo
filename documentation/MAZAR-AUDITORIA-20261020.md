# Revisión antes de producir el video

## Verificado

- Figma responde a la cuenta del usuario: plan Starter, asiento View, Code Layers desactivado. No se ejecutaron escrituras, publicaciones ni generación pagada; no existe todavía diseño Mazar confirmado en Figma.
- Cinco pruebas unitarias de datos Mazar pasan. Prueba del visor ampliada para mapa SCL, rutas, controles, nivel diario, aviso de nubes y ayudas. Se reprodujo y corrigió que la etiqueta de orientación fotográfica reapareciera sobre el mapa clasificado.
- 24 hashes de recortes espectrales Collection 1 coinciden con sus recibos. Las ocho máscaras candidatas comparten CRS UTM17S, transform y dimensiones de su encuadre. Codificación 0/1/255 mantiene desconocido separado de no-agua.
- Diseño de video definido en MAZAR-GUION-Y-DIRECCION.md: Barlow Condensed, fondo tinta, menta/azul, créditos de Henry. No usar el aspecto crema del visor como diseño final del video.

## Corrección científica incorporada

Las reflectancias negativas pueden existir en productos Sentinel-2 sobre superficies oscuras; no prueban por sí solas una calibración incorrecta. Se documentó que excluirlas es una regla conservadora de este procesamiento y que la consiguiente cobertura incompleta NO representa terreno seco. Fuente oficial: https://sentiwiki.copernicus.eu/web/s2-products .

La discrepancia legacy/C1 se conserva como incidencia pendiente, no como error demostrado del proveedor. Los productos legacy exploratorios no se sirven como resultado.

## Pendiente antes de presentar resultados finales

- Las capas NDWI y SCL siguen sin validación local. El azul SCL no es la máscara NDWI. No publicar área, porcentaje de reducción, volumen o límites completos con esos productos.
- No confundir fechas de satélite con fecha de mínimos/máximos CELEC. El fondo 13/08/2026 no representa octubre. No convertir los meses discontinuos de 2024 en una curva continua.
- Falta serie eléctrica/nacional comparable para correlación con apagones. Caudal entrante no equivale a caudal turbinado; cota no equivale a profundidad ni salto neto; MWh no es MW.
- Falta composición HyperFrames: no se ha renderizado ni importado un video Mazar a Studio. Guion de trabajo no equivale a video terminado.
- Figma conectado no garantiza edición de un archivo concreto. No se debe prometer Code Layers con el acceso actual.
- Pruebas de DOM simulado no verifican diseño en un navegador real. Mantener esta limitación hasta conseguir inspección visual del visor.

## Próxima acción recomendada

Resolver o acotar la delimitación, usando soporte común y revisión de sombras; si no resulta defendible, hacer el video sobre niveles CELEC medidos y explicar con transparencia qué sí y qué no permite ver cada sensor. Usar los apagones como pregunta de investigación, no como una correlación ya calculada.
