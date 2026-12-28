# Registro de cambios

Todos los cambios reseñables de la plataforma se anotan aquí.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y el versionado es
[semántico](https://semver.org/lang/es/). Cada componente lleva además su propia versión en su
manifiesto (`pyproject.toml`, `composer.json`); la versión de esta página es la del conjunto.

## [Sin publicar]

### Añadido

- **Número de serie de los LIDAR en sus entidades.** Los sensores mandan su número de serie en
  la URL del webhook (`/api/v1/ote/L20?SN=T9ARYZ014424EZF`). fiware-manager lo guarda en
  `ote/devices/<sensor>.json` y `predictions` lo publica como `serialNumberHW` en
  `CrowdFlowLidarDevice` y `CrowdFlowLidarObserved`. El prefijo se configura con
  `OTE_DEVICES_PREFIX`, igual en los dos componentes. Un sensor que no lo manda publica como
  antes.
- **Aforo máximo de una zona editable desde su ficha.** La ficha de una zona (la combinada y su
  gemela del LIDAR) tiene el botón «Aforo máximo», para quien puede modificarla: se escribe en
  personas, se guarda como su propiedad `maxCapacity` y se puede quitar. Es el aforo con el que el
  mapa de calor de zonas calcula qué parte está ocupada; sin él la zona no se colorea, y el aviso
  del panel explica dónde ponerlo. La API comprueba que sea un número no negativo. La Ayuda lo
  explica en Entidades y en dos preguntas frecuentes (cómo cambiarlo y por qué una zona no se
  colorea), y la descripción del mapa de calor de zonas ya no habla de tramos ni de gris.
- **Las horas anómalas también en los gráficos propios, y explicadas en la Ayuda.** Un gráfico de
  líneas de un panel propio que muestra la ocupación de una zona marca sus horas anómalas igual
  que la analítica de zona LIDAR: puntos de la serie «Anomalía» sobre la línea, con la misma
  ventana y el mismo intervalo que ella; un intervalo agregado (un día) sale marcado si lo está
  alguna de sus horas. Si la zona no publica la detección o la consulta falla, el gráfico se pinta
  como antes. La Ayuda tiene una sección «Anomalías» que explica cómo se decide, con cuatro
  ejemplos, y una pregunta frecuente para cuando no se ve ninguna.
- **Auto-refresco opcional en los paneles.** La barra de cada panel tiene un interruptor
  «Auto-refresco». Activado, el panel vuelve a pedir los datos solo cada minuto, sin recargar la
  página ni perder el rango, la medida ni los filtros. Arranca desactivado y se puede volver a
  desactivar en cualquier momento, de modo que el contenido nunca se actualiza solo sin que el
  usuario lo pida y siempre se puede parar (WCAG 2.2.2). No refresca con la pestaña en segundo
  plano ni mientras una carga está en curso. La elección se recuerda en cada dispositivo y es común
  a todos los paneles. Está en todos los dashboards: los de aforo (ocupación, clasificación, mapa de
  calor y tránsitos), los de zona LIDAR (mapa de calor, predicción y analítica) y los que crea el
  usuario con sus propios paneles.
- **Ampliar cualquier gráfico de un panel a pantalla completa.** Cada gráfico de los paneles
  propios y de las plantillas, y los mapas de las plantillas, tienen un botón para verlo a casi toda
  la pantalla y otro para volver; Escape también cierra. La gráfica o el mapa crecen en alto sin
  recargarse y conservan lo elegido (zona, hora de la barra, zoom), así que da igual el tamaño que
  tengan en el panel. Mientras está ampliado, el foco del teclado no sale de él y al cerrar vuelve
  al botón.
- **Las zonas pueden publicar su contorno.** `zones.json` admite en cada zona un campo opcional
  `polygon`, con los vértices `[lat, lon]` del área. Si lo tiene, la fusión y la ETL de los LIDAR
  publican como `location` de la zona un `Polygon` de GeoJSON, con el anillo cerrado; si no, el
  punto de `location`, como hasta ahora. `location` se sigue leyendo para lo demás. Un contorno
  mal formado se descarta con un aviso y la zona sigue con su punto. La ficha de una entidad
  dibuja el área cuando su ubicación es un contorno, y el mapa general la dibuja bajo su marcador.
- **Nueva plantilla «Zona · Mapa de coropletas».** Pinta como un mapa de calor el porcentaje del
  aforo que está ocupado en cada zona de afluencia, según la cifra de la zona que combina sus
  LIDAR y sus sensores WiFi/BLE. El color es continuo, de verde (vacía) a rojo oscuro (llena),
  con el amarillo en el 50 %. Las zonas se pintan sin líneas de contorno, con las esquinas
  redondeadas y el borde difuminado hacia dentro y hacia fuera, solo al dibujarlas. El aforo
  máximo se toma de la zona o, si no lo trae, de su gemela con la analítica del LIDAR
  (`maxCapacity`); sin ninguno, la zona no se colorea. Encima se sitúan los dispositivos de cada
  zona (los que declara la fusión en `lidarSerial` y `smartspotSerial`), con una tabla que los
  lista por zona; se pueden ocultar, y el navegador lo recuerda. Muestra la ocupación de ahora y,
  con una barra que se puede reproducir y pausar, la de cada hora o cada día del rango elegido:
  por horas hasta un mes de rango, y por defecto por horas hasta una semana y por días a partir de
  ahí. Junto a la barra se ven el principio y el fin del rango, el momento que se muestra y qué es
  exactamente el valor: la media de las lecturas de esa hora o ese día, con su intervalo, o la
  última lectura de cada zona, sin promediar. Arriba resume la ocupación conjunta, cuántas zonas
  están al 80 % o más, la más llena y la seleccionada. Solo se pintan las zonas cuya ubicación es
  su contorno (un polígono); las que solo tienen un punto lo avisan y siguen, con su ocupación,
  en la lista de debajo del mapa, que es también la forma de elegir zona con el teclado. La zona
  elegida se marca con una línea fina y discontinua. El mapa es apaisado y cabe en la pantalla; el
  doble clic en una zona, o elegirla en la lista, la encuadra, y la rueda del ratón y los botones
  acercan con pasos más cortos que en el resto de mapas.
- **Detección de anomalías en la ocupación de las zonas.** El módulo de anomalías existía pero no
  estaba enganchado a nada: nadie le daba datos, no se ejecutaba y su resultado no llegaba a la
  plataforma. Ahora un CronJob diario (`anomalies`) lee la ocupación por hora de cada zona en los
  últimos días ya cerrados, la puntúa con un modelo que aprende lo habitual a cada hora y día de la
  semana, sin umbrales fijos, y publica `isOutlier` (0/1) en la propia zona. El modelo es uno para
  todas las zonas: lo habitual se aprende de todas juntas. En la analítica de zona LIDAR, la
  evolución de la ocupación marca las horas anómalas como puntos, y la medida «Hora anómala» se
  explica en la ficha de la zona. Necesita `ANOMALY_STATE_HMAC_KEY` en el despliegue: sin ella el
  CronJob termina con error y no publica nada.
- **Descargar en CSV los datos de cada gráfico.** Junto a «Ver los datos en una tabla», cada
  gráfico de los paneles y las plantillas, y el histórico de una medida, ofrece «Descargar CSV»
  con los mismos datos que dibuja, todas las filas aunque la tabla en pantalla se recorte. El
  fichero abre bien en una hoja de cálculo en castellano: columnas separadas por punto y coma,
  coma decimal, fechas `2026-11-17 13:00` en la zona del panel, que se indica en la cabecera, y
  tildes correctas. En rangos largos los valores son los agregados que pinta el gráfico (medias
  por hora o por día), no las lecturas una a una.
- **Descargar el manual de la plataforma desde la ayuda.** La página «Ayuda» tiene arriba el
  botón «Descargar manual (PDF)». El backend lo sirve desde el almacenamiento de objetos, en
  `documentation/manual-plataforma.pdf`, sin necesidad de sesión. Mientras nadie lo haya subido,
  el botón avisa de que el manual todavía no está disponible. Cómo subirlo está en
  `deploy/docs/06-post-install.md`.
- **Las medidas se muestran en castellano y explican qué miden.** En «Medidas actuales» de cada
  entidad, el nombre sale traducido y lleva un icono de información. Al pasar el ratón por él, o al
  llegar con el teclado, explica qué es la medida, también las que se explican solas, como la
  latitud, y cómo se calcula cuando hay un cálculo detrás (la ocupación de la zona, las
  permanencias del LIDAR, los visitantes únicos y su periodo…). Las descripciones de
  las medidas que se confundían entre sí dicen en qué se diferencian. El identificador de la
  variable sigue en el histórico. Los mismos nombres salen en los dashboards, en el alta de
  gráficos y en las alarmas. Cubre las medidas de afluencia, la zona fusionada, la previsión, los
  LIDAR y los Smart Spot, también cuando llegan con su nombre en bruto (`r_cfo_countm`). Los
  cálculos están comprobados en el código que publica cada dato; las variables sin productor en el
  repositorio solo se describen por lo que dice su nombre. Los textos evitan siglas y nombres
  técnicos: están escritos para quien no es técnico.
- **Los modelos de datos de afluencia tienen nombre en castellano y dicen de dónde salen sus
  datos.** El listado de entidades, su ficha, sus filtros y el mapa dicen «Zona de afluencia
  (combinada)», «Zona de afluencia (solo LIDAR)», «Previsión de afluencia», «Visitas y recorridos»,
  «Conteos WiFi/BLE (por sensor)», «Detecciones WiFi/BLE (por sensor)», «Conteos por
  LIDAR (por sensor)» y «Estado de los LIDAR» en lugar del nombre técnico. Cada uno explica qué es
  y cómo se obtiene: a la vista en la ficha, y con un icono de información en el listado y el
  mapa, que también se abre con el teclado y da el nombre técnico. Queda claro, por ejemplo, que
  hay una sola zona combinada por zona, tenga LIDAR, sensores WiFi/BLE o los dos, y que
  la de solo LIDAR es otra entidad. Los textos están escritos para quien no es técnico. Los
  modelos que no son de afluencia conservan su nombre. Las ayudas que mandaban buscar las
  entidades terminadas en `_CFE` o `_CFO` dicen además cómo se llaman ahora en el listado.
- **Los valores fijos de la zona fusionada se leen en castellano.** Los sensores de la zona salen
  como «LIDAR y WiFi/BLE», «Solo LIDAR» o «Solo WiFi/BLE», y la fiabilidad de la cifra
  como «Contada por LIDAR», «Estimada con WiFi/BLE» o «Estimada con WiFi/BLE, sin
  ajustar». Antes se
  mostraban los valores internos (`lidar_only`, `measured`…) y el indicador de fiabilidad no los
  reconocía.
- **Rango de fechas personalizado en los dashboards.** Además de los rangos relativos, el selector
  ofrece «Personalizado»: se eligen el día de inicio y el de fin (ambos completos, en la zona
  horaria del dashboard) y se muestran esos datos. Está en los dashboards, en todas las plantillas
  y en el histórico de una medida. El rango puede ser de hasta 366 días; si las fechas van al
  revés o pasan de ese límite, se avisa y no se piden datos.
- **Más rangos de fechas en los dashboards.** El selector suma «Última hora», «Últimas 6 h»,
  «Últimas 12 h» y «Últimos 15 días» a los que ya había. Un rango desconocido usa ahora el de
  por defecto (24 h) en lugar del primero de la lista.
- **Registrar los eventos de verdad desde el panel de predicción.** Debajo del simulador, «Registro
  de eventos» lista los de la zona (días, tipo, horas, zonas y notas) y deja registrar uno nuevo o
  borrarlo; en el propio simulador, «Registrar» convierte un evento simulado en registrado, con sus
  días y sus horas. El backend (`/prediction-events`) lee y escribe el mismo CSV que usa el
  componente de predicción, en la misma clave del bucket, y lo protegen dos permisos nuevos:
  `prediction_events.read`, que también tiene quien consulta la organización, y
  `prediction_events.update`, de los administradores. Lo registrado se suma al simulador al momento;
  el modelo deja fuera sus días desde su siguiente ejecución diaria y, si alguno ya lo había
  aprendido (hoy o antes), esa ejecución lo reentrena entero. El registro está siempre a la vista,
  también cuando la zona no tiene previsión. OpenAPI y Postman incluyen las rutas nuevas.
- **El simulador de escenarios admite eventos de varios días y dice la zona.** Un evento se puede
  repetir hasta 7 días seguidos a la misma hora local (una semana de mercado) y dura hasta 24 horas
  al día. El título lleva el nombre de la zona que se simula. Un evento registrado de varios días
  sale como un solo evento con sus días. El simulador abarca la semana: la previsión cubre el primer
  día y el resto se simula sobre lo habitual en la zona, la media medida de las últimas 4 semanas en
  ese día de la semana y esa hora, sin los días con evento registrado. La gráfica lo distingue con
  la línea «Habitual (sin previsión)».
- **El listado de entidades se ordena también por nombre y por último dato.** Las dos cabeceras se
  pulsan como las demás. El nombre se ordena como texto, sin distinguir mayúsculas ni acentos, y
  una entidad sin nombre propio va por el final de su identificador, que es lo que se ve; el último
  dato va por la medida más reciente de cada entidad. Las que no tienen ese dato van al final en
  los dos sentidos. El orden se calcula en el servidor sobre todas las entidades visibles, no solo
  sobre la página.
- **Las plantillas de tránsitos enseñan cuánto se tarda en cada recorrido, quién lo hace y hacia
  dónde va.** Un panel nuevo da la duración media y la máxima, en minutos, de los diez recorridos
  principales; la media pesa cada hora por sus tránsitos. La plantilla avanzada reparte además esos
  recorridos entre turistas, residentes y visitas de corta estancia. Los dos datos ya los publicaba
  la plataforma en cada par y ningún panel los leía. En el mapa, cada recorrido se dibuja en arco,
  así que la ida y la vuelta entre dos puntos ya no se pisan, con un trazo discontinuo que avanza
  hacia el destino; el movimiento se puede detener con un botón bajo el mapa y empieza detenido si
  el sistema pide reducir el movimiento. Al pulsar
  un punto, o al elegirlo en «Ver los recorridos de», el mapa deja solo sus recorridos y la tabla de
  al lado dice hacia dónde va la gente desde él y de dónde llega.
- **Editar y borrar alarmas, y configurar sus avisos por correo, desde la interfaz.** Hasta ahora
  una alarma solo se podía crear y consultar en pantalla; cambiarla, eliminarla o darle avisos
  requería la API. La ficha incorpora «Editar» y «Borrar» (con confirmación), el formulario permite
  modificar nombre, estado y condiciones, y tanto al crear como al editar se pueden añadir y quitar
  avisos por correo (destinatarios, asunto, mensaje y si avisan al dispararse o al resolverse). Los
  avisos de otros canales (Telegram, SMS…) y las restricciones horarias se conservan y se siguen
  configurando desde la API. El servidor ya lo admitía; faltaba la pantalla.
- **El simulador de eventos muestra los eventos registrados.** Los que la previsión de la zona
  publica en `registeredEvents` salen como «Registrado», sin poder quitarse, y se suman a la
  previsión normal junto a los que se simulen; «Limpiar» solo quita los simulados. Un evento de
  varios días se repite cada día, a sus horas (de 10:00 a 21:00 si el registro no las dice), y su
  tipo vale si es uno del simulador; si no, se toma por un mercado.
- **El buscador del mapa sugiere las entidades que coinciden.** Al escribir dos letras o más se
  despliega una lista con las primeras entidades con ubicación que coinciden en todo el mapa, no
  solo en el área visible, con su modelo de datos para distinguir las que se llaman igual. Al
  elegir una, el mapa va hasta ella, se acerca y abre su globo. El texto sigue filtrando el mapa
  como hasta ahora.
- **Simulador de escenarios con eventos en la plantilla de predicción de zona.** Debajo de la
  ocupación prevista se pueden añadir eventos (tipo, día y hora de inicio, duración, meteorología e
  intensidad) y ver la previsión con y sin ellos, el máximo resultante, las personas de más y las
  horas por encima del aforo. El modelo es aditivo y por horas: cada tipo de evento suma en su hora
  punta una parte del aforo de la zona, por la intensidad y por el efecto del tiempo, y la hora
  anterior y la posterior cuentan a medias. Las cifras son supuestos para comparar escenarios.
  Bajo el selector se dice hasta cuándo se puede simular; si la zona no tiene previsión ni datos
  habituales, el formulario se queda a la vista, desactivado, con el motivo y la última hora
  prevista.
- **Renombrar una entidad desde su ficha.** Quien tiene permiso para modificar la entidad ve el
  botón «Renombrar» junto al título; el nombre nuevo se guarda en el broker como la propiedad
  `name` y es el que muestra toda la plataforma. El identificador no cambia. El servidor ya
  admitía el cambio; faltaba la pantalla.
- **Conector de salida MQTT.** Envía los datos de la plataforma a un servidor MQTT externo y se
  gestiona desde la interfaz, en el bloque nuevo Integraciones → Conectores: alta y edición del
  servidor (TLS, CA propia, usuario y contraseña o certificado de cliente para TLS mutuo), formato
  del mensaje, topic y entidades asociadas; activar, desactivar y borrar; y registro de errores
  con el motivo que da el servidor. Además de los formatos por notificación (`normalized`,
  `key_value` y el original), tres formatos periódicos envían cada cierto tiempo la foto de lo
  asociado: aforos por zona, desplazamientos entre sensores con el porcentaje de cada flujo e
  inventario de dispositivos; con `{id}` en el topic, un mensaje por elemento a su propio
  subtopic. Solo publica en los servidores de `MQTT_ALLOWED_DESTINATIONS` y rechaza los que
  resuelven a una dirección interna, con MQTT 5 y QoS 1. Tras varios fallos seguidos el conector
  se desactiva solo. Dos migraciones nuevas en `mqtt_connector`; el detalle está en
  `queues-consumer/docs/out_connectors/mqtt.md`.

### Cambiado

- **Keycloak 26.8.4.** La imagen pasa de la 25.0.0 a la 26.8.4, que corrige las
  CVE-2026-127227 y CVE-2026-114461. Con ella:
  - Deja de activarse `token-exchange`, que nada usaba. **Al actualizar hay que quitar
    `KC_FEATURES` de los valores del entorno**: si sigue, Keycloak no arranca.
  - La API de administración exige el scope `kc-admin-api`. `deploy/kc-postinstall.sh` se lo
    asigna a `change-password-client`; en una instalación existente hay que asignárselo tras
    actualizar, o web-back recibe 401 al crear usuarios y al aplicar el segundo factor.
  - El tema de login usa la comprobación de sesión de la 26 y la pantalla de consentimiento
    sus campos nuevos. El botón de ver la contraseña funciona también al cambiarla.
  - Al actualizar, Keycloak migra su base de datos y no admite volver a la 25: hay que hacer
    una copia antes.

- **Con acceso de «Edición» se puede cambiar el nombre de las entidades y el aforo de las zonas.**
  Hasta ahora solo podía quien administra, aunque la ficha también enseñaba «Renombrar» a los
  editores y luego les negaba el permiso. Un permiso nuevo, `data_sources.entities.update_info`,
  incluido en el nivel «Edición», deja cambiar o quitar el nombre y el aforo máximo (`maxCapacity`)
  de las entidades de la organización y nada más: la ubicación y el resto de propiedades, o un
  cambio que las mezcle con el nombre, siguen siendo solo de quien administra. Los usuarios que ya
  tienen «Edición» lo reciben al desplegar, con la sincronización de permisos de las migraciones.
- **La clasificación de visitantes ya no carga la semana entera en memoria.** Los miércoles leía
  de la caché los 7 días de detecciones de golpe en `generic-consumer`, que no tiene límite de
  memoria y comparte nodo. Ahora lee hora a hora (`CROWD_CLASSIFICATION_BATCH_HOURS`), guarda solo
  la primera y la última detección de cada visitante y día, y clasifica con las mismas reglas: el
  resultado es el mismo. Con 3,4 millones de detecciones sintéticas, el pico de memoria baja de
  unos 990 MB a 220 MB.
- **`GET /V1/documentation` sustituye a `GET /V1/documentation/{lang}`.** El manual está en un
  solo idioma: el endpoint ya no recibe el idioma ni busca el primer fichero de
  `documentation/<idioma>/` (con `en` de respaldo), sino que sirve siempre
  `documentation/manual-plataforma.pdf`. OpenAPI y Postman están actualizados.
- **Los recorridos del mapa de tránsitos llevan el color de la marca.** Recorridos y puntos dejan
  la escala de ocupación, cuyo nivel más bajo apenas se veía sobre el mapa, y toman el color
  principal de la personalización de la organización, en una escala de menos a más volumen que
  sigue al tema claro u oscuro: morados con la marca por defecto, rojos con una marca roja. Cada
  paso cumple 3:1 frente al fondo, las marcas apagadas conservan su tono y los recorridos tienen
  como mínimo 2 px de grosor.
- **Prever es unas seis veces más rápido.** En cada hora de la predicción recursiva se calculaban
  los retardos y las medias móviles de todo el histórico, y solo se usaban los de la hora prevista;
  ahora solo se calculan esos, con el mismo resultado. En una prueba con 13 zonas y 35 días de
  histórico sintético, las 24 h de previsión pasan de 48 s a 8 s. Lo mismo vale para el backtest de
  cada reentrenamiento completo.
- **Un evento registrado con antelación ya no obliga a reentrenar el modelo entero.** Solo se
  reentrena de cero si el cambio del registro toca días que el modelo ya ha aprendido (un evento
  pasado o ya empezado), que es la única forma de desaprenderlos; si el evento es futuro, el
  arranque en caliente deja fuera sus días cuando llegan. El modelo guarda hasta qué día ha
  aprendido (`events_fingerprint_until`) y la huella del registro solo cuenta hasta ese día. Un
  modelo guardado antes de esto se compara con el registro entero, como hasta ahora.
- **El modelo de afluencia no aprende de los días con evento registrado.** Un mercado navideño o
  unas fiestas no son lo normal: sus días se quitan como filas de entrenamiento y, antes de
  calcular retardos y medias móviles, su ocupación se cambia por la mediana de la misma franja en
  las cuatro semanas anteriores sin evento, al entrenar y al predecir. Así la semana del mercado
  tampoco infla la previsión de la semana siguiente. Los eventos dejan de ser una característica
  del modelo (`event_magnitude`, y con ella `EVENT_MAGNITUDES`), lo que fuerza un reentrenamiento
  completo. El registro admite eventos de varios días (`end_date`) y sus horas (`start_hour`,
  `end_hour`), y cada entidad de previsión publica `registeredEvents` con los eventos de su zona en
  el horizonte.

### Corregido

- **Las zonas que solo tienen LIDAR vuelven a actualizar su aforo.** En el mapa de calor de
  zonas, una zona sin Smart Spot se quedaba en el primer valor que tuvo, normalmente cero. La
  fusión leía el aforo del LIDAR del broker, y allí solo llega la primera hora de cada zona: la
  importación de CSV con la que se publica solo escribe en el broker al crear la entidad. Ahora
  lo lee de la serie temporal, igual que los Smart Spot. Las zonas mixtas no lo notaban porque,
  sin lectura del LIDAR, usaban los Smart Spot.
- **Las coordenadas van con punto decimal.** En la columna «Coordenadas» de las tablas de los
  mapas, y en su descarga en CSV, la coma decimal se confundía con la coma que separa latitud y
  longitud («43,54503, -5,66262»). Ahora se escriben con punto («43.54503, -5.66262»), como las
  leen los mapas y los GPS. El resto de cifras del CSV sigue con coma decimal, para la hoja de
  cálculo en castellano.
- **El mapa del «Mapa de calor LIDAR» ocupa toda la tarjeta al ampliarla.** El recuadro ampliado
  crecía, pero el mapa se quedaba con su alto de antes en la parte de arriba: la biblioteca del
  mapa toma sus atributos al crearlo y no aplicaba el alto nuevo. Ahora el alto va en el
  contenedor y el mapa ocupa todo su espacio, y se recoloca cada vez que el contenedor cambia de
  tamaño, también al plegar el menú lateral. Al ampliar o reducir cualquier tarjeta, sus gráficas
  y mapas recalculan su tamaño en cuanto la tarjeta está colocada.
- **La clasificación de visitantes por horas vuelve a contar todas las detecciones.** La caché
  guarda cada hora lo que se notificó en ella, y cada detección conserva su propia hora, que puede
  ser de la hora anterior (una detección de las 10:59:58 notificada a las 11:00:00 está en el
  fichero de las 11). Al leer la semana hora a hora, cada hora solo se quedaba con las detecciones
  de esa hora y la anterior no lee ese fichero, así que nadie las contaba (con datos sintéticos,
  en el peor caso, un 5 % de los visitantes). Ahora cada hora lee sus ficheros y se queda con todo lo
  que es de la semana: el resultado vuelve a ser el mismo que leyendo la semana de golpe, con la
  misma memoria.
- **El mapa general ya no pierde las entidades cuya ubicación es un área.** El filtro por área
  visible del listado de entidades solo reconocía ubicaciones de tipo punto: una entidad con un
  polígono no aparecía nunca en el mapa. Ahora un polígono cuenta por su primer vértice.
- **La caché de crowd recoge las detecciones que llegan tarde y guarda todos sus campos.** Las filas
  que llegaban a Timescale después de cachear su hora (por ejemplo, tras un atasco de colas) no
  llegaban nunca a MinIO y se perdían de clasificación y visitantes únicos. Ahora cada ejecución
  vuelve a leer las horas cerradas de las últimas 24 (`DATA_CACHE_CROWD_LOOKBACK_HOURS`) y añade al
  CSV de cada hora las filas que no tenía; repetir una hora no duplica. Los CSV se escriben con las
  mismas columnas y tipos para los dos firmware del Smart Spot, incluido `r_cfe_fields` (en
  `fields`), y sin filas que no sean una detección. Un error del almacén que no sea «no existe» ya
  no sobrescribe ni borra nada. **Volver a una versión anterior al nuevo lector de la caché no es
  seguro**: no lee una ventana que mezcle ficheros de los dos formatos.
- **Las detecciones de un bloque con una sola detección ya no se pierden.** El Smart Spot manda el
  bloque de detecciones como lista o, si solo trae una, como un objeto; ese objeto se desmontaba en
  sus claves y la detección se perdía en visitas, flujos y la caché de crowd. Ahora se lee de las
  dos formas, también como texto JSON; un bloque vacío ya no deja una fila sin detección y una
  detección sin hora propia toma la de la notificación.
- **El lector de la caché de crowd ya no pierde filas al mezclar los dos formatos de columnas.** Los
  ficheros guardan las detecciones del bloque con nombres en minúscula y las del firmware antiguo en
  camelCase; al renombrar, un lote con las dos quedaba con columnas repetidas y clasificación y
  visitantes únicos se quedaban sin filas. Ahora se juntan en el nombre camelCase. Las horas con
  zona horaria también se leen: antes se descartaban.
- **Si el programador de tareas periódicas muere, el pod se reinicia.** Si celery beat terminaba,
  por ejemplo al perder su conexión tras un reinicio de PostgreSQL, se paraban todas las tareas
  periódicas (ETL de crowd, caché, alarmas de inactividad, conector MQTT) y el pod seguía `Running`
  sin que nadie se enterara. Ahora `main.py` vigila workers y beat y, si uno termina, sale para que
  Kubernetes reinicie el pod; la conexión del beat se comprueba antes de usarse. Al parar el pod,
  Celery termina las tareas en curso en lugar de morir a los 30 s, y cada arranque da a sus workers
  un nombre propio.
- **Una hora de visitas o flujos que falla ya no queda como hueco para siempre.** Cada ejecución
  de las ETL de crowd se apuntaba en `etl_executions` antes de lanzarse y no se actualizaba nunca:
  si fallaba o se cortaba (un reinicio del pod, una caída de RabbitMQ), esa hora contaba como hecha
  y no se volvía a calcular. Ahora cada ejecución guarda su estado (`started`, `success` o
  `failed`, con el motivo) y el disparo periódico de visitas y flujos vuelve a pedir las tres
  últimas horas: las que salieron bien se saltan y las demás se repiten. Repetir no duplica datos.
  En visitantes únicos y clasificación, una ventana fallida se relanza a mano sin `force`. La
  conexión a la base de datos ya no se queda ocupada durante toda la ETL. Lleva una migración:
  `etl_executions` gana `status`, `error` y `finished_at`.
- **`CROWD_UNIQUE_VISITORS_INTERVAL` ya se lee de su propia variable.** Leía la de clasificación.
  Sin efecto hoy: el despliegue no fija ninguna de las dos.
- **El selector «Categorías» de las plantillas de clasificación solo junta partes de un mismo
  total.** La plantilla suma las categorías y da el porcentaje de cada una, pero el selector
  ofrecía cualquier medida numérica: coordenadas, duraciones, la ocupación… Con la duración máxima
  y la mínima de la visita daba un «Total del periodo» en segundos y un reparto del 53 %. Ahora
  solo ofrece personas u objetos contados. Las partes de un mismo reparto se juntan: por tipo de
  visitante en los Smart Spot y en las entidades de visitas y recorridos, y por clase en los
  LIDAR. Los demás recuentos (los totales, como «Recuento», y las ventanas de tiempo, como los
  dispositivos detectados en el periodo corto, medio y largo) se eligen de uno en uno, porque
  juntos contarían a la misma gente dos veces. En cuanto se elige una categoría, quedan solo las
  que se pueden juntar con ella; para cambiar se vacía la selección. Duraciones, estadísticos,
  ocupación y coordenadas ya no se ofrecen. Lo que se detecta solo no cambia.
- **Un reinicio del servidor ya no borra tablas al arrancar el backend.** El script de arranque
  del despliegue (`migration.sh`) deshacía el último lote de migraciones cuando una fallaba. Tras
  un reinicio del nodo las migraciones corrían antes de que PostgreSQL aceptara conexiones, y la
  vuelta atrás borró `background_jobs_steps` de la base de tiempo real: desde entonces todas las
  importaciones de CSV, incluidas las que publica el componente de predicción, fallaban nada más
  empezar. Ahora espera a que cada base responda (hasta 5 minutos) y, si una migración falla, no
  deshace nada (cada una va en su propia transacción) y termina con error. Deja además de migrar
  la conexión `device_manager`, que la aplicación no usa.
- **Las previsiones ya no dicen «Último dato: dentro de 14 horas».** Una previsión publica horas
  futuras, y el listado y la ficha de entidades las mostraban en relativo como si fueran el último
  dato leído. Ahora dicen hasta cuándo llega la previsión («Previsión hasta el 06/11/2026 09:00»),
  y cada medida, para qué hora es («Previsión para el …»). Una entidad que no es una previsión
  con una marca futura (un reloj adelantado) muestra la fecha sin el relativo.
- **Las plantillas de aforo usan la entidad de eventos de cada sensor.** Las cuatro
  (monitorización, clasificación, clasificación avanzada y mapa de calor) solo ofrecían los conteos
  en bruto de los sensores (`…_CFO`); ahora ofrecen primero la entidad de eventos de la ETL
  (`…_CFE`), que cuenta a cada visitante una vez por intervalo, y dejan las previsiones al final
  del selector. Cada fila del selector dice además su espacio de datos, para distinguir dos
  entidades con el mismo nombre. Con esa entidad el aforo son las personas distintas del intervalo
  (`uniqueVisitors`) y no sus tránsitos (`count`), la clasificación reparte en turistas, residentes
  y visitantes de corta estancia, y el mapa la sitúa en la ubicación de su sensor, que esa entidad
  no publica. Los periodos de agregación (diario, quincenal, mensual) ya no se toman por
  categorías.
- **Las gráficas de una previsión muestran las horas futuras.** El histórico de una medida en la
  ficha de entidad y las gráficas de los cuadros de mando cortaban la ventana en «ahora», así que
  de una previsión solo se veían las horas ya pasadas. Para las entidades de previsión la ventana
  llega ahora hasta el horizonte que publica el componente de predicción (24 h), las gráficas de
  líneas marcan «Ahora» y el «Último» del histórico es el valor de la hora en curso. Los
  indicadores de último valor siguen mostrando la previsión de la hora en curso.
- **Los paneles de tránsitos muestran los recorridos entre sensores.** Ninguna combinación de
  entidades que ofrecía la interfaz daba datos: con los conteos de los sensores se componían pares
  con un nombre que la plataforma no publica; con sus eventos, los pares se pedían en el espacio de
  datos del sensor y no en el de los tránsitos; y con las entidades de tránsitos de cada sensor la
  plantilla las descartaba todas. Ahora cualquier entidad de un sensor lo representa como extremo,
  cada par se pide en el espacio donde se publica (el de la entidad de tránsitos de su origen) y el
  volumen se suma al agregar, en lugar de promediarse. La ayuda explica qué entidades asignar.
- **Las plantillas de zona reconocen las zonas y su ocupación.** Filtraban por la analítica del
  sensor de barrido mientras el selector ofrecía la zona fusionada, así que un panel con esas
  zonas caía al modo de respaldo con su aviso; y el número de personas de la zona se leía como un
  porcentaje (45 personas salían como «45 %»). Ahora se usa la zona fusionada, después la
  analítica del sensor y nunca una previsión; la ocupación de la zona es su número de personas y
  la del sensor de barrido su ocupación simultánea.
- **El mapa de calor de zonas colorea todas las zonas.** Solo leía las doce primeras y el resto
  salía en gris. Sin aforo publicado, el color compara cada zona con la más llena y no se rotula
  como porcentaje. El mapa de zona sigue además el tema oscuro, como el resto de mapas.
- **Cambiar de zona sin conexión ya no deja los datos de la anterior**, y una respuesta que llega
  tarde no pisa la de la zona elegida después.
- **El listado de entidades ya no muestra una columna de «Ámbito» que siempre dice «/».** Cuando
  todas las entidades de la página están en el ámbito raíz, la columna no distingue ninguna y
  parecía vacía, así que deja de mostrarse. Vuelve a salir en cuanto una entidad de la página está
  en un ámbito con nombre. El ámbito sigue visible en la ficha de cada entidad.
- **El listado de entidades se puede ordenar por modelo de datos, espacio de datos y ámbito.** Las
  cabeceras no eran pulsables porque el servidor ignoraba la columna pedida y siempre ordenaba por
  identificador interno. Además leía el sentido como un sí o no, así que «asc» ordenaba al revés.
  Ahora respeta la columna, si es una de las permitidas, y el sentido, y desempata por identificador
  para que las páginas no repitan ni pierdan filas. El nombre y el último dato siguen sin ordenarse:
  el nombre se guarda en la base de datos de tiempo real y el último dato sale de otra consulta.
- **El mapa se acerca a la entidad que se elige.** Las entidades de un mismo punto (una zona y sus
  gemelas, un sensor y sus entidades) se despliegan en abanico al pulsar su grupo, pero sin
  acercar el mapa, y elegir una tampoco lo acercaba. Ahora, al pulsar una entidad desde lejos, el
  mapa se centra en ella a nivel de calle y su globo sigue abierto. Además, el abanico ya no se
  pliega solo, cerrando el globo, cada vez que el mapa recarga las entidades del área visible.
- **Buscar una entidad lleva el mapa hasta ella.** Si el buscador o el filtro de modelo de datos no
  encuentran nada en el área visible, el mapa va directamente a donde están los resultados, sin
  tener que pulsar «Ver dónde hay datos». Mover el mapa a mano a una zona vacía sigue sin
  recolocarlo.

## [2.0.0] — 2026-09-04

Se añade el motor de evaluación de alarmas, que la API publicaba sin que nadie lo ejecutase. Por lo
demás la plataforma se reduce: queda solo la superficie que la entrega usa de verdad. Y queda
instalable de principio a fin en un clúster real, con la identidad resuelta por completo en Keycloak.

Verificado con las tres suites del repositorio —83 pruebas de backend, 161 de la interfaz y las de
los cinco paquetes Python (205 de `aether-pylib`, 131 de `aether-link`, 53 de `fiware-manager`, 612
de `queues-consumer` y 566 de `predictions`)— y sobre el entorno demo, donde la batería de
verificación del despliegue deja en verde el camino completo de ingesta: envío por HTTP, IoT Agent,
Orion-LD, colas, persistencia en TimescaleDB, lectura por la API de series y actualización de la
base de tiempo real.

### Seguridad

- **Cerrados los hallazgos de la auditoría de tercera parte sobre PT01.4.** En el backend, control
  de acceso: una referencia directa a objeto dejaba leer las credenciales IoT de otra organización
  en `FiwareTenantScopeController`, se añade `PanelPolicy`, se autorizan los healthchecks y el
  secreto de la pasarela se compara con `hash_equals`. En `queues-consumer` se endurecen los
  endpoints internos: desaparece `/test-connection`, `/publish` exige token y lista blanca,
  `/stream` valida su entrada y el CORS pasa a lista blanca. El paquete de anomalías se sella con
  HMAC en lugar de viajar como `pickle`, la descompresión gzip lleva tope y la ingesta OTE falla
  cerrada, el `CREATE SCHEMA` de Timescale valida el *tenant*, el analizador de KML usa `defusedxml`
  y las imágenes Python dejan de ejecutar como root. Se endurecen también el realm de Keycloak, el
  entorno local de Compose y los charts. La clave `k` del *command-proxy* se documenta como lo que
  es: la autenticación del dispositivo.
- **Los dashboards públicos exigen un indicador de publicación explícito.** Las rutas
  `public/dashboards/{slug}` y `public/timeseries/{slug}` quedaban fuera de la autenticación y no
  comprobaban ningún campo que marcase el cuadro como publicado: bastaba conocer o adivinar el slug
  para leer el de cualquier organización. Se añade la columna `is_published`, por omisión falsa, se
  comprueba antes de servir —con 404, nunca 403, para no confirmar que el slug existe— y los slugs
  se emiten con suficiente entropía en lugar de derivarse del nombre.
- **La autorización del acceso público a series compara identificadores exactos.** La comprobación
  usaba `str_contains`, una coincidencia de subcadena sin anclar, evadible con un URN que
  contuviese al autorizado como fragmento; y una petición sin entidades explícitas no se comprobaba
  en absoluto. Ahora la comparación es exacta y una petición sin entidades se rechaza.
- **La deserialización de mensajes de cola resuelve la clase contra una lista blanca en código.**
  El módulo y la clase a instanciar venían dentro del propio mensaje, de modo que quien pudiera
  encolar elegía qué se importaba.
- **Los clientes públicos del realm dejan de admitir la concesión directa de contraseña.** Con ella
  bastaba con enviar usuario y contraseña y un identificador de cliente —visible en el propio
  frontend, sin secreto— para obtener un token por HTTP, saltándose el flujo de navegador y con él el
  segundo factor. Se desactiva en los cinco clientes públicos que la traían (`pid-gijon-client`,
  `vue-frontend`, `laravel-backend-client`, `queues-consumer-client` y `admin-cli`); ninguno la
  usaba. El acceso máquina a máquina sigue disponible por el cliente confidencial `laravel-backend`,
  que sí exige secreto y la conserva a propósito.
- **El realm de Keycloak deja de admitir el flujo implícito** en el cliente público, que entrega el
  token en el fragmento de la URL, y declara PKCE `S256`.
- **La imagen del backend ejecuta como usuario sin privilegios.** Había un `USER root` posterior al
  `USER www-data`, y rige el último. El `USER` final es ahora el uid numérico, para que el
  `runAsNonRoot` de Kubernetes pueda comprobarlo sin resolver `/etc/passwd`, y Apache abre el puerto
  con la capacidad justa (`cap_net_bind_service`) en lugar de con privilegios.
- **El secreto del usuario MQTT se deriva en lugar de cifrarse de forma reversible**, y el material
  criptográfico deja de venir en un seeder versionado. Una migración retira las columnas heredadas.
- **El cierre de sesión revoca el token** en el proveedor de identidad y en el almacén local, y
  responde con error si la revocación no se produce, en lugar de devolver éxito sin revocar nada.
- **Las conexiones AMQPS validan el certificado del intermediario** en los dos clientes del
  servicio, con autoridad de certificación declarada por entorno.
- **Los tokens de credencial verificable se validan** contra emisor, audiencia y algoritmo
  esperados, que se declaran aparte de la URL base del verificador.
- **`TrustProxies` declara los proxies de confianza** y la dirección de origen que se registra en
  los intentos de acceso se resuelve a través de ellos, en lugar de leerse en crudo de las
  cabeceras `X-Forwarded-*`, que cualquiera puede falsear.
- **Los recursos admisibles del guard de Keycloak se declaran explícitamente.**
- **Condición de carrera entre organizaciones en los proxies del núcleo FIWARE.** Los proxies del
  broker, del IoT Agent y de la API temporal son únicos por proceso y guardaban el *tenant* en su
  propio estado para leerlo al construir la cabecera; al dejar de estar serializados los
  manejadores, dos peticiones concurrentes de organizaciones distintas podían pisarse ese estado.
  El *tenant* pasa a ser local a cada llamada.

### Añadido

- **Declaración de accesibilidad**, con el contenido que exige el Real Decreto 1112/2018:
  situación de cumplimiento, contenido no accesible y sus motivos, fecha y método de
  preparación, vía de contacto y procedimiento de reclamación. Se publica en `/accesibilidad`
  como **vista pública** —exigir sesión para leerla dejaría fuera justo a quien no consigue
  entrar— y se enlaza desde el pie, que a partir de ahora se muestra siempre, también cuando la
  organización no ha configurado el suyo. La vía de contacto la aporta el despliegue
  (`ACCESSIBILITY_CONTACT`), porque es del organismo titular y no del producto; mientras esté
  sin rellenar, la propia declaración lo advierte en pantalla.

- **Personalización de la interfaz por organización**: colores de marca, logotipos y pie de página.
  Se piden tres colores y se derivan de ellos las variantes de tema claro y oscuro con el contraste
  garantizado, en lugar de pedir seis a mano, porque un color pensado para fondo claro rara vez
  cumple sobre fondo oscuro —el rojo corporativo de Gijón da 7,99:1 sobre blanco y 2,20:1 sobre la
  superficie oscura—; cada campo muestra el contraste obtenido en ambos temas. Los valores viven en
  las preferencias de organización que el backend ya validaba, así que no hay servicio nuevo, y se
  aplican en tiempo de ejecución sobre el tema de Vuetify: la misma imagen de contenedor sirve a
  cualquier organización. Se añade también el tema de Keycloak con los colores y el logotipo de
  Gijón, parametrizado con variables `KC_BRAND_*`.
- **Formulario de alta de alarmas** en la interfaz web.
- **Integración continua en GitHub Actions**, en cada `push` a `main` y en cada solicitud de
  incorporación: tipado, linter y Vitest de la interfaz; `pytest` de los cinco paquetes Python, cada
  uno con su versión de intérprete; y PHPUnit del backend sobre PostgreSQL con PostGIS y las tres
  conexiones de base de datos que la aplicación declara.
- **Red de pruebas donde no la había**: Vitest en la interfaz y pruebas de caracterización sobre los
  controladores de mayor complejidad del backend.
- **Motor de evaluación de alarmas** en el consumidor de colas: la API de gestión publicaba el alta
  de alarmas, sus condiciones y sus acciones, pero no existía el proceso que las evaluara, de modo
  que una alarma configurada nunca se disparaba. Se incorpora la evaluación de umbrales —con sus
  ocho operadores, sus restricciones temporales y la composición lógica de condiciones—, la
  detección de inactividad como tarea periódica, y la ejecución de acciones por Telegram, SMS y
  WhatsApp. Los canales de correo, notificación móvil, aviso HTTP y comando a dispositivo se pueden
  configurar desde la API pero todavía no se ejecutan.
- **Segmentación de red por componente** en el chart, con denegación por defecto y los saltos
  permitidos declarados por componente. Viene desactivada, porque activarla sin revisar el flujo
  del despliegue corta tráfico legítimo.
- **`GET /alive` en la capa de abstracción**, una sonda de proceso vivo sin dependencias, separada
  de `/hchk`, que ahora informa del estado real de los tres almacenes.
- **La autoridad de certificación del intermediario de mensajes es configurable** de punta a punta:
  variable, valores del chart, plantilla de entorno y generador, con el certificado montado desde
  un secreto opcional.

### Corregido

- **Cinco fallos que impedían instalar o actualizar en un clúster real.** `k3s-bootstrap.sh` no
  podía instalar los CRDs de Gateway API: el `apply` en cliente guarda el manifiesto en la anotación
  `last-applied-configuration` y el de `HTTPRoute` pasa de 256 KiB, así que moría a medias; ahora
  aplica en servidor. El chart de RabbitMQ no fijaba versión y el operador instalaba la 4.x, que
  rechaza las colas transitorias no exclusivas de Celery: se instalaba en verde y las colas quedaban
  sin consumidor, sin persistir nada y sin error visible. Keycloak pasa a estrategia `Recreate`
  —con `RollingUpdate` conviven dos pods, no forman clúster de Infinispan y el nuevo muere en
  bucle— y gana una `startupProbe`, sin la cual la sonda de vida lo mata durante un arranque lento.
  La plantilla del pod incorpora la anotación `checksum/config`, sin la cual un `helm upgrade` que
  solo cambiase configuración o secretos terminaba en verde dejando los pods con los valores
  viejos. Y
  `BACKEND_URL` pasa a ser la URL pública: no la usa el servidor, acaba en `window.BACKEND_URL` y la
  lee el navegador para descargar el logotipo de cada organización, de modo que con un nombre
  interno del clúster no resolvía nunca.
- **La construcción del backend caía por tres de sus noventa y ocho paquetes.** `composer.json`
  fijaba `preferred-install` a `dist`, lo que desactiva el respaldo a instalación desde fuente; con
  GitHub devolviendo 400 en su endpoint de archivo, esos tres bastaban para tumbar la imagen.
- **Reparado el empaquetado de `aether-link` y `fiware-manager`**, el `import` de `HTTPException` y
  los manejadores duplicados de `aether-link`, y se fija `laravel/framework` a la v10.50.3.
- **Reparadas las suites que no corrían**: la del backend, la de `queues-consumer`, que estaba
  bloqueada, y el fallo por zona horaria de `aether-pylib`.
- **`.gitignore`: los patrones de las carpetas de trabajo se anclan a la raíz.** Sin la barra
  inicial, `customization/` coincidía a cualquier profundidad e ignoraba en silencio el código de
  `frontend/src/customization`.
- **El nombre de un comando con guion bajo se registraba truncado.** `get_command_name` partía la
  clave del atributo por el primer `_`, de modo que `w_ota_status` daba `w`: el comando entraba en
  `entity_commands` con un nombre que no era el suyo y la API rechazaba después su envío con «You
  cannot send any of». Ahora se retira el sufijo `_info` o `_status` exacto, que es lo único con lo
  que se invoca la función.
- **La batería de verificación del despliegue resolvía siempre el mismo dispositivo.** Consultaba la
  paginación con un campo `filters` que ese endpoint no conoce —filtra con `search`— y pedía una
  sola fila ordenada por número de serie, así que devolvía el primero de la lista fuera cual fuera
  el configurado en `TEST_DEVICE_SERIAL`. Y la comprobación de persistencia partía sus medidas de la
  hora actual, con lo que una de ellas caía en el mismo segundo que los envíos sin `TimeInstant` de
  la etapa anterior y la sobrescribía, porque la serie se identifica por instante, entidad y
  atributo.


- **Las respuestas de validación devuelven el mapa de errores.** El manejador de excepciones
  reescribía el cuerpo de todas ellas dejando solo el mensaje y el código, así que un 422 no decía
  qué campo había fallado.
- **La comprobación de salud de la capa de abstracción vuelve a comprobar algo.** Su cuerpo estaba
  comentado y devolvía conformidad de forma incondicional, de modo que el orquestador daba por sano
  un servicio que podía no estarlo. Las comprobaciones se lanzan en paralelo con un presupuesto de
  tiempo acotado y las conexiones a base de datos llevan tiempo máximo de conexión.
- **Los manejadores que hablan con servicios síncronos dejan de bloquear el bucle de eventos.**
  Diecisiete de ellos se declaraban asíncronos sin serlo, con lo que una llamada lenta a un
  servicio externo congelaba el resto de las peticiones del proceso.
- **La clase base de las peticiones de la API abandona el espacio de nombres del marco**, donde era
  una copia literal de la clase de Laravel que ninguna actualización podía sobrescribir sin riesgo.
- **La configuración se lee siempre a través de la capa de configuración.** Treinta y tres lecturas
  directas del entorno quedaban fuera de ella y devolvían un valor vacío cuando la configuración
  está en caché, que es el modo recomendado en producción; entre ellas, el enlace del correo de
  restablecimiento de contraseña.
- **La biblioteca compartida declara la versión de Python que de verdad necesita**, y su fichero de
  bloqueo se ha regenerado en consecuencia.
- **Restos del recorte del repositorio**: un modelo inexistente que se importaba desde la capa de
  acceso a datos e impedía cargar el motor de alarmas.

### Accesibilidad

- **El tema oscuro usa una cartografía oscura propia en lugar de invertir la clara.** El filtro
  CSS que se aplicaba invertía también las etiquetas de las teselas, de modo que su contraste
  quedaba fuera de control: medido sobre los píxeles representados daba **4,48:1 en el nivel de
  ampliación de entrada**, por debajo del 4,5:1 exigido. La base oscura, sin etiquetas propias,
  no tiene ese problema, y los nombres siguen disponibles en la tabla equivalente del mapa. El
  proveedor es configurable por entorno (`MAP_TILES_URL_DARK`, `MAP_TILES_ATTRIBUTION_DARK`).

- **Cerrada la mayor parte de los hallazgos de accesibilidad de PT01.4**: enlace para saltar
  al contenido, manejo por teclado y alternativa textual en mapas y gráficas, `scope` y atributos
  ARIA en tablas y diálogos, y corrección de contrastes. Los mensajes de error llevan `role="alert"`
  y los de éxito `role="status"`. Se incorporan además las reglas de accesibilidad al linter, de
  modo que la comprobación queda automatizada.

### Cambiado

- **Partidas las clases y los métodos más grandes**, sin cambio de comportamiento y con las
  pruebas de caracterización existentes como red: el motor que aplica contenido a un cuadro de
  mando pasa a `DashboardContentService`, con un método por fase; las reglas de actualización de
  propiedades de entidad y el análisis de ficheros salen a `EntityPropertyService` y
  `EntityFileImportService`; la configuración de plantillas de cuadro de mando a un controlador
  propio, con las mismas rutas; la consulta de entidades cambia doce parámetros posicionales por
  el objeto de valor `EntityQueryFilters`; y la vista de mapa se reparte entre un componente para
  la tabla equivalente y una hoja de estilos aparte.

- **Reducidas complejidad y duplicación**, sin cambios de comportamiento: en el backend,
  `PreferenceValidator` por estrategia, el `switch` de `ResourceLimitsHelper` parametrizado,
  `ServiceProvisioningHelper` unificado, el objeto de valor `EntityFetchFilters` y el `join`
  deduplicado de `EntityRepository`; en Python, tabla de despacho en `realtime_sync_job`, clase base
  `BaseCrowdEntityLoad`, objeto de parámetros en el *backtest* de XGBoost y `MintakaDataSource`
  dividido en cliente HTTP y filtro de periodo; en la interfaz, los composables `useDebounce`,
  `usePaginatedList` y `useDebouncedResize`, un único módulo de análisis de series y `dashboards.ts`
  separado por capas.
- **Los README dejan de llevar el estado interno de pruebas.** La guía de despliegue y el README del
  módulo de predicción describían hasta dónde se había probado cada cosa, algo que no forma parte de
  la descripción de la plataforma. Las dos indicaciones operativas que iban dentro se conservan
  donde corresponde.

### Endurecido tras la revisión

Una verificación independiente de los cambios anteriores dejó anotados veintiún puntos, y estos son
los que tenían consecuencia:

- **El acceso público a series temporales ya no acepta el ámbito que mande el cliente.** Se resuelve
  a partir de las entidades del propio dashboard y se fuerza, porque con un enlace público
  válido se podía pedir un identificador autorizado en cualquier organización, y el error de esquema
  de la base servía para sondear qué existía.
- **El cierre de sesión comprueba que el refresh token pertenece a quien lo presenta.** Antes
  se usaba tal cual llegaba, de modo que quien obtuviera el de otra persona podía cerrarle la sesión.
- **La API restringe de qué cliente puede venir un token.** La clave pública es la del *realm*
  completo, así que sin esa lista valía cualquier token emitido en él. Es configurable por entorno y,
  vacía, conserva el comportamiento anterior para no romper instalaciones existentes.
- **La comprobación de salud de la capa de abstracción dejó de dar por caídos dos de sus almacenes.**
  Dos de los cuatro respaldos posibles respondían siempre que no estaban sanos, así que al restituir
  la sonda el servicio no llegaba nunca a estar listo con cualquiera de los dos configurado.
- **Los dashboards publicados se distinguen de los que solo tienen enlace**, también en el
  listado y en las respuestas de lectura, y la migración declara que la reemisión de enlaces no se
  puede revertir.
- **Segmentación de red coherente con el flujo real**: se retira el permiso de entrada que ningún
  componente usaba, se permite el sondeo de las sondas del orquestador y el corte del recogido de
  métricas deja de poder ocurrir en silencio.
- **El certificado del intermediario de mensajes se declara de punta a punta** y el arranque falla de
  forma explícita si se pide cifrado sin autoridad de certificación disponible.
- **Los proxies de confianza se declaran también en el despliegue**, donde faltaban: sin eso regía la
  lista por omisión y cualquier carga de las redes privadas podía falsear la dirección de origen.
- **Retirado código muerto** con configuración de cifrado que nadie ejecutaba, y **añadidas las
  pruebas** del cierre de sesión y de la restricción por cliente, que no existían.

### Eliminado

- **Retirada la agrupación de incidencias en intervenciones de activo.** La API la exponía sin
  que ningún frontal la consumiera. Se van el endpoint que cambiaba el estado del grupo y lo
  propagaba a sus miembros, la pertenencia exclusiva de una incidencia a una sola intervención,
  los atributos de asignación que se escribían en el broker al crearla, y el guardián que
  impedía cambiar directamente el estado de una incidencia gobernada. El tipo de entidad
  `Incident` del modelo de datos no se toca: lo que desaparece es la capa de gestión que lo
  agrupaba.

Nada se retira sin comprobar antes que no tiene consumidor, ni en el backend, ni en el frontend, ni en
los servicios Python que comparten base de datos.

- **Los restos del módulo de incidencias públicas**, que la reducción de la plataforma ya había
  desmontado en parte: quedaban un servicio, un seeder, su configuración, una tabla y tres
  plantillas de correo. 
- **El canal push de las alarmas**, que dependía de Firebase y APNS, servicios de terceros que esta
  entrega no despliega ni configura, junto con el cliente móvil del realm de Keycloak y su tema.
  Quedan los tres canales con destino propio: correo, HTTP y comando de entidad.
- **`POST /V1/login` y `POST /V1/refresh-token`.** La API de gestión ya no participa en la sesión:
  el acceso y la renovación se hacen contra Keycloak con flujo de código y PKCE `S256`, que es lo
  que el frontend ya hacía. `POST /V1/logout` se mantiene, porque revoca la sesión en el proveedor.
- **El flujo de contraseñas y, con él, el envío de correo de la API.** Las credenciales las gestiona
  Keycloak, que ya mandaba su propio correo de establecer contraseña. **El correo de alarmas de los
  consumidores y el SMTP de Keycloak son independientes y no se tocan.**
- **Los espacios de trabajo.** No tenían ninguna ruta, pero sí dos enganches vivos: dejan de ser
  titulares de permiso —ahora el único titular es el usuario— y `queues-consumer` deja de
  sincronizar su contexto al crear una entidad.
- **Las sondas**, el único de estos módulos con un efecto vivo: el aprovisionamiento en el IoT Agent
  recorría sus tipos además de los de dispositivo, y ahora recorre solo estos últimos.
- **El anclaje en blockchain y las credenciales verificables**, dos piezas que nadie llegó a unir:
  un endpoint de hash en Aether Link, el cableado de Polygon del chart —que configuraba una
  funcionalidad inexistente en el código— y la configuración `VC_*`, huérfana desde antes.
- **Los informes, las carpetas y la pantalla de inicio configurable**, sin una sola ruta que los
  expusiera ni trabajo que los generase. La entrega redirige la raíz a `/entidades`.
- **Las etiquetas de los dashboards**, cuyo catálogo solo alimentaba un filtro del listado que
  ningún frontend usa.
- **Las imágenes de dashboard y de panel**: seis operaciones de subida y descarga sin
  consumidor. La edición del panel se mantiene.
- **Las descargas, la exportación de datos y la de gráficas**, la tabla genérica de ficheros y los
  permisos de *reseller*. Ninguno tenía ruta ni nada que los escribiera.
- **Las notificaciones en la aplicación**: sus cinco operaciones y el aviso que el trabajo de
  importación de CSV de `queues-consumer` escribía al terminar, que era lo único que las alimentaba.
- **Los módulos sin superficie ni consumidor**: marketplace de IA, ficheros de dispositivo, eventos
  de tráfico, simulaciones WRF, `Bootstrap`, `Parking` y `PasswordReset`.
- **Los ayudantes y las tablas huérfanas que quedaban**: `FiwareProvisioningHelper`, sin ningún
  llamante desde la retirada de las sondas, `UserHelper` y `PermissionRepository`; tres tablas sin
  modelo ni lector y dos preferencias que se quedaron sin uso al caer la pantalla de inicio.

### Nota de compatibilidad

- **Desaparece `PATCH /V1/groups/{id}/status`**, con el que se cambiaba el estado de una
  intervención de activo y se propagaba a las incidencias agrupadas. No lo consumía ningún
  frontal de esta entrega, pero es contrato de API: quien lo llamase desde fuera debe dejar de
  hacerlo.

- **Retiradas las tablas huérfanas que quedaban y aplanado el historial de migraciones.** Ya no se
  crean `access_attempts` (con la relación `User::lastLogin` y los campos `ip`, `last_login_date` y
  `last_login_time` del recurso de usuario), `html_blocks`, `contracts`,
  `organization_has_contracts`, `contract_default_resource_limits`, `device_user`,
  `device_organization` ni `user_notifications`; esta última exigió quitar antes el aviso que
  escribía el trabajo de importación de CSV en `queues-consumer`. Además se han colapsado las
  migraciones que creaban una columna para borrarla poco después: `users` ya no nace con `password`,
  `remember_token`, `support_password`, `created_by` ni `level`; `log_lines` sin `channel`, `level`
  ni `context`; `mqtt_users` sin `password_encrypted` ni `password_salt`; `custom_datamodels` sin
  `send_type` ni `device_type_id`; `http_connector` sin `authorization`; y las columnas `up` de
  `alarms` y `payload_config` de `mqtt_connector` nacen ya con su nombre definitivo.

**Las tablas retiradas ya no se dropean: directamente no se crean.** En lugar de acumular
migraciones de baja, se han eliminado las migraciones que creaban esas cuarenta tablas y las que las
modificaban después. Una instalación nueva nunca las llega a crear.

La sonda de proceso vivo de la capa de abstracción **debe apuntar a `/alive`**, no a `/hchk`: esta
última informa ahora del estado de sus dependencias, y usarla como sonda de vida reinicia el
contenedor cada vez que uno de los almacenes deja de responder.

---

## [1.0.0] — Entrega inicial

Primera versión de la Plataforma de Integración de Datos ajustada al alcance del proyecto: ingesta
de sensores LIDAR y Smart Spot, análisis de afluencia, entidades, series temporales, cuadros de
mando, alarmas y preferencias.

### Añadido

- **Interfaz web** ([`frontend`](frontend)): visualizador de datos de sensores urbanos con cuadros de
  mando, análisis y mapa. Aplicación Vue 3 servida por nginx, con la configuración resuelta en
  arranque, de modo que la misma imagen vale para cualquier entorno. Se despliega como un componente
  más del chart. Es de titularidad municipal, igual que el módulo de predicción.

- **Documentación de la API** en formato OpenAPI 3, generada a partir de las rutas reales del
  servicio: [`openapi-gestion.yaml`](openapi-gestion.yaml) para la API de gestión (124 rutas, 164
  operaciones) y [`openapi-ingesta.yaml`](openapi-ingesta.yaml) para la de ingesta (4 rutas, 5
  operaciones).
- **Colecciones Postman** listas para importar, derivadas de las especificaciones anteriores, en
  [`postman/`](postman).
- **Inventario de componentes de terceros (SBOM)** en formato CycloneDX 1.5
  ([`sbom.json`](sbom.json)): 424 componentes con su versión, identificador `purl` y licencia
  declarada, incluidas las imágenes de infraestructura que despliega la plataforma.
- **Ficheros de bloqueo de dependencias**: `uv.lock` en los seis proyectos Python y `package-lock.json` en la interfaz web, de modo que cada
  construcción es reproducible y la cadena de dependencias queda auditable.
- **Guía de contribución** ([`CONTRIBUTING.md`](CONTRIBUTING.md)) y este registro de cambios, como
  documentación viva del proyecto.

### Cambiado

- **El análisis de afluencia se ejecuta para todas las organizaciones del despliegue**: los cinco
  procesos de `queues-consumer` que lo calculan recorren el conjunto completo de organizaciones.
- **Toda la documentación del repositorio está en castellano**: 43 documentos, incluidas la guía de
  despliegue, la referencia de infraestructura, secretos, Gateway API y pasarela API, y la
  documentación funcional de los procesos ETL de afluencia y del consumidor de colas.
- **Las tareas, las colas y el *exchange* de RabbitMQ viven bajo el espacio de nombres
  `platform.*`**, igual que las variables de entorno que se derivan del nombre de cola, de forma
  coherente en `backend`, `predictions`, `queues-consumer` y el chart de despliegue.
- **Licencia y autoría declaradas de forma uniforme**: los nueve manifiestos del repositorio
  (`composer.json`, los dos `package.json` y los seis `pyproject.toml`) indican `EUPL-1.2` y nombran en
  `authors` a quien escribió cada componente, en coherencia con el reparto del
  [`NOTICE.md`](NOTICE.md). La titularidad de la entrega la establecen [`LICENSE`](LICENSE) y ese
  mismo documento.
- **Construcción reproducible** de las imágenes Python: se instalan desde el fichero de bloqueo
  (`uv sync --locked`), que pasa a ser obligatorio en la construcción.


### Corregido

- **Consolidación de la superficie de la API de gestión**: todas las rutas publicadas resuelven
  contra un controlador existente, incluidas las variantes `create` y `edit` que `Route::resource`
  genera para formularios HTML y que una API no utiliza.
- **Documentación de despliegue al día** con la configuración real del servicio de ingesta: los
  secretos y las variables de entorno documentados coinciden con los que el servicio necesita.
