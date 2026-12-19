# SIG y Studio en pausa

Decisión del 23 de octubre de 2026: concentrar el trabajo en la web y el
contenido científico de Ecuador Vivo. Se pausa el editor propio que reúne
Inicio, SIG, Studio y Recursos. No se retiran los proyectos de video editables
de HyperFrames y Remotion.

## Qué se conserva

- Todo el código de `production/video_studio/`, las compilaciones incluidas,
  fuentes geográficas, fuentes tipográficas, requisitos y archivos de bloqueo.
  La base publicada estaba sincronizada con `main`, commit
  `0abb87d8494a1660ebda4831883e7574cf4736e5`.
- La web, sus datos y el panel privado `production/site_admin/`.
- `videos/`, con sus MP4, guiones, imágenes, datos, audio y proyectos de
  HyperFrames/Remotion, incluidas las instalaciones activas de esos motores.
- Los datos científicos de Mazar, parcelas, casos publicados y los demás
  insumos propios del contenido que no pertenecen a los proyectos descartados.
- `_local/video-studio/.venv/`: unos 45 MiB de Python compartido con el panel
  web y las herramientas de parcelas/incendios. Su nombre histórico no implica
  que el editor siga activo. No se desinstalan paquetes del Python del sistema.

## Qué se descarta

El usuario autorizó expresamente borrar los mapas y proyectos guardados del
editor, **sin crear un nuevo respaldo de ellos**. Se retiran de
`_local/video-studio/`: proyectos, medios importados, descargas, trabajos,
previsualizaciones, cachés, preparaciones SIG/temporales, recursos 3D y pilotos
del editor. También se quita su instalación portátil de Blender.

Se retiran las dependencias instaladas de los tres motores exclusivos del
editor y el entorno opcional de Manim. Sus requisitos y lockfiles se conservan
para reinstalación; no son los motores usados por los videos actuales.

Se descartan las descargas de demostración de `_local/climate-studio/`, incluida
la colección diaria CHIRPS 2024 del comparador. Son insumos del flujo legado
de lluvia/editor, no las series independientes de Mazar ni las de la colección
de ciencia. Si se quisiera repetir ese ensayo antiguo, sus descargadores en
`production/monitor/` tendrían que volver a obtener los datos; su disponibilidad
remota futura no se garantiza.

**Reinstalar el código no recupera los proyectos locales borrados.** Los
archivos históricos archivados en una operación anterior no se presentan como
un respaldo íntegro de estos proyectos actuales.

## Estado del arranque

El servidor local del editor en el puerto 8534 se detiene. El marcador
`_local/video-studio/PAUSADO.json` hace que el lanzador informe la pausa antes
de consultar el servidor, instalar paquetes o abrir el navegador. No afecta
al panel web ni a los editores de video independientes.

Las tres pruebas de `tests/test-studio-pause.ps1` verifican bloqueo sin efectos
secundarios, reanudación explícita y funcionamiento normal sin marcador.

## Retomar solo si se decide hacerlo

Desde la raíz del proyecto, en PowerShell:

```powershell
& './production/video_studio/launch.ps1' -Resume
```

Esto retira el marcador y vuelve al arranque normal, con proyectos nuevos.
Las compilaciones del SIG y Recursos siguen incluidas, por lo que no hace
falta reinstalar Node para abrirlas. Si se necesita recompilar esos motores,
ejecutar `npm ci --ignore-scripts` dentro de cada carpeta correspondiente,
revisar los scripts necesarios y seguir su README. Blender se puede reinstalar
con `production/video_studio/install_blender.ps1`; Manim, con el archivo
`production/video_studio/resource_engines/requirements-manim.txt` en un entorno
aislado. No es necesario reinstalarlos para editar los videos actuales.

## Registro

`_local/maintenance/pausa-sig-studio-20261023/` conserva el alcance, conteos,
huellas de los archivos protegidos, retirada y comprobación posterior. Estos
inventarios son metadatos de auditoría, **no copias de los proyectos borrados**.
No se ha publicado una nueva versión de la web ni se han mezclado otros cambios
locales con GitHub durante esta pausa.

## Retirada verificada

Se retiraron **61.043 archivos** en 27 objetivos exactos:
**4.511.170.835 bytes lógicos**, aproximadamente **4,51 GB / 4,201 GiB**.
No se creó otra copia de los proyectos descartados. La ocupación física
puede diferir por OneDrive y el sistema de archivos.

La comprobación posterior confirmó sin cambios los SHA-256 de **10.365
archivos protegidos** antes de actualizar estos índices y el README del editor.
Las instalaciones de Remotion/HyperFrames, videos, fuentes geográficas y Python
compartido quedaron fuera del alcance destructivo.

Pasaron la suite JavaScript de la web (40 archivos, 34 puntos de entrada),
22 pruebas del panel web, 15 de extractivas y 13 del adaptador Remotion de Mazar.
El lanzador pasó tres pruebas de pausa/reanudación y, en la instalación real,
mostró el aviso sin abrir el puerto 8534. Los imports JavaScript locales pasaron.
Son pruebas técnicas, no una nueva revisión científica ni una prueba de audiencia.
