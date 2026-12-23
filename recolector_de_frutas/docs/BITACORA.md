# Bitácora

Mes en curso. Los meses anteriores están en `docs/bitacora/AAAA-MM.md` (buscar con `grep -rn`).
Las entradas nuevas se agregan al final con `cat >>`, sin leer el archivo entero. El estado vigente está en `docs/ESTADO.md`.

## 2026-12-01

Desde hoy, estabilizar para la demo del 4/12: cambios mínimos y con respaldo.
- **Pi sincronizada:** el puente de `~/arturito-bridge-0.9.0` tenía `collection_mission.py` sin lo del 28/11
  (`START_LIDAR_M`, corte sin camino seguro del brazo, `NameError` de `retried`) y `API_V1.md` viejo; nada propio de la
  Pi (salvo `lanzar_puente.sh`, traído al repo en `e07a3aa`; `origen_guardado.json` queda afuera). Respaldo
  `*.antes_20261201`, `/verificar-robot`, `/pi-sync`, copia al puente y reinicio: arrancó bien, archivos con el mismo sha256.
- **App 0.15.9** (`37ca57a`): pantalla siempre encendida con la app abierta (`FLAG_KEEP_SCREEN_ON`). En el Poco
  (HyperOS) la suspensión llega hasta 10 min y por adb vuelve a 10; al apagarse, la pausa suelta el mando y corta la tarea.
- **Homing de J1 a pulsos (vibraba la pinza):** los hace el firmware (el puente manda una sola `h`). Las trayectorias
  del 10-11/11 a 1,5 °/s: J1 se pega hasta ~30 % de duty, se dispara a ~6 °/s, se vuelve a pegar con ~18 %, cada
  0,3-0,5 s (fricción estática > de marcha con el PI; no es el empujón de arranque, que en J1 es 0, ni el PWM, 20 kHz).
  `/brazo/estado` a 10 Hz (`~/logs/homing_j1_20261201_1033.txt`): sin cero (1,5 °/s) quieta el 29 %; con cero (3 °/s)
  1,4-4,9 °/s, y el usuario vio vibrar la pinza en los dos.
  Cambio (pedido del usuario, solo la opción 1): `CFG_J1.homingVelRapida` 3 → 8 °/s. Flasheada la app con 12 V
  apagados (`~/arturito-build/20261201_homing_j1_8/`; respaldo de la flash completa `respaldo_wroom_20261201_antes.bin`,
  su app igual a `firmware_ros_plegado64.bin`; copia en `pruebas-esp32/.../resultados/`). Resultado
  (`homing_j1_8_20261201_1044.txt`): dos homing con cero desde 34,7 y 42,8° a 8,0 °/s parejos (p10-p90 7,4-8,7),
  nunca quieta; sin cortes. El usuario: "funciona mucho mejor, lo dejamos así". De los 5 homing previstos se
  midieron 2 en la grabación.
  Queda: el 1.er homing después de prender sigue a 1,5 °/s (a pulsos): `homingAcelerar()` para J1 sin cero, después de la demo.
- **Rodear árbol, estabilizado (solo ese modo; constantes al principio de `collection_mission.py`):**
  - Zona segura del ajuste fino (tabla de los 11 puntos en la visión: 51,9-61,2 cm, 4,0-46,1°, 34,6-54,2 cm; ±2 cm,
    ±5°, ángulo desde 8°). Parada a 61 cm (`AROUND_STOP_RADIUS_MM`, `AROUND_REACH_MM` 585-635): plan de agarre en 54 de
    54 casos (58,5/61/63,5 cm × 10/25/45° × 35-56 cm del piso).
  - Arranque con el lidar: no arrancaba leyendo 32 o 34 cm (`float32`: 0,31999999 < 0,32) → ±1 mm. Después, a pedido
    del usuario, Rodear árbol se corrige solo a 32-34 (arranca con 25-40; un reintento; si no, escanea igual).
  - 1.ª prueba (11:40, 2 de 3): P1 dos al 1.º y 2.º intento; P2 se cortó al plegar ("J2 se mueve al revés" con J3
    50 → 64) y el firmware rechazó la canasta ("J1 pasada 108°"); P3 salteado "muy cerca" porque la reubicación eligió
    "59 cm sin moverse" (no hace rectos < 5 cm); P4 "del otro lado del tronco" (la regla usaba el punto de agarre, ~5 cm
    más lejos que el limón). Arreglos: la reubicación simula los pasos reales (`lemon_after`) y descarta lo que no
    queda en alcance; la regla del tronco, con el centro según la visión (`vision_xy`).
  - Plegado a 63 en un tramo aparte "plegar" a `vel 0.25` (`punta.py` `PLEGADO_Q3`, `VEL_TRAMO`; el puente lo respeta
    en `run_task`). 5 `soltar` seguidos con `punta_plegado63.py` y el firmware serie: OK. Después, en la tarea.
  - **2.ª prueba (12:26): 3 de 3 en 4 paradas, sin ningún corte del brazo** (cinco plegados). Dos al 2.º intento: uno
    "agarrado" que se cayó (la verificación lo vio en el árbol) y uno que pasó cerca; el usuario: a veces las ramas
    frenan la pinza. Lidar corregido en las 4 paradas (38 → 32, 27 → 34, 29 → 34).
  - Suite del puente: 155 OK (con el `punta.py` real, viejo y nuevo; una prueba vieja no conocía `j 3 55.0`).
- **Agente de la base caído (11:25):** `BadParamException ... deserialize(bool)` (byte corrupto por el USB de la S3) →
  "Datos vencidos" en la app. Relanzado con `~/scripts/agente_base.sh`, sin resetear la placa (log en
  `~/logs/agente_base_caido_20261201.log`).
- Respaldos en la Pi: `collection_mission.py.antes_20261201`, `.antes_{zona,lidar,tronco,plegado63}_20261201` y
  `punta.py.antes_plegado63_20261201`.
