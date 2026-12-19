# Consolidación del 23 de octubre de 2026

## Carpeta de trabajo

`C:/Users/JHONY CONTERON/OneDrive/Documentos/GitHub/fallas-ecuador`

Se conserva la instalación actual de web, Inicio, SIG, Studio, Recursos,
editor de video, proyectos guardados y composiciones. Los lanzadores se
documentan en `VERSION-ACTUAL.md`; el inventario editorial está en
`../videos/README.md`. La limpieza no publica la web ni aprueba videos.

La última entrega de cinco videos de ciencia se trasladó desde la carpeta
externa de Codex a `videos/ciencia-humor-ecuador/`. Se compararon antes y
después los SHA-256 de sus 486 archivos, incluidos los cinco MP4 finales.
Las 39 referencias locales de reproducción de sus cinco HyperFrames existen.
Sus notas conservan las rutas históricas solo como procedencia, no como
dependencias de ejecución. El entorno Remotion es reinstalable con `npm ci`,
según `editable/LEEME.md`; no se copia su antigua instalación de dependencias.

## Criterio de retirada

- Se conserva la composición actual **de cada tema**: los episodios y el
  montaje completo de El Niño son piezas distintas.
- Se retiran copias de la web anterior, respaldos locales repetidos,
  autoguardados `.previous.json` con su documento actual presente, capturas
  intermedias sustituidas y tomas de prueba inequívocamente reemplazadas.
- Las miniaturas, formas de onda y bytecode se regeneran; no son originales.
- No se borra una carpeta solo por llamarse `v2`, `v6` o similar. Algunas
  contienen módulos o datos importados por los renderizadores actuales.
- No se vacían `.git` ni `.hyperframes` completos. El historial de código,
  el estado de edición y las últimas comprobaciones permanecen.
- Se conservan datos científicos, medios, modelos y herramientas activos.
  Reducirlos a ciegas impediría reproducir los resultados o abrir los editores.

## Respaldo y recuperación

[Archivo de revisiones anteriores en GitHub](https://github.com/henryconteron/ecuador-vivo/releases/tag/untagged-517af81fdca4665532f8)

Es un **borrador**, accesible al propietario autenticado. No se publica como
release ni se incorporan videos al historial de `main`. Los ZIP contienen
`ARCHIVE-MANIFEST.json`, rutas originales y SHA-256. Para recuperar, descargar
el ZIP, comprobar su hash y extraer **en otra carpeta**. No sobrescribir la
instalación actual. Las credenciales no se guardan en los informes ni en Git.

El registro local está en `_local/maintenance/consolidacion-20261023/`:

- `plan.json` y `external-plan.json`: alcance exacto de archivos retirables.
- `packages.json`: contenido y SHA-256 de cada ZIP.
- `remote-verified.json`: identificación y prueba de cada respaldo remoto.
- `portable-after.json`: integridad de los cinco videos y fuentes integrados.
- `verification.json` y `external-verification.json`: cierre de cada limpieza,
  una vez completada. Su ausencia significa que esa fase no está cerrada.

Los dos ZIP del proyecto se recuperaron completos y su SHA-256 coincide.
Para los ZIP de la colección externa se usa el SHA-256 del objeto completo
calculado por GitHub, además de los hashes locales de las entradas del ZIP y
la recuperación byte a byte de sus primeros y últimos 256 KiB. Esta última
prueba es parcial: no se presenta como una segunda descarga completa.

## Comprobaciones y límites

Las verificaciones de conservación son previas y posteriores a la retirada.
Los datos exactos de archivos y espacio liberado constan en los recibos de
limpieza. Las actualizaciones de los índices protegidos se editan después
de cerrar la verificación; no alteran la evidencia ni las composiciones.

La comprobación técnica no sustituye la revisión científica, visual y de
audio previa a publicar. En particular, las cinco historias extractivas
siguen con narración parcial: no se anuncian cinco MP4 finales inexistentes.
Los MP4 terminados de la colección de ciencia son otra colección distinta.

No se mezclan ni se publican los cambios locales pendientes del laboratorio
de incendios y Mazar. Se conservan sin sobrescribirlos.

## Cierre comprobado

Ambas limpiezas están cerradas y verificadas. `FINAL.json` registra:

- 6.304 archivos anteriores/cachés retirados del proyecto: 853.700.891 bytes.
- 17.699 archivos antiguos externos retirados: 2.467.457.165 bytes.
- Caché compartida regenerable de HyperFrames: 1.606.221.905 bytes.
- ZIP duplicado del estudio climático, comprobado contra sus archivos
  conservados: 16.700.016 bytes.
- Total lógico retirado: **4.944.079.977 bytes**, unos **4,94 GB / 4,605 GiB**.
  La ocupación física depende del sistema de archivos y OneDrive.

Los cinco ZIP de transferencia (2.101.703.902 bytes creados durante esta
operación) también se retiraron tras verificar el respaldo remoto. No se
suman otra vez al ahorro, pues no existían antes de la consolidación.

Se conservaron sin cambios 11.634 archivos protegidos, los 486 de la entrega
final integrada y 90 de estudios/referencias; después se actualizaron los
índices y el README de Mazar, sin editar composiciones ni datos científicos.
El inventario posterior cuenta 107.711 archivos y 11,520 GiB lógicos,
excluyendo este registro de mantenimiento y sin seguir enlaces simbólicos.
Lo que sigue pesando incluye entornos instalados, datos y herramientas
activos, además de `.git`; no son instalaciones antiguas para borrar.

Pasaron 34 pruebas de Inicio/recuperación/Recursos/SIG, 15 de las historias
extractivas y 13 del adaptador Remotion de Mazar: **62 pruebas**. La aplicación
respondió HTTP 200 después de la limpieza; los imports locales y `git diff
--check` pasaron. El catálogo conserva cuatro advertencias científicas
preexistentes y documentadas, no errores nuevos atribuidos a esta limpieza.
