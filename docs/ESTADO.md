# Estado actual (al 2026-12-21)
Foto del estado. Historia: `BITACORA.md`; plan: `PENDIENTES.md`; presentación final **recalendarizada, fecha a confirmar** (16/12).
## Avance
- **21/12: NO usar Recolector, Hilera ni Rodear árbol hasta rehacer el ajuste fino:** el del 3/12 (y la zona segura) se
  midió con las cámaras corridas una respecto de la otra; hoy se recalibró el estéreo (abajo, "Visión").
- **21/12: limón grande / chico** en el puente y la app; solo informativo, sin ver en pantalla. **Corriente de la pinza:** instalada (WROOM y app 0.18.1).
- **21/12 noche: tracción arreglada** (nodo flojo de los EN de los IBT-2, GPIO 38; giró con la prueba 29). Falta probarla con la app y fijar el nodo.
- **Riesgos:** **la Pi se cae seguido** (3/12: puente colgado o muerto, visión trabada al relanzarla, S3 muda, WROOM
  sin sesión; recuperación en "App y puente"); cortes de la S3 moviendo el brazo; correa de J1; visión al sol sin probar. Sin ArUco.

## Brazo (WROOM, `pruebas-esp32/20-brazo-coordinado`, env `ros`)
- En la WROOM `~/arturito-build/20261221_corriente/firmware_ros_corriente.bin` (0x10000, 230400 baudios; anterior en
  `20261201_homing_j1_8/`). **No flashear `firmware/brazo`.** Con 12 V apagados y el puerto libre.
- **J1:** abierto hasta 111° (joystick y `mv` hasta 108; toca el mástil en ~110); plegado hasta 130. Un `mv` con J1 < 3°
  se rechaza ("Fuera de rango"): el puente usa J1 ≥ 3.
- **Franja** (`limites_20261130_183011`): abajo 56 → 18 · 61,5 → 21 · 70,5 → 28 · 75,6 → 34,5; arriba 55 → 71,7 ·
  62 → 79,4 · 70,3 → 89,5. `FRANJA_HOLGURA` 1,5°.
- **Plegado / canasta:** J2 46,7 y J3 63 (tramo "plegar" a `vel 0.25`); `CANASTA` (130, 46,7, 63).
- Homing: J3, J2 y J1 (cero a 8 °/s; si J2 < 6,5°, el puente la sube antes). **Destrabar:** "Brazo al reposo" en la app.

## Agarre (`punta.py`, en la Pi `~/scripts/20-brazo-coordinado/tools`)
- **De frente, horizontal** (`ENTRADA_ABAJO_MM` 0; la entrada desde abajo quedó en el código, apagada). "Ir frente al
  limón" a `vel 0.35`, "entrar de frente" de a 2,5 cm a `vel 0.25`; antes de cerrar espera las 3 articulaciones firmes.
- **Ajuste fino, VENCIDO: rehacer** (`resultados/ajuste_agarre.json`, 3/12 14:26, 9 puntos): **adelante −2,1, izquierda +2,0, arriba
  +4,1 cm** (error típico ±2,4 / ±0,7 / ±0,9). Viejos en `ajuste_viejo/`. Puntos nuevos: `~/fotos_aruco/ajuste_app.py
  limon` → centrar con la app → `pinza`; `fin` calcula sin aplicar (con el entorno UDPv4 + LOCALHOST del puente).
- Modelo de la punta: `cinematica.py` + `resultados/modelo_biela.json` (brazo 35, antebrazo 32,8 cm).

## Recolector, Rodear árbol e Hilera (`app/robot-bridge/collection_mission.py`)
- Arrancan con el lidar a **20-60 cm** de la maceta y se corren solos a **32-34**; escaneo de **8 s** como mínimo.
- **Los tres paran a 55 cm de J1** (punto de agarre; zona 53-58), se reubican hasta 2 veces más si quedó afuera.
- **Zona segura** (Rodear e Hilera, en la visión): **45-62 cm**, 8-51° adelante de J1, 32,6-56,2 cm del piso. La regla
  "la pinza no pasa del tronco" va con el **punto de agarre**.
- **Hilera:** troncos a 80 cm (`ROW_SPACING_MM`), el primero a la izquierda, arranca con el lidar al medio de la
  maceta 1. Entre árboles va por la **línea de la hilera** (pose del árbol 1 tras el lidar), para 20 cm antes, **busca
  la maceta** de a 5 cm y se pone al medio; si la pierde al corregir, retrocede 15 cm y la busca otra vez. **Dos
  escaneos por árbol** (el 2.º 20 cm más adelante). Limones a < 30 cm del tronco a lo largo de la hilera. Vuelve por
  la derecha (~1,4 m libres).
- Verificación con reintento (`PICK_TRIES` 2). `bridge.log`: comandos (`brazo << ...`) y cortes (`brazo >> ...`);
  informes en `data/missions/*.json` (UTC) y grabación por misión (`.db3`: `/yolo/detecciones`, `/limon/todos`, odom).