- **Tarde (Recolector y Rodear árbol, a pedido del usuario):**
  - **Lidar en los dos modos:** arranca con 20-60 cm (antes 25-40 en Rodear árbol; el Recolector solo con 32-34 y sin
    moverse, decisión del 28/11 que se revierte) y se corre solo a 32-34 con 2 reintentos (cada corrección extiende
    `run_until` 60 s). `START_LIDAR_M` eliminado.
  - **Escaneo de 8 s** como mínimo en los dos modos (`AROUND_SCAN_SECONDS`, en `start_scan`; la app manda 3).
  - **Alcance y zona más angostos en Rodear árbol:** en la 2.ª parada quiso agarrar un limón lejos y fallaban los que
    no quedaban a ~67 cm (lo que muestra la app es la distancia a la cámara). Con los 11 puntos del ajuste fino, lo que
    hace falta adelante crece ≈ +0,55 cm por cm de distancia (R² 0,60; error típico 1,4 cm contra 2,2 con el +8 fijo;
    LOO 1,8): a 58-59 cm en la visión la pinza quedaba ~2 cm corta. `AROUND_REACH_MM` 585-635 → 595-625 y
    `ZONA_SEGURA_DIST_MM` 499-632 → 520-580. La recta no se aplicó (plan B, después de la demo).
  - **Homing:** a las 13:29 el cero de J1 se había corrido −0,82° en 1 h: la correa no es la causa principal.
  - **Entrada desde abajo** (`punta.py`, firmware serie): con la pinza horizontal entra 8 cm abajo y sube vertical
    (`ENTRADA_ABAJO_MM` 80, `PASO_SUBIDA` 30); en los videos (VID_20261201_142423/143309) pasaba de largo y el limón
    quedaba sobre la muñeca → meta 6 cm atrás (`ABAJO_ATRAS_MM` 60): 3 de 3 (VID_20261201_144015). Comando
    `abajo <mm> [<atrás>]`. A < ~55 cm de J1 no hay salida ("no puede retroceder ni 1 cm"): opción B del usuario,
    mensaje "no se puede agarrar desde abajo: muy cerca de J1" y no se intenta.
  - **Recolector completo con todo lo nuevo: anduvo** (usuario).
  - Suite del puente: 157 OK (pruebas nuevas: reubicación 610/550 y sin movimiento, tronco por la visión, pinza corta,
    lidar en float32 y con 2 reintentos, arranque 20-60 en los dos modos, escaneo de 8 s, `VEL_TRAMO`).
  - **Puente trabado en `rclpy.create_node`** (~15:56): 19 puertos de Fast DDS abandonados en `/dev/shm` (probable:
    `ros2 topic echo` colgados de `arrancar_pi.sh`, cuyo `timeout` va sin `-k`, y procesos cerrados con `kill -9`).
    Diagnóstico con `PYTHONFAULTHANDLER` y `timeout -s ABRT`; arreglo: `parar_vision.sh`, `fastdds shm clean`,
    `arrancar_pi.sh`. Volvió a pasar y lo arregló reiniciar la Pi. Con la Pi recién prendida (carga 5,5) el homing se
    cortó: esperar 1-2 min. Propuesto (sin hacer): `timeout -k 2 3` en los `ros2 topic echo` de `arrancar_pi.sh`.
  - **Buzzer (H8) conectado y probado:** VCC al pin 17 (3V3, para no poner dos cables en el tornillo del pin 1 del
    GPS), GND pin 9, I/O pin 13 (GPIO 27); `gpio=27=op,dh` ya estaba. Suenan `listo`, `mision`, bumpers y seta. Nuevo
    aviso `obstaculo` (3 pips) con cualquier HC-SR04 a < 0,20 m (donde frena la base), despejado a 0,25 m. Subido a la
    Pi (`nodo_buzzer.py.antes_20261201`, `colcon build --packages-select mision`); se lanza a mano.
  - `pi5.html`: buzzer cableado (dibujo del módulo y del header) y el LiDAR va a la WROOM, no a la Pi; `todo.html`
    republicado. Página "Puesta a punto Arturito" (lista por día hasta el viernes y recetas si algo falla):
    artefacto publicado (ID histórico: DUvrsVFUvDwZ3sF2YppoPC) (privada).
  - Respaldos en la Pi: `collection_mission.py.antes_*` de cada paso y `punta.py.antes_*`.
- **Noche (el asistente, sin tocar el robot salvo el arranque):**
  - `arrancar_pi.sh` lanza el buzzer si no corre (`4999b1a`; el `pgrep` con `[n]odo_buzzer` se encontraba a sí mismo
    en el comando de ssh: patrón anclado `^/usr/bin/python3 .*/lib/mision/nodo_buzzer`) y `timeout -k 2` en los
    `ros2 topic echo` del resumen (`fdc7ea0`). Probados en la Pi corriendo solo esos bloques; respaldos
    `arrancar_pi.sh.antes_{buzzer,k2}_20261201`. Falta verlo en un arranque real (que suene "listo" al prender).
  - **Manual v1.3** (`b32c133`): capítulo de la demo reescrito (lidar, Recolector, Rodear árbol, agarre desde abajo,
    buzzer, recetas del día), estado y plan hasta el 4/12, diagnóstico con 8 fallas nuevas, visión, firmware y placas.
    **Fotos** (`ebe37f9`, `fc6dd2a`): ~100 de `docs/fotos`, `~/Imágenes/{brazo,Lidar}`, `~/Documentos/arturito.jpeg` y
    las entregas de R1 y R2, achicadas a 1400 px por `docs/manual/armar_galeria.py` (lista con los pies); sin las
    capturas de tiendas, los `.avif` ni `camara.pdf`. Corregido: la foto del IBT-2 y el gráfico de lazo abierto
    estaban cruzados, y las respuestas de J1/J3 eran de la simulación. **Capítulo 17 "Cálculos y ensayos de las
    entregas"** (`2f1b6bd`): lo de las entregas que faltaba (E5 lazo abierto, E6 torques/ganancias/validación, E7/E9
    diseño final y pinza, R2 E4 tracción, R2 E7 protecciones y geocerca, cumplimiento de objetivos). 105 páginas.
  - **Resumen de las entregas** (`c4583bf`, `fc6dd2a`): `docs/resumen_entregas/resumen_entregas.pdf`, una hoja por
    entrega (R1 1-9, R2 1-8) con la consigna, lo hecho, lo que cambió y fotos de lo que nombra. Fechas reales de R1 E7
    (18/10) y E8 (01/11) según la tabla de la E9 (los `.md` las tienen cruzadas).
  - R1 **Entrega 9** (27/11) bajada de Drive y commiteada (`87e4982`). PDFs del manual y del resumen en git
    (`c3f861c`, pedido del usuario). Todo con push.


