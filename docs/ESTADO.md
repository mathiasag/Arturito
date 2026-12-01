# Estado actual (al 2026-12-01)

Foto del estado (cada `/cerrar`). Historia: `BITACORA.md`; plan hasta la demo del **viernes 4/12**: `PENDIENTES.md`.

## Avance
- **1/12, estabilizando para la demo:** **Rodear árbol 3 de 3** en 4 paradas (12:26), sin cortes del brazo: zona
  segura, parada a 61 cm, lidar que se corrige solo, plegado a 63 lento y homing de J1 a 8 °/s. Falla ~2 de 5 primeros
  intentos (ramas que frenan la pinza, limón que se cae): los salva el 2.º. Para la demo: despejar ramas y hojas.
- **Riesgos:** alimentación del brazo (con el power bank descargado los tres motores dejaron de moverse; usar la
  fuente de 27 W para la Pi); enlace USB de la S3 (2 veces el 30/11; el 1/12 se cayó el agente: datos "vencidos" en
  la app, relanzar `~/scripts/agente_base.sh`); correa de J1; visión al sol sin probar.
- **J1-J3 no se mueven a mano** (reductoras duras, rompe lo impreso): joystick o `j`, en pasos cortos.
- **Buzzer (H8):** `nodo_buzzer` probado sin el buzzer (GPIO 27); falta oírlo. Guía de la demo: `checklist_demo.html`.
- **Pi sincronizada (1/12):** el puente y `punta.py` iguales a los repos (commits del 1/12, con push).

## Brazo (WROOM, `pruebas-esp32/20-brazo-coordinado`, env `ros`)
- En la WROOM `~/arturito-build/20261201_homing_j1_8/firmware_ros_homing_j1_8.bin` (app en 0x10000; serie para
  `punta.py`: `brazo20_serie_homing_j1_8.bin`; respaldo: `respaldo_wroom_20261201_antes.bin`, flash completa).
  **No flashear `firmware/brazo`.** Flashear con 12 V apagados y el puerto libre (puente y agente del brazo
  parados; `pkill -f "^python3 punta.py"` no: cerrarlo con `salir`).
- **J1:** abierto hasta 111° (`J1_MAX_NORMAL`; joystick y `mv` hasta 108, toca el mástil en ~110); plegado hasta 130.
  `arranquePct` 45, `sinCuentasMs` 300, `atascoDuty` 50.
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
- **Ajuste fino** (`ajuste_agarre.json`, 11 puntos del 30/11): +8,0 adelante, ~+5,5 izquierda, +3,6 arriba.
- "Ir frente al limón", la entrada, el arranque y "a la canasta" a media velocidad (`CON_CARGA`). Agarre ~58 s.
- Alcance: limones de 33 a ~64 cm del piso; con el limón a 55-60 cm de J1 llega hasta ~33 cm del piso.
- Cámara (TF del 12/11, 9 puntos, ~22 mm): 13,8° hacia abajo, mira a la izquierda (90,6°).

## Recolector y Rodear árbol (`app/robot-bridge/collection_mission.py`, en la Pi)
- **Recolector:** arranca con el lidar a 32–34 cm de la maceta → escaneo → por limón reubica la base a **55 cm de J1**
  (zona 53–58) → brazo al reposo y vuelta al origen (marcha atrás sin sensor atrás).
- **Rodear árbol:** lidar 25-40 cm al arrancar; en cada parada se corre solo a **32-34** (1 reintento). Paradas cada 90°
  en arco. Saltea a > 85 cm de J1, del otro lado del tronco (centro según la visión) y **fuera de la zona segura**
  (`ZONA_SEGURA_*`; altura al escanear, distancia y ángulo antes del agarre). Se reubica a **61 cm** (58,5-63,5).
- Escaneo: profundidad en el 60 % de las imágenes. Verificación con reintento (`PICK_TRIES` 2). Antes de cada
  movimiento espera al brazo quieto. `bridge.log`: comandos al brazo (`brazo << ...`) y cortes (`brazo >> ...`).

## TFmini-S (lidar lateral izquierdo)
- Verde TX → WROOM GPIO 13, rojo 5 V, negro GND. `/range/lidar_izq` (10 Hz, NaN si inválido).
- 14 cm del suelo, **19,1 cm adelante y 13 cm a la izquierda de J1**. Lectura ≈ D − 27,3 cm (D = J1 → eje del árbol).

## App Arturito y puente (`app/`)
- **App 0.15.9** en el Poco X6 Pro (siempre horizontal, pantalla siempre encendida); 0.15.3 en la Xiaomi Pad 5.
  Modos: manual | Recolector | Recolección | Rodear árbol. adb: `~/Android/Sdk/platform-tools/adb` (USB en "Transferencia de archivos").
- Conexión por Tailscale `http://100.116.96.71:18006`; clave en `~/arturito-bridge-0.4.0/data/.connection-token`.
- **Puente** en la Pi `~/arturito-bridge-0.9.0` (Python `~/arturito-bridge-0.4.1/.venv`, datos `~/arturito-bridge-0.4.0/data`),
  arranca solo al prender la Pi (y toma el puerto del brazo: pararlo para usar `punta.py`). **Cargar un cambio:** copiar
  el archivo (guardar el viejo `.antes_*`), `pkill -f "^/home/r2d2/arturito-bridge-0.4.1/.venv/bin/python run_pi.py"` y
  `arrancar_pi.sh`. Informes: `data/missions/*.json` (hora UTC).
- Homing de la app: canasta → J1 a 100° plegado → intermedio → reposo. Solo brazo y homing no exigen el HC-SR04 del
  frente ni los bumpers. Corta el brazo si J1 aprieta su final de carrera con el encoder > 6°.
- Suite del puente: 155 OK (2 salteadas sin `punta.py`). En la Pi: rsync a `/tmp/puente_pruebas` y
  `~/arturito-bridge-0.4.1/.venv/bin/python -m unittest discover -s tests`.

## Base (S3, `firmware/base`)
- En la S3 `~/firmware/base_ros_20261121_sin_r` (env `ros`). Si deja de publicar con el USB presente: 12 V apagados,
  `esptool --before default-reset --after hard-reset chip-id` (`~/venvs/esptool`) y `bash ~/scripts/agente_base.sh`.

## Visión (repo `HecVelaz/vision_estereo`, `671ac3b`, igual en la Pi y en GitHub)
- `bash ~/scripts/vision.sh` (la lanza el puente a pedido); apagar con `~/vision_estereo/scripts/parar_vision.sh`.
- Cámaras sincronizadas, 640×480 a 10 FPS. Detector v4, ~3 img/s. Profundidad **0,40-1,15 m**. Una hoja delante del
  limón, dentro de la caja, gana. Foto de la cámara: `/yolo/left/image_annotated` (bgr8).
- En la Pi `ros2 topic echo` se cuelga seguido: `timeout -k 2 8` y `FASTDDS_BUILTIN_TRANSPORTS=UDPv4
  ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`. `pkill -f` siempre con patrón anclado (y que no se encuentre a sí mismo).

## Pi 5
- `r2d2@100.116.96.71` (Tailscale `r2d2-desktop`). **Fuente oficial de 27 W** (con el power bank bajo se apaga y el
  brazo pierde fuerza). `.bashrc` sin ROS: para `punta.py`, `source /opt/ros/jazzy/setup.bash` y el `export` de arriba.
