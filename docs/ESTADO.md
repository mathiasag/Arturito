# Estado actual (al 2026-12-01)

Foto del estado (cada `/cerrar`). Historia: `BITACORA.md`; plan hasta la demo del **viernes 4/12**: `PENDIENTES.md`.

## Avance
- **1/12, estabilizando para la demo:** **Rodear árbol 3 de 3** en 4 paradas (12:26), sin cortes del brazo: zona
  segura, parada a 61 cm, lidar que se corrige solo, plegado a 63 lento y homing de J1 a 8 °/s. Falla ~2 de 5 primeros
  intentos (ramas que frenan la pinza, limón que se cae): los salva el 2.º. Para la demo: despejar ramas y hojas.
  Tarde: entrada **desde abajo** (3 de 3 con `punta.py`) y **Recolector completo con todo lo nuevo: anduvo**.
- **Riesgos:** alimentación del brazo (con el power bank descargado los tres motores dejaron de moverse; usar la
  fuente de 27 W para la Pi); enlace USB de la S3 (2 veces el 30/11; el 1/12 se cayó el agente: datos "vencidos" en
  la app, relanzar `~/scripts/agente_base.sh`); correa de J1; visión al sol sin probar.
- **Buzzer (H8):** suena (1/12; VCC pin 17, GND 9, I/O 13 = GPIO 27), también con un HC-SR04 a < 20 cm. Lo lanza
  `arrancar_pi.sh` (log `~/logs/buzzer.log`). Guía: `checklist_demo.html`; lista hasta el viernes: página "Puesta a punto".

## Brazo (WROOM, `pruebas-esp32/20-brazo-coordinado`, env `ros`)
- En la WROOM `~/arturito-build/20261201_homing_j1_8/firmware_ros_homing_j1_8.bin` (app en 0x10000; serie para
  `punta.py`: `brazo20_serie_homing_j1_8.bin`; respaldo: `respaldo_wroom_20261201_antes.bin`, flash completa).
  **No flashear `firmware/brazo`.** Flashear con 12 V apagados y el puerto libre (puente y agente del brazo
  parados; `pkill -f "^python3 punta.py"` no: cerrarlo con `salir`).
- **J1:** abierto hasta 111° (`J1_MAX_NORMAL`; joystick y `mv` hasta 108, toca el mástil en ~110); plegado hasta 130.
- **Franja** (`limites_20261130_183011`): abajo 56 → 18 · 61,5 → 21 · 70,5 → 28 · 75,6 → 34,5 (80: 57,5 viejo);
  arriba 55 → 71,7 · 62 → 79,4 · 70,3 → 89,5. J3 firme hasta q3 − q2 = −34. `FRANJA_HOLGURA` 1,5°.
- **Plegado / canasta:** J2 46,7 y **J3 63** (1/12; 64 empujaba a J2 y el firmware la cortaba; se traba en 66,2);
  plegado desde J3 62. `CANASTA` (130, 46,7, 63). El tramo J3 50 → 63 va aparte ("plegar") a `vel 0.25` (`VEL_TRAMO`).
  Salida de la canasta: joystick y, si no, `mv` plegado con J1 sola.
- Finales de carrera solo en el homing. Homing: J3, J2 y al final J1 (J1 espera quieta a las otras dos). **J1 con cero
  busca a 8 °/s** (1/12; a 3 iba a pulsos); el último 1,5° y el 1.er homing sin cero, a 1,5 °/s (sigue a pulsos).
- Sin cero y lejos de los finales de carrera: `zq <q1> <q2> <q3>` por `/brazo/comando` y después el homing.

## Agarre
- **Modelo de la punta:** `cinematica.py` + `resultados/modelo_biela.json` (brazo +11,7°, antebrazo reajustado;
  17 mm de error; recalibrar con `tools/calibrar_biela.py`). Largos: brazo 35, antebrazo 32,8 cm.
- **Ajuste fino** (`ajuste_agarre.json`, 11 puntos del 30/11): +8,0 adelante, ~+5,5 izquierda, +3,6 arriba. Lo que
  hace falta adelante crece ~+0,55 cm por cm de distancia (sin aplicar: después de la demo).
- **Entrada desde abajo** (`punta.py`, 1/12): meta 6 cm atrás (`ABAJO_ATRAS_MM`), 8 cm abajo (`ENTRADA_ABAJO_MM`) y
  sube vertical. A < ~55 cm de J1 no hay plan: "no se puede agarrar desde abajo" y saltea (sin probar de frente).