## 2026-12-02 — De vuelta al agarre de frente con un ajuste fino nuevo, Hilera en el robot, "Brazo al reposo" y batería con filtro
- **Hilera** (tarea nueva del puente y de la app, pedido del usuario): 1-3 limoneros a 80 cm, el primero a la
  izquierda; en cada uno lidar → escaneo → cosecha como Rodear árbol; avanza siempre hacia adelante y vuelve al inicio
  por la derecha. App **0.16.0** con "Modo Recolector estático" e Hilera 1/2/3. Homing: si J2 está muy abajo (< 6,5°)
  sube con el joystick antes del `h` (corte "saldría de la franja").
- **Agarre, mañana y tarde (`punta.py`):** entrada en pasos de 2,5 cm (`PASO_ENTRADA`), espera a las tres articulaciones
  firmes (`e` 3/4, hasta 3 s) antes de cerrar (paso `firme` en `run_task`); no desplegar J3 a 55 en medio de una entrada
  desde abajo dentro de la franja (`above_band`); el Recolector se reubica otra vez (hasta 2) si al medir el limón quedó
  fuera de su zona. Análisis de agarres fallidos: entraba de frente a 45-46 cm y empujaba el limón (ajuste fino +8 cm).
- **Sesión del ArUco** (ID 11, 4x4, 33,6 mm, en el costado de la pinza: 89 mm a la derecha y 19 arriba de la muñeca):
  24 poses, la cámara derecha lo ve en todas; el estéreo da el lado 4 % largo (35,0). La punta del modelo queda
  horizontal (±2°) y la altura bien (4 mm); "adelante" depende de la altura (−31,8 mm cada 10 cm). Se aplicó como
  corrección (`ADELANTE_POR_ALTURA` −0,318) y a la noche se sacó (0): no coincidía con el ajuste fino a mano.
  Resultados: `pruebas-esp32/20-brazo-coordinado/resultados/aruco_pinza_20261202/` (`resultado.txt`).
- **Muestras con la pinza centrada a mano** (`calib_pinza.py`): el ajuste fino del 30/11 mandaba la pinza 8-12 cm de
  más adelante y 1-5 a la izquierda. El usuario pidió **volver a agarrar de frente, horizontal** (sin entrada desde
  abajo: `ENTRADA_ABAJO_MM` 0, `FRENTE_MIN_MM` 0) y rehacer el ajuste fino.
- **Ajuste fino nuevo sin flashear el firmware serie** (`tools/ajuste_app.py`): el usuario centra la pinza con el
  joystick de la app, se guardan los ángulos (`pinza`) y la medición del limón (`limon`), en cualquier orden. 7 puntos
  (45-57 cm de J1, 38-50 cm del piso; 4 del ArUco + 3): `ajuste fin` → adelante 0, izquierda +1,5, arriba +4,0 cm
  (±2,5 / ±2,5 / ±1,4). Después, a pedido del usuario: 1 cm a la derecha (+0,5) y 1,75 cm menos adentro (−1,75).
  El de 30/11 en `resultados/ajuste_viejo/` de la Pi. **Recolector: 1 de 1, verificado** con el ajuste nuevo.
- **Para sacar la pinza del limón:** `tools/brazo_al_reposo.py --salir --mover` (retrocede recto con J1 quieta y va al
  reposo con el plan de `punta.py`, a media velocidad).
- **App 0.16.1:** J1 giró sola 51 s hasta el tope de 108° (el firmware la frenó): el botón quedaba "apretado" si se
  deshabilitaba durante una recuperación del enlace. `HeldControl` con `pointerInput` (soltar, cancelar o deshabilitar =
  soltado). **App 0.16.2:** botón **"Brazo al reposo"** en el control del brazo (puente `POST /api/v1/mission/arm_rest`:
  `start_return(arm_only=True)`, camino de `punta.py`, sin mover el Móvil). El homing quedaba trabado con J1 en 2,92°
  ("Fuera de rango: J1 entre +3,0°"): la recuperación y `arm_to_rest` usan J1 ≥ 3.
- **Hilera en el robot (noche), lo que falló y se arregló:**
  - Salteaba todo "muy lejos (63-64 cm)": con el ajuste nuevo (0 adelante) la parada a 61 cm caía fuera de la zona
    segura (52-58 en la visión) → Rodear y Hilera paran a **55 cm** (53-58) y la zona de distancia pasa a **45-62**
    (los 7 puntos ±2; la visión ve 2-3 cm más lejos que el punto de agarre).
  - Llegaba pegado al árbol 2: avanzaba paralelo desde donde lo dejaron las reubicaciones → `row_goto`: al punto de la
    línea de la hilera (pose del árbol 1 después del lidar) en diagonal hacia adelante.
  - El lidar no veía la maceta 2 → `pot_search`: para 20 cm antes, avanza de a 5 cm hasta verla y su radio hasta el
    medio. Si la pierde al correrse de costado: retrocede 15 cm y la busca otra vez.
  - Vio 1 de 2 limones (YOLO, en la grabación de la misión: uno solo en todos los cuadros) → **dos escaneos por árbol**
    (el segundo 20 cm más adelante; el mismo limón a < 6 cm cuenta una vez). Después: **2 de 2 en el árbol 1**.
  - "Del otro lado del tronco" con un limón delante del tronco → la regla del tronco usa el punto de agarre, no la
    visión cruda.
