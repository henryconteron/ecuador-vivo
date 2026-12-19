# Selección de zona y ejecución espacial local

Implementación de 19/10/2026. Es un experimento, no un pronóstico validado.

## Uso

Abrir http://127.0.0.1:8543/incendios.html y activar la exploración conectada.
En Escenario → Simular otra zona de Quito:

1. Elegir un lado de 1,8, 2,4 o 3,6 km.
2. Pulsar «Elegir zona en el mapa» y hacer clic en el centro deseado.
   Alternativa accesible: introducir longitud, latitud y pulsar «Ver límites».
3. Pulsar «Colocar ignición en el mapa» y marcar un punto interior; también
   admite coordenadas. El inicio debe quedar a más de 150 m de los bordes.
4. Elegir duración entera de 5–60 min y viento constante supuesto de 0–8 m/s,
   con procedencia meteorológica desde el norte verdadero (270°: desde oeste).
5. «Calcular con ForeFire». El mapa sigue disponible durante el proceso.
6. Al terminar se acerca al contorno final. Reproducir, pausar o recorrer los
   estados nativos con el deslizador; exportar GeoJSON temporal y parámetros
   mediante «Exportar resultado y parámetros».

Se solicitan estados cada cinco minutos y siempre se incluye el instante final,
aunque la duración no sea múltiplo de cinco. El tiempo nativo puede diferir del
solicitado y se muestra explícitamente, sin interpolación.

## Datos, supuestos y alcance

- Área piloto por presupuesto y CRS: lon −78,65…−78,30, lat −0,45…−0,03.
  No cubre todo el DMQ ni es una delimitación administrativa. Continúa siendo
  UTM17S, exclusivamente al sur del ecuador; no se etiqueta una zona del norte
  con un CRS fuera de su área de uso.
- Copernicus GLO-30, distribución pública AWS 2021: DSM que incluye superficie
  de vegetación e infraestructura, no terreno desnudo ni relieve del día actual.
  Lectura acotada de COG, remuestreo bilineal a una grilla UTM17S de 30 m;
  registro de URL, ventana original, CRS, transformación, fecha y hash. Rechazo
  de NoData, sin rellenarlo como altitud cero. No se aplica transformación vertical.
- ForeFire 2.5.0 / RothermelAndrews2018, reutilizando el mismo adaptador espacial
  de los escenarios anteriores. Verificación exacta del array de altitud cargado
  en el motor y conservación de sus estados crudos y tiempos nativos.
- SH1 en toda la grilla y humedad del combustible 6%: HIPÓTESIS; no cartografía
  observada. No hay tratamiento urbano real, extinción, barreras verificadas ni
  humedad deducida de la humedad relativa del aire.
- Viento introducido por el usuario: efectivo, constante, no medido ni asociado
  a una fecha. Su dirección verdadera se rota a ejes UTM preservando velocidad.
  No es el reanálisis ERA5 de los tres casos guardados ni una previsión.
- Se rechaza el caso completo si un frente alcanza el margen interior de 15 m.
  No se muestran como válidos contornos cortados por el dominio. Ampliar zona
  o reducir duración/viento es la acción de recuperación.
- Resultado: líneas de frente calculadas; NO área quemada observada, perímetro
  histórico validado, probabilidad, ruta segura o recomendación de emergencia.

## Ejecución y seguridad

Servidor exclusivamente loopback. POST requiere Host/Origin exactos y JSON
≤4096 bytes. Validación de tipos, valores finitos, coordenadas, duración, viento,
grilla e ignición. Una tarea por vez, compartiendo bloqueo con el ensayo uniforme.
No admite URLs, rutas, combustibles arbitrarios ni comandos enviados por usuario.
Identificador UUID hexadecimal; subprocesos con ejecutables y argumentos fijos,
sin shell. WSL Ubuntu ejecuta ForeFire en proceso aislado con timeout nativo de
180 s y kill de respaldo; trabajador Windows limitado a 270 s. No hay servicio
Linux permanente ni instalación adicional.

Cada ejecución crea _local/fire-jobs/<id>/ con request.json, terrain.json,
plan.json, case.json, viewer.json, status.json y registros. No sobrescribe casos
anteriores. La interfaz mantiene el último resultado durante la sesión; exportar
antes de recargar para conservar una copia accesible. Los originales quedan
en disco. No se publican automáticamente ni se envían solicitudes institucionales.

El lanzador tools/fire/start-lab.ps1 conserva la verificación del motor uniforme
con su runtime aislado, y usa el Python geográfico de Studio para el servidor.
No iniciar un segundo servidor sobre el mismo puerto.

## Verificación ejecutada

Prueba completa por coordenadas cerca del Ilaló: centro −78,43/−0,26, lado2400m,
10 min, viento supuesto1m/s desde270°. Grilla80×80, alturas2389,812…3185,750m,
estados nativos0/303/603s frente a solicitudes0/300/600s,5/15/19 nodos.
Array de altitud verificado exactamente. Resultado y datos conservados en
_local/fire-jobs/467ec5728e094630bf7e19b3df9d7269/.

Segunda prueba desde clics del mapa: zona e ignición distintas,30min,7estados,
final nativo1800s. Se comprobó en navegador el bloqueo de controles durante
ejecución, resultado, acercamiento automático y reproducción/pausa.

Pruebas de software: validación de zonas, margen de ignición, grilla/coordenadas,
rutas fijas, rechazo de entradas no acotadas, duración final no múltiplo de5min,
contrato de resultados no operacionales y conservación de tiempos nativos.
No son validación empírica de propagación de un incendio.

## Referencias

- [Copernicus DEM público: producto, acceso y términos](https://registry.opendata.aws/copernicus-dem/).
- [ForeFire: dominio, ignición y avance temporal](https://forefire.readthedocs.io/en/latest/reference/commands.html).