- "Ir frente al limón", entrada, arranque y canasta a media velocidad (`CON_CARGA`). Agarre ~58 s; 33-64 cm del piso.
- Cámara (TF del 12/11, 9 puntos, ~22 mm): 13,8° hacia abajo, mira a la izquierda (90,6°).

## Recolector y Rodear árbol (`app/robot-bridge/collection_mission.py`, en la Pi)
- **Los dos modos:** arrancan con el lidar a **20-60 cm** de la maceta y se corren solos a **32-34** (2 reintentos);
  escaneo de **8 s** como mínimo (la app manda 3).
- **Recolector:** escaneo → por limón reubica la base a **55 cm de J1** (zona 53–58) → brazo al reposo y vuelta al
  origen (marcha atrás sin sensor atrás).
- **Rodear árbol:** paradas cada 90° en arco. Saltea a > 85 cm de J1, del otro lado del tronco (centro según la
  visión) y **fuera de la zona segura** (`ZONA_SEGURA_*`: visión 52-58 cm, 8-51°, 32,6-56,2 cm de alto; la altura al
  escanear, el resto antes del agarre). Se reubica a **61 cm** (59,5-62,5), mirando dónde queda el limón de verdad.
- Escaneo: profundidad en el 60 % de las imágenes. Verificación con reintento (`PICK_TRIES` 2). Antes de cada
  movimiento espera al brazo quieto. `bridge.log`: comandos al brazo (`brazo << ...`) y cortes (`brazo >> ...`).

## TFmini-S (lidar lateral izquierdo)
- Verde TX → WROOM GPIO 13, rojo 5 V, negro GND. `/range/lidar_izq` (10 Hz, NaN si inválido).
- 14 cm del suelo, **19,1 cm adelante y 13 cm a la izquierda de J1**. Lectura ≈ D − 27,3 cm (D = J1 → eje del árbol).

## App Arturito y puente (`app/`)
- **App 0.15.9** en el Poco X6 Pro (horizontal, pantalla siempre encendida; adb `~/Android/Sdk/platform-tools/adb`).
- Conexión por Tailscale `http://100.116.96.71:18006`; clave en `~/arturito-bridge-0.4.0/data/.connection-token`.
- **Puente** en la Pi `~/arturito-bridge-0.9.0` (Python `~/arturito-bridge-0.4.1/.venv`, datos `~/arturito-bridge-0.4.0/data`),
  arranca solo al prender la Pi (y toma el puerto del brazo: pararlo para usar `punta.py`). **Cargar un cambio:** copiar
  el archivo (guardar el viejo `.antes_*`), `pkill -f "^/home/r2d2/arturito-bridge-0.4.1/.venv/bin/python run_pi.py"` y
  `arrancar_pi.sh`. Informes: `data/missions/*.json` (hora UTC).
- Homing de la app: canasta → J1 a 100° plegado → intermedio → reposo (no exige HC-SR04 ni bumpers).
- Suite del puente: 157 OK; en la Pi, rsync a `/tmp/puente_pruebas` y el `.venv` con `-m unittest discover -s tests`.

## Base (S3, `firmware/base`)
- En la S3 `~/firmware/base_ros_20261121_sin_r` (env `ros`). Si deja de publicar con el USB presente: 12 V apagados,
  `esptool --before default-reset --after hard-reset chip-id` (`~/venvs/esptool`) y `bash ~/scripts/agente_base.sh`.

## Visión (repo `HecVelaz/vision_estereo`, `671ac3b`, igual en la Pi y en GitHub)
- `bash ~/scripts/vision.sh` (la lanza el puente a pedido); apagar con `~/vision_estereo/scripts/parar_vision.sh`.
- 640×480 a 10 FPS, detector v4 ~3 img/s, profundidad **0,40-1,15 m** (una hoja delante del limón gana).
- En la Pi `ros2 topic echo` se cuelga seguido: `timeout -k 2 8` y `FASTDDS_BUILTIN_TRANSPORTS=UDPv4
  ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`. `pkill -f` siempre con patrón anclado (y que no se encuentre a sí mismo).
  Si el puente se traba al arrancar (`rclpy.create_node`): `parar_vision.sh`, `fastdds shm clean` y `arrancar_pi.sh` (o reiniciar la Pi).

## Pi 5
- `r2d2@100.116.96.71` (Tailscale `r2d2-desktop`). **Fuente oficial de 27 W** (con el power bank bajo se apaga y el
  brazo pierde fuerza). `.bashrc` sin ROS: para `punta.py`, `source /opt/ros/jazzy/setup.bash` y el `export` de arriba.