- **Base:** el agente de la S3 se cayó dos veces ("Unexpected byte value in Cdr::deserialize(bool)") y una vez la S3
  quedó muda con el agente vivo (12 V apagados, `esptool chip-id` y `agente_base.sh`). **Batería:** un pico del brazo la
  bajaba de 10,5 V y cortaba → corta si sigue debajo de 10,5 V **3 s** o al instante debajo de **9,9 V**; el aviso
  `BATERIA_BAJA` de la S3 ya no es crítico (`control_gate.battery_low`).
- **Visión caída sin aviso:** el puente creía que estaba prendida y no la relanzaba (`vision_paused` False sin
  procesos); se lanzó a mano con `~/scripts/vision.sh`. Sin arreglar.
- Suite del puente: **174 OK** (2 salteadas). Sin commit hasta el cierre; la Pi quedó apagada con todo cargado
  (respaldos `*.antes_*_20261202` en `~/arturito-bridge-0.9.0` y en `tools/`).

## 2026-12-03 — `/pi-sync`, ajuste fino nuevo con 9 puntos, caídas de la Pi y hotspot para la demo

- **Pi por Tailscale.** La copia `~/recolector_de_frutas` estaba en `eb62ad1`: el puente, los docs y 3 fotos del 2/12
  eran versiones viejas (ninguno editado en la Pi). Se sincronizó a **`16f7dd4`** (`.commit` actualizado).
- El puente que corre es `~/arturito-bridge-0.9.0` (`arrancar_pi.sh`, `run_pi.py` con el venv de 0.4.1), no la copia
  del repo: sus `bridge.py`, `collection_mission.py`, `control_gate.py` y `physical_control.py` ya eran iguales a
  `16f7dd4` (`cmp`). Sin cambios en `ros2_ws/src` ni en `firmware/`: no se compiló ni se flasheó nada.
- **Ajuste fino nuevo** (el soporte de las cámaras se movió al sacar el power bank). `~/fotos_aruco/ajuste_app.py`
  ampliado (viejo en `.antes_20261203`; no está en ningún repo): CSV por sesión `resultados/ajuste_app_<fecha>.csv`
  (no empieza con `ajuste_2`: `ajuste fin` de `punta.py` no lo mezcla), `limon` dice dónde está (cm de J1, piso,
  ángulo, distancia al ojo izquierdo), cada punto se compara con el promedio de los anteriores (RARO > 2,5 cm),
  `borrar N` (a `.descartados`) y `fin` con el error de cada punto y la comparación con el vigente. Respaldo del de
  ayer: `ajuste_viejo/ajuste_agarre_20261202_2130.json`. Correrlo con `FASTDDS_BUILTIN_TRANSPORTS=UDPv4
  ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` (como el puente).
  - Puntos 1-3 (mañana): adelante +6,7 / +0,8 / +6,8 (+8,4 / +2,5 / +8,6 respecto del ajuste de ayer); del 4 en
    adelante −1,8 a +1,5. **El soporte se corrió y volvió cerca de donde estaba ayer alrededor del primer reinicio**:
    los 3 primeros, descartados (`.descartados`; todo en `.con_1a7`). El usuario fijó el soporte; el limón del punto 7
    medido otra vez: 3-4 mm de diferencia.
  - La comparación con el metro (distancia ojo izquierdo → cara del limón: +0,9 / +6,5 / +1,7 / +5,4 cm) no sirvió:
    medidas aproximadas en un árbol. La altura sí coincide (±1-2,6 cm, peor lejos).
  - **9 puntos** (38-50 cm del piso, 45-62 cm de J1, 15-37°): **adelante −2,1 (±2,4), izquierda +2,0 (±0,7), arriba
    +4,1 (±0,9) cm**, todo constante. Respecto del de ayer: −0,4 / +1,5 / +0,1. El punto a 45 cm de J1 da −5,3 (el
    único raro); uno a 50,7 cm no confirmó una tendencia con la distancia; se dejó (sin él, adelante −2,8 ±1,8).
    **Aplicado a las 14:26** (copia en `ajuste_viejo/ajuste_agarre_20261203_9puntos.json`). El puente lo lee al
    empezar cada misión (`load_planners` → `punta.cargar_ajuste()`). Verificación del usuario: "funcionó" (Hilera y
    Recolector, sin contar intentos).
- **Caídas de la Pi** (3 reinicios del usuario):
  - **Puente colgado** dos veces (~12:50 y 12:59:53) en `publisher.publish` de `/brazo/comando` (traza de la
    vigilancia del lazo, `physical_control.send`); ~14:00 el proceso murió (causa sin saber: puede haber sido el
    `parar_vision.sh` que corrí a las 14:01). Relanzado a mano con el comando de `arrancar_pi.sh`.
  - **Visión trabada:** el puente la apaga al entrar al control manual y la prende cuando la app pide video
    (`VISION_ON_DEMAND`); al relanzarla quedaba sin publicar. `fastdds shm clean` encontró 14 segmentos y 10-12
    puertos zombis. Lanzarla a mano confunde al puente (cree que se está apagando: "video en espera"): apagarla con
    `parar_vision.sh` y que la prenda el puente (entrar y salir del control manual).
  - **S3 muda** a las 13:48 (`ODOM_TOO_OLD`, que también frena el brazo): 12 V apagados, agente parado,
    `esptool --chip esp32s3 ... --after watchdog-reset chip-id`, `agente_base.sh` → volvió.
  - **WROOM sin sesión** desde ~13:30 (`/brazo/estado` sin publicador, agente vivo): relanzar el agente del brazo
    (lo corrió el usuario con `!`; el clasificador de permisos me bloqueó los `pkill` + relanzar) → sin homing.
  - `ros2 topic echo/hz --no-daemon` necesita el tipo (`... /brazo/estado std_msgs/msg/String`) o dice "Could not
    determine the type". `pgrep -f` sin `^` coincide con el propio comando de ssh.