- **Batería:** corta si sigue < 10,5 V 3 s o al instante < 9,9 V (`control_gate.battery_low`). La S3 da saltos falsos de
  +1,24 V que reiniciaban esos 3 s: arreglo cargado en el puente el 21/12. Escala 0,959 en duda: guiarse por el valor más bajo.

## TFmini-S (lidar lateral izquierdo)
- Verde TX → WROOM GPIO 13, rojo 5 V, negro GND. `/range/lidar_izq` (10 Hz). Lectura ≈ D − 27,3 cm (D = J1 → eje
  del árbol). Macetas 2 y 3: 21 cm a 14 cm del piso (MEDIR). Posición en `CONEXIONES.md`.

## ACS712 (corriente del servo de apertura) · instalado
- `ia=<A>` en `/brazo/estado`, media de 100 ms; WROOM GPIO 15. ~4,5 A con limón, ~0 quieta (5/12). Escala de 30 A: MEDIR.
- Cero: una vez por arranque, pinza suelta 5 s y agente conectado; sin cero falta `ia` y la app muestra "— A".

## App Arturito y puente (`app/`)
- **App 0.18.1** (versionCode 50) en el Poco X6 Pro (adb en `~/Android/Sdk/platform-tools`; "no permissions": `adb kill-server`).
- Conexión por Tailscale `http://100.116.96.71:18006` (clave en `~/arturito-bridge-0.4.0/data/.connection-token`),
  **con el celular en el mismo hotspot que la Pi**: por Internet van 184 ms y el puente corta el mando a los 3 s.
- **Puente** en la Pi `~/arturito-bridge-0.9.0` (Python `~/arturito-bridge-0.4.1/.venv`, datos `~/arturito-bridge-0.4.0/data`),
  arranca solo. **Cargar un cambio:** copiar (guardar el viejo `.antes_*`), `pkill -f
  "^/home/r2d2/arturito-bridge-0.4.1/.venv/bin/python run_pi.py"` y `cd ~/arturito-bridge-0.9.0 && (nohup ./arrancar_pi.sh &)`
  (por ssh no vuelve). En la Pi, los archivos del puente son los de `82955be` (21/12).
- Suite del puente: **180 OK** (21/12), en la Pi (el `.venv` local es de Windows).
- **"TOO_OLD" / "NOT_FRESH" en la app** = dato viejo de la base (no batería baja). Agentes caídos: los relanza
  `vigilar_agentes.sh` (`~/logs/vigilar_agentes.log`). A mano: `pgrep -af micro_ros_agent`; si no está el de la S3,
  `bash ~/scripts/agente_base.sh`; si está y no llega nada: 12 V apagados, `~/venvs/esptool/bin/esptool --port
  /dev/serial/by-id/usb-Espressif* --before default-reset --after hard-reset chip-id`, matar y relanzar el agente.
- **Visión trabada / "video en espera":** `parar_vision.sh`, `fastdds shm clean` (y puertos vacíos: bitácora 21/12) y que la prenda el puente (entrar y
  salir del control manual). Lanzada a mano, el puente cree que se está apagando. **Brazo sin `/brazo/estado`:**
  relanzar su agente. **Puente muerto o colgado:** relanzarlo (comando de `arrancar_pi.sh`) o reiniciar la Pi.
- **Buzzer:** IO13 (pin 33), PWM por hardware (README de `mision`). Si queda sordo: `pkill -KILL` del nodo y relanzarlo.
- **Base (S3):** en la S3 `~/firmware/base_ros_20261121_sin_r`. `BATERIA_BAJA` a 10,5 V es solo aviso (no frena).

## Visión (repo `HecVelaz/vision_estereo`)
- **Calibración `calibracion_mastil_20261221`, sin tablero** (falta control con cinta). Tamaño: lado mayor de la caja, corte
  72 mm (`vision_3d.py`, MEDIR): a ~83 cm grande 77, chico 59. Lejos (> 1,16 m) la distancia y el tamaño salen falsos.
- La lanza el puente a pedido; apagar con `~/vision_estereo/scripts/parar_vision.sh`. 640×480 a 10 FPS, detector v4
  ~3 img/s, profundidad 0,40-1,15 m.
- En la Pi `ros2 topic echo` se cuelga seguido: `timeout -k 2 8` y `FASTDDS_BUILTIN_TRANSPORTS=UDPv4
  ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` (dominio 0). `pkill -f` siempre con patrón anclado.
## Pi 5
- `r2d2@100.116.96.71` (Tailscale `r2d2-desktop`). **Fuente oficial de 27 W.** Copia del repo en `52fc0aa` (21/12) más `mision` al día.
- **Red: hotspot del iPhone de Mathias** (prioridad 20), prendido antes que la Pi (si no, el puente en 127.0.0.1).