- **Red para la demo:** hotspot del iPhone de Mathias (la Pi lo tiene con prioridad 20; FIUNA 0, LabEquiposMedicos 10).
  Hotspot prendido antes que la Pi (si no, el puente queda en 127.0.0.1), "Maximizar compatibilidad", datos móviles.
- **ArUco:** se decidió usarlo como chequeo de que la cámara no se movió (3-4 poses fijas contra una referencia), no
  en el ajuste. **El script del chequeo no se escribió todavía** y la referencia no se grabó.


## 2026-12-03 (tarde) — Pi en el hotspot, cortes de la S3 moviendo el brazo, batería a 3,5 s y vigilante de agentes; presentación final el 17/12

- **Fecha nueva:** la presentación final es el **jueves 17/12** (no el 4/12). Plan propuesto: semana 1 estabilidad
  (cortes de la S3, puente/visión, buck de los IBT-2 del brazo), semana 2 agarre (ajuste según distancia, reubicarse a
  61 cm) e Hilera de punta a punta, 16/12 ensayo general (`PENDIENTES.md`, bloque 0000v).
- **Red:** la Pi ya estaba en "iPhone de Mathias" (`wlan0` 172.20.10.2, 67 %), puente en `100.116.96.71:18006`.
  El Poco no estaba en el hotspot: salía por Internet (misma IP pública que la notebook) → Tailscale directo pero
  **184 ms** y "Se perdió el enlace de mando" (16:16, 16:31: 3 s sin mandos, `SESSION_LEASE`). Poner la tablet/celular
  en el mismo hotspot.
- **Cortes de la S3** (`~/logs/agente_base.log`, `destroy_session` → `establish_session` en ~0,1 s, clave nueva):
  16:15, 16:23, 16:24, 16:25, **16:34:06, 16:34:29, 16:34:51** (justo en el homing arrancado a 16:32:44) y 16:36;
  después ninguno (homing de 16:58 limpio). Sin desconexión USB en el kernel, `throttled=0x0`; `/base/estado` dice
  `pings_fallidos=127 cortes=5`. Hipótesis (sin medir): ruido de los motores del brazo sobre el USB o la masa de la S3.
- **`BATTERY_TOO_OLD` cortó los dos homings:** `/battery` sale a **1 Hz** (`BATERIA_CADA` 50 × 20 ms) y el límite
  era 1250 ms: una muestra perdida o una reconexión alcanza. Odometría (25 Hz) e IMU (50 Hz) se recuperan solas.
  → `control_gate.py`: `battery` **3500 ms** (3 muestras; el filtro de batería baja ya espera 3 s).
- **`vigilar_agentes.sh`** (nuevo, lo lanza `arrancar_pi.sh`): cada 5 s, agente muerto con la placa en el USB → lo
  relanza; agente vivo sin sesión > 10 s → solo lo anota en `~/logs/vigilar_agentes.log` (reiniciar la placa va con
  los 12 V apagados). Probada la lectura del log real (`establish`/`destroy`); el relanzado, sin probar.
- **Pruebas:** el `.venv` de `app/robot-bridge` es de Windows; se corrieron en la Pi sobre una copia en `/tmp`
  (`~/arturito-bridge-0.4.1/.venv/bin/python -m unittest discover -s tests`): **174 OK**.
- **En la Pi:** copiados `control_gate.py`, `arrancar_pi.sh`, `vigilar_agentes.sh` (iguales a `3ad30d2` antes), puente
  relanzado 16:53:57 (traza de "vigilancia del lazo" al arrancar: inofensiva). Homing del usuario a las 16:58: anduvo
  (sin cortes de la S3 en ese momento: el cambio de la batería quedó sin probar con un corte real).
- `ssh ... arrancar_pi.sh` no vuelve (los procesos de fondo heredan la sesión): lanzarlo con `(nohup ... &)`.
- Commit `72e256d`.


## 2026-12-04 — R1 Entrega 9 (vista 3D del espacio de trabajo en Colab) y sensor de corriente ACS712 en la pinza

- **R1 Entrega 9** (commits `1799a7e` … `7279ff0`): cambios de Colab del 4/12 (Fig. 3 de 90 mm por lh3, pinza en
  color). Espacio de trabajo real: se probó plotly dentro de los controles (en Colab salía en blanco) y `FigureWidget`
  (no mostró nada); quedó **matplotlib con giro e inclinación por deslizadores** (`3e48ac6`). `armar_cuaderno.py`
  oculta en Colab las celdas con `# @title` (cellView form): 6 celdas ocultas en la E9.
- **Clasificación por tamaño:** la consigna de R1 (`[2026S2] TPF_DescripcionGeneral.txt`) pide "al menos dos cajones,
  según su tamaño". Sigue fuera del mínimo (`ARQUITECTURA.md` §10) y la E9 la declara no implementada. Hacerla sería
  diámetro = ancho_px · Z / f con un umbral y una segunda posición de soltar; falta un 2.º cajón al alcance.
- **Sensor de corriente:** el usuario consiguió un módulo **ACS712** (fotos en `docs/fotos/sensor_de_corriente/`;
  variante 05B/20A/30A sin leer: MEDIR). Uso: corriente del **servo de apertura** para confirmar el agarre y no
  apretar de más. Conexión decidida: IP+ ← riel de 6 V, IP− → rojo del servo de apertura, VCC 5 V, GND común,
  **OUT → 10 k en serie → GPIO 15, 20 k de GPIO 15 a GND** (2,5 V → 1,67 V; sin divisor puede pasar los 3,3 V).
  Pines libres de la WROOM revisados: el 13 ya es del TFmini-S (el `pins.h` viejo decía "reserva"); el 12 no sirve
  (en alto al arrancar la flash pasa a 1,8 V); 15 es ADC2 (sin WiFi; el brazo va por USB) y en alto solo silencia el log.
  Quedan libres el 2 (LED, arranque) y el 5 (sin ADC).
- Documentado en `placa_wroom.html` (sección `h-acs`, bloque en el cableado con el divisor, plano con D15 y puntos en
  los rieles), `conexiones.html`, `potencia.html`, `checklist_brazo.html`, `CONEXIONES.md`, manual `05_placas.tex`;
  regla nueva en `armar_todo.py` y `todo.html` regenerado. Republicadas potencia, conexiones, placa_wroom y todo en
  sus links. Capturas revisadas con Brave headless por DevTools (Firefox snap no arranca). Commit `60db9be`.
- Prueba propuesta: `pruebas-esp32/28-corriente-acs712` desde `23-servos-wroom` (respaldar la flash de la WROOM antes);
  después integrarlo en `20-brazo-coordinado`. Prompt entregado al usuario.


## 2026-12-18 — Vuelta al lab (~2 semanas sin luz por la tormenta): luz piloto y limones pequeños

- **Luz piloto** instalada en el panel trasero, al lado del selector WEG (`docs/fotos/luz piloto/`): ojo de buey LED
  ámbar de 12 V (Ø 19 mm visible, 30 mm con el aro, 22 mm de alto; cables amarillo y negro). En la foto del 18/12
  prende con el selector. Va a la **salida del selector** (bus de 12 V y GND): prendida = motores con tensión; se apaga con la seta.
- **Limones pequeños** nuevos, impresos en 3D (`docs/fotos/limones_pequenhos/`): **42,6 mm** de ancho, **52,2 mm**
  de largo. Los **grandes** de siempre (`docs/fotos/limones_grandes/`): **50,9 mm** de ancho, **70,9 mm** de largo.
  Base para la clasificación por tamaño (consigna R1, dos cajones): umbral ~47 mm de ancho o ~61 mm de largo; el
  ancho de la caja de YOLO depende de cómo cuelgue el limón. `recorrido.py` sigue con `diametro_limon = 0.06`.


## 2026-12-21 — Limón grande / chico en el puente y la app, cámaras corridas y calibración estéreo sin tablero

- **Clasificación por tamaño** (`app/robot-bridge/vision_3d.py`): lado mayor de la caja de YOLO × (Z + 25 mm) / f, mediana de
  hasta 9 imágenes por limón (mínimo 3), sin cajas cortadas por el borde ni Z < 45 cm. `size` y `size_mm` en la telemetría,
  etiqueta sobre el video (chico en magenta) y en la lista de la app **0.17.0**. No cambia la cosecha. El lado mayor separa
  mejor que el menor o la diagonal (medido en 97 misiones grabadas). Corte 72 mm, sacado de las grabaciones del 2-3/12
  (cámaras corridas): provisorio. Pruebas: puente 178 OK (en la Pi), app compilada con pruebas y lint OK.
- **Las cámaras se movieron entre sí:** diferencia vertical tras rectificar 0 px en las fotos del 12/11, −8,5 px en las del
  2/12 y **+11,3 px** hoy (1867 puntos). El limón grande a ~1,3 m salía a 86 cm y "chico". El ajuste fino del 2-3/12 y la
  zona segura se midieron así; puede explicar parte de la variación de los agarres (sin confirmar).
- **Recalibrado sin tablero** (no había): intrínsecos y baseline del 12/11, y el giro relativo (−1,00°, −0,78°, +0,50°) por
  mínimos cuadrados con puntos SIFT de la escena → 0,17 px de mediana. Control con limones de medida conocida: chico
  46×48 mm (real 42,6×52,2), grande 53×67 (real 50,9×70,9). Supone que la distancia entre cámaras no cambió. En
  `vision_estereo/config/calibracion_mastil_20261221`, activa en la Pi (`camaras.yaml.antes_20261221`).
- **Resultado con el arbolito a ~83 cm:** grande 77 mm y chico 59 mm, 11 lecturas seguidas iguales. El verde no se detectó.
  A ~1,3 m el chico tenía confianza 0,29 (mínimo 0,40).
- **Puente y detector trabados al arrancar (Fast DDS):** el puente se arregló con `parar_vision.sh`, `fastdds shm clean` y
  `arrancar_pi.sh`. El detector y el localizador, no: esperaban `/dev/shm/fastrtps_port7009`, de **0 bytes** (creado 17:20,
  proceso cortado), que `fastdds shm clean` no borra. Receta: visión apagada, `fuser` para confirmar que nadie lo usa, y
  borrar el `fastrtps_port<N>` de 0-1 bytes y su `sem.fastrtps_port<N>_mutex`; después `~/scripts/vision.sh` (con la app
  abierta el puente cree que la visión sigue prendida y no la relanza).
- Respaldos en la Pi: `~/arturito-bridge-0.9.0/*.antes_tamano_20261221`.
- **App 0.17.0 instalada en el Poco** (18:13). El celular se conecta como Xiaomi (`2717`) y la regla udev solo tenía Google
  (`18d1`): línea nueva en `/etc/udev/rules.d/51-android.rules` y volver a enchufar. Falta verla en pantalla con la visión.
- **`/pi-sync`:** Pi en `581517a` (72 archivos; sin cambios en `ros2_ws/src` ni `firmware/`: nada compilado ni flasheado).
  `vigilar_agentes.sh` del 16/12 copiado al puente (`.antes_20261221`); sigue corriendo el viejo hasta el próximo arranque.
  `vision_estereo` pasado a la Pi con `git bundle` (sin push).
- Commits: recolector `2c35619`, `70d621b`, `581517a`; vision_estereo `5bf1022`. Sin push.
- **Batería en la app (18:18):** mostraba 11,51 y 12,71 V con 11,9 en el voltímetro de la caja. `/battery` durante 30 s: 24
  lecturas de ~12,03 V y 4 saltos a ~13,27 (× 0,959 = los dos valores de la app). Causa probable, sin confirmar: una sola
  muestra del ADC por lectura en la S3. Los saltos reiniciaban los 3 s del corte por batería baja. Arreglo en el puente
  (`battery_volts` en `ros_source.py`: mínimo entre la lectura y la mediana de 5; las bajadas pasan al instante), 180 pruebas
  OK, **sin copiar a la Pi**. La escala no se tocó: el 25/11 el tester dio 11,8 con 12,31 de la placa y hoy el voltímetro de
  la caja da 11,9 con 12,03; falta medir con el tester.
- **Noche, retomado:** `/verificar-robot` (pruebas, compilaciones y `colcon test` OK; fallas menores: dos PDF versionados de
  más de 5 MB y `ESTADO.md` en 80 líneas), `/pi-sync repo` (Pi en `52fc0aa`) y `ros_source.py` cargado en el puente (18:26,
  respaldo `ros_source.py.antes_20261221_bateria`). Todavía no se vio descartar un salto de batería en uso.
- **HC-SR04 izquierdo inválido:** 122 de 122 lecturas en NaN (ningún pulso de eco) con los otros dos bien. Más tarde, 71 de 71
  válidas (~1,13 m); no quedó anotado qué se tocó: si vuelve, mirar el conector y el divisor del GPIO 12.
- **Corriente de la pinza en la app (pedido del usuario):** `pruebas-esp32/20-brazo-coordinado` lee el ACS712 (GPIO 15) en una
  tarea propia (1 lectura por ms, media de 100 ms) y suma `ia=<A>` a `/brazo/estado`. Cero único por arranque con la pinza
  suelta 5 s y el agente conectado; si el ADC2 lee los ~480 mV de más (DTR inactiva), no hay cero y no se informa. El puente no
  cambió. App **0.18.1**: corriente en el renglón de "Apertura" (se tiene que ver mientras se mueve la barra), en el tablero y
  en las tareas; velocidad medida (odometría, solo avance) en Control del móvil y en las tareas de recolección.
- **WROOM flasheada (18:53, 12 V apagados):** `~/arturito-build/20261221_corriente/`. A 460800 el respaldo falló ("Corrupt
  data"); a 230400, bien (196 s), e igual al `homing_j1_8` esperado. Pinza suelta: −0,02 a 0,02 A. **Funciona en el robot**
  (usuario); no se anotaron los valores con limón.
- **Contexto:** la sesión del 21/12 llegó a ~274.000 tokens (arrancó en ~50.000), sobre todo por leer archivos enteros. `PENDIENTES.md`
  recortado a lo vigente (copia íntegra en `PENDIENTES_HISTORIAL.md`) y regla nueva en `AGENTS.md`.
- **Tracción sin girar (desde las 19:12, la primera falla de rueda de todo `bridge.log`):** en vivo, base armada y sin bloqueos, pedido
  de 4 y 11 cm/s, medido 0, `FALLA atasco` alternando derecha e izquierda. Con `firmware/base/scripts/probar_motores.py` (nuevo:
  comando `d`, 25 % fijo, sin flashear) tampoco giró ninguna. Firmware de la S3 comparado con el del 21/11: idéntico.
- **Vuelta atrás a pedido del usuario** (para descartar el firmware): WROOM con `homing_j1_8` y app 0.17.0 en el Poco. Lo nuevo queda en
  `main` (`e1afeff`), en `pruebas-esp32` (`830fc33`) y en la Pi (`20261221_corriente/`). Falta repetir la prueba de las ruedas.
- **Tracción arreglada (noche):** prueba nueva `pruebas-esp32/29-ruedas-s3` (S3 sin ROS, teclas por serie), cargada desde la Pi en
  0x10000: tampoco giraba, ni a 50 %, así que la falla estaba de la S3 para afuera. Era el **nodo flojo donde se unen los R_EN / L_EN de
  los dos IBT-2** (usuario, con el tester: EN ↔ nodo y nodo ↔ 38 con continuidad, EN ↔ 38 sin). Arreglado, giró con la prueba.
- Al volver a enchufar el USB, la S3 quedó muda (probable modo descarga): `esptool --after watchdog-reset read-mac` la arrancó.
- **Cargado después, 12 V apagados:** S3 `base_ros_20261121_sin_r`, WROOM `firmware_ros_corriente.bin` y app 0.18.1 en el Poco. Las dos
  placas con sesión; `ia` ≈ 0 con la pinza quieta. Falta confirmar la tracción con la app.
- **Buzzer sordo:** a las 22:18:38 avisó `enlace` por las dos placas y no escuchó más, con las dos publicando (el brazo no cortó sesión). Hilos
  trabados en futex, probable Fast DDS; no salió ni con SIGTERM. Registro en la Pi: `~/logs/buzzer_sordo_20261221.log`.
- **Buzzer con PWM por hardware:** sonaba áspero (PWM por software de `lgpio`). Con `chrt -f 20` mejoró; se pasó el I/O de IO27 a **IO13 (pin
  33)**: `dtoverlay=pwm,pin=13,func=4,clock=6144000` (con el reloj por defecto, 100 MHz, `failed to get clock rate`) y `buzzer-pwm.service`,
  que da el canal a `r2d2`. "Suena genial" (usuario). Comparación: `~/scripts/probar_buzzer_hw.py`. 7 pruebas OK. En el registro, 23:28:
  14 avisos de obstáculo y **una** emergencia; no quedó anotado qué bumpers se probaron.
- **Cortes de la S3:** la placa contaba 3 a las 22:24 y 11 a las 23:28; en el log del agente, 4 desde las 22:42 (el último, 23:07:56).

## 2026-12-22 — Brazo con paralelogramo, calibración con el ArUco (1,5 mm), agarre verificado y S3 que se destraba sola
Commits: `02a9f64`, `f4a9661`, `e1d6334` (este repo) y `437955b`, `bb88b9f`, `d703119` (`pruebas-esp32`).
- **Brazo reimpreso, paralelogramo 350/95:** cero de J2 corrido ~25°. Franja medida con el joystick (`limites_20261222_153132.csv`), reposo
  (3; 5,7; 63,4), alcance máximo 70 cm. Suite del puente adaptada (`.antes_20261222_paralelogramo` en la Pi).
- **Canasta:** botón «A la canasta» (app 0.18.2, `mission/arm_basket`). Primero (105,6; 8; 84), después **125,6** (usuario: bien). J1 pasa de
  108° solo plegado (J2 4-12, J3 ≥ 80), hasta 157. Pedido de 155 sin hacer: a 125° hay 8 cm al mástil (cinta), en 135-139 el modelo daba
  ~2,5. El botón va con los tres ejes a la vez (15 s); las misiones pliegan primero.
- **Homing sin cero:** a 5 y 8 °/s como con cero (antes 1,5, a tirones): 51 → 22 s. El flanco se toma despacio igual.
- **Cortes del homing y del joystick: era la red.** `LabEquiposMedicos` (2,4 GHz, canal 1, cargado) dejaba huecos de hasta 6 s, también desde la
  notebook. La app cancelaba el homing con **un** aviso perdido y el puente frenaba el joystick a los 0,22 s. App 0.18.3 (WifiLock de baja
  demora) y 0.18.4 (tolera ~1,8 s en el homing); puente: `HOME_LEASE` 2 s, `ARM_LEASE` 0,6 s (solo brazo). Red **`Galaxy`** (canal 11):
  12 ms típico. El Poco como hotspot no sirvió: sin datos de Tigo, y sin internet Tailscale no une.
- **Calibración con el ArUco 11 de la pinza** (33,6 mm; 13 cm detrás y 11 al costado del centro de la pinza): `aruco_poses.py`, `aruco_sesion.py`
  (Pi, visión prendida) y `aruco_ajuste.py`. Resuelve a la vez geometría, cámara → brazo y giro entre cámaras. 1.ª, 27 poses: **1,3 mm** (el 2/12,
  25). 2.ª, con el soporte fijado, 35 poses: 1,5 mm, peor 2,8. J2 gira +4 a 7 %, J3 −4 %, J1 lo que marca (el 8 % de más era a ojo).
  **Con J3 > 75° el antebrazo baja menos** (1,2° a 85, 7,3° a 98): ¿tope o flexión? sin ver. Resultados en `aruco_calib_20261222{,b}/`.
- **Las cámaras se corrieron entre sí** 3,5 px desde el 21/12 y ~2 más entre las 20:02 y las 20:40; reiniciar la visión cambia ~0,5. Soporte
  fijado por el usuario a la noche. Calibraciones `calibracion_mastil_20261222` y `…22b` (vigente).
- **Ajuste fino, 3 limones** (`ajuste_app_20261222_aruco.csv`): coinciden en ±0,4 / 0,1 / 0,5 cm. Después, viendo dos agarres, el usuario pidió
  2 cm más adentro y 1,5 a la derecha: **−0,7 adelante, −0,6 izquierda, +0,4 arriba cm**. Fuera las correcciones viejas de altura (0,718; 1,43).
- **Recolector:** 21:26, completo, cortado a la vuelta por la S3 muda; 22:30, dos; **22:33, 1 de 1 en la canasta, verificado, 90 s**. Entrada en 2
  tramos (eran 8 de 2,5 cm: a pulsos).
- **La marca en cada agarre** (`gripper_marker.py`, antes del último tramo; las tres tareas): modo «medir». Tres agarres: 2,1 / 1,8 / 1,9 mm.
- **J2 pegada al subir:** «Brazo al reposo» a vel 1 cortó 6 veces («no sigue la trayectoria»); a 0,5 llegó, con J2 quieta 1,2 s. Botón a 0,5.
  `probar_ff_j2.py`: prealimentación − de 22/8 a 35/25, despega en 0,68 s y no 1,28 (una medición de cada una). Ganancias sin tocar.
- **S3 muda dos veces** (18:24 y 21:28): 0 bytes por el USB, sin desconexión en el kernel, relanzar el agente no alcanza. Causa probable (código de
  HWCDC): apaga la interrupción de transmitir y la rehabilita una sola vez. Firmware nuevo: la reactiva cada 2 s sin agente y, con 10 s sin enlace
  **y la seta apretada 2 s**, se reinicia. 21 pruebas. **Sin confirmar en una falla real.** Cortes de enlace: 19 en 3 h, varios con el brazo quieto.
- **ROS trabado en la Pi:** `/dev/shm/fastrtps_port7019` de 0 bytes (de una lectura mía cortada con KILL) dejó colgados al detector y a todo nodo
  nuevo. Borrarlo lo resolvió. Leer estado con un script de `rclpy`, no con `ros2 topic echo`.
- **Flasheado a la noche:** S3 `~/firmware/base_ros_20261222_usb`, WROOM `20261222_paralelogramo/firmware_ros_ff_j2.bin`. Suite del puente: 187 OK.
- Tracción con la app y nodo de los EN: bien y firme (usuario).
