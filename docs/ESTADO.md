# Estado actual (al 2026-12-22)
Foto del estado. Historia: `BITACORA.md`; plan: `PENDIENTES.md`; presentación final **recalendarizada, fecha a confirmar** (16/12).
## Avance
- **22/12: el Recolector cosecha de nuevo:** 1 de 1 en la canasta, verificado, 90 s (22:33). Brazo con paralelogramo nuevo, calibrado con el ArUco.
- **Rodear árbol e Hilera: sin probar** con el brazo y la calibración nuevos.
- **Riesgos:** la S3 se queda muda (firmware nuevo, sin confirmar); soporte de las cámaras (se corrió dos veces); red; visión al sol sin probar.

## Brazo (WROOM, `pruebas-esp32/20-brazo-coordinado`, env `ros`)
- Cargado: `~/arturito-build/20261222_paralelogramo/firmware_ros_ff_j2.bin` (0x10000, 230400). **No flashear `firmware/brazo`** ni los anteriores
  al 22/12 (otra geometría). 12 V apagados, brazo **en reposo** (pierde el cero) y agente cerrado con TERM.
- **Reposo** (3; 5,7; 63,4). **Canasta** (125,6; 8; 84). J1 3-108; hasta 157 solo plegado (J2 4-12, J3 ≥ 80): no conoce el mástil.
- J2 3-47; J3 según la franja (`FRANJA_ARRIBA`: 86,5 con J2 en 8); alcance ≤ 70 cm; muñeca ≥ 7 cm sobre la tapa con J1 ≥ 53,5.
- **Homing:** ~22 s. **Nunca con el brazo en la canasta**: antes, «Brazo al reposo».
- Control: P de posición + PI de velocidad (0,549 / 4,0) + prealimentación, 100 Hz. Topes 30 / 20 / 20 °/s.
- Sacarlo sin la app: `python3 ~/scripts/brazo_al_reposo.py` (plan) y `--mover` (media velocidad).

## Calibración y agarre (`tools/`, en la Pi `~/scripts/20-brazo-coordinado/tools`)
- **ArUco 11 en la pinza:** `aruco_poses.py` → `aruco_sesion.py pasos_aruco.json` (Pi, en `~/fotos_aruco`; visión prendida, zona libre, seta) →
  `aruco_ajuste.py`. Vigente: `resultados/aruco_calib_20261222b` (35 poses, 1,5 mm). **Si se mueve una cámara o la marca, repetir.**
- Salen de ahí `modelo_biela.json`, `camara_brazo_aruco.json` y la calibración estéreo. Altura del piso = 255 mm + z.
- **Ajuste fino** (`ajuste_agarre.json`, 22:33): −0,7 adelante, −0,6 izquierda, +0,4 arriba cm. Puntos nuevos: `~/fotos_aruco/ajuste_app.py limon` →
  centrar con la app → `pinza` (con `AJUSTE_SESION`). Después de cambiarlo, reiniciar el puente.
- **Marca en cada agarre** (`gripper_marker.py`): `ARTURITO_ARUCO` = `medir` (hoy) o `corregir` (5-30 mm; con más, no entra). En `bridge.log`:
  `[marca: …]`; van 2,1 / 1,8 / 1,9 mm.
- Entrada de frente en 2 tramos (`PASO_ENTRADA` 100). Cerrada: `pz 1200`.

## Recolector, Rodear árbol e Hilera (`app/robot-bridge/collection_mission.py`)
- Arrancan con el lidar a **20-60 cm** de la maceta y se corren solos a 32-34; escaneo de 8 s. Paran a **55 cm de J1** (zona 53-58).
- **Zona segura** (Rodear e Hilera, en la visión): 45-62 cm, 8-51° adelante de J1, 32,6-56,2 cm del piso. Es del ajuste viejo: revisar.
- **Hilera:** troncos a 80 cm, el primero a la izquierda; busca la maceta con el lidar; dos escaneos por árbol; vuelve por la derecha (~1,4 m).
- Verificación con reintento (`PICK_TRIES` 2). Informes en `data/missions/*.json` (UTC) y grabación `.db3` por misión.
- **Batería:** corta si sigue < 10,5 V 3 s o al instante < 9,9 V. Escala 0,959 en duda.

## Base (S3)
- Cargado: `~/firmware/base_ros_20261222_usb`. Tracción y nodo de los EN: bien. `BATERIA_BAJA` a 10,5 V es solo aviso.
- **Muda («datos vencidos», `BUMPERS_TOO_OLD`):** esperar 10 s; si no vuelve, **apretar la seta 10-15 s** (se reinicia sola) y seguir con «Brazo al
  reposo» (el brazo conserva el cero). Último recurso, 12 V apagados: `esptool --chip esp32s3 --after watchdog-reset chip-id` y
  `~/scripts/agente_base.sh`. Anotar cuál funcionó.

## App y puente (`app/`)
- **App 0.18.4** (versionCode 53) en el Poco X6 Pro. `http://100.116.96.71:18006` (clave en `~/arturito-bridge-0.4.0/data/.connection-token`).
- **Red `Galaxy`** en la Pi (prioridad 30) **y en el celular**, con datos móviles. Cambiar: `ssh -t … 'sudo bash ~/scripts/cambiar_wifi.sh <red>'`
  (vuelve sola si queda sin internet). Si están en redes distintas, va por un relay y corta. El laboratorio no sirve para mover el brazo.
- **Puente** en `~/arturito-bridge-0.9.0` (Python `~/arturito-bridge-0.4.1/.venv`). **Cargar un cambio:** copiar (guardar `.antes_*`), `pkill -f
  "^/home/r2d2/arturito-bridge-0.4.1/.venv/bin/python run_pi.py"` y `(nohup ./arrancar_pi.sh &)`. Suite: **187 OK** (en la Pi).
- La visión se prende con la pantalla Visión y se apaga 30 s después de salir (o `~/scripts/vision.sh`).
- **Agentes:** los relanza `vigilar_agentes.sh`. **Buzzer:** IO13; si queda sordo, `pkill -KILL` del nodo y relanzarlo.
- **TFmini-S:** `/range/lidar_izq`, lectura ≈ D − 27,3 cm (macetas 2 y 3: 21 cm de diámetro a 14 cm del piso, MEDIR). **ACS712:** `ia` en `/brazo/estado`, ~4,5 A con limón; escala MEDIR.

## Visión (repo `HecVelaz/vision_estereo`)
- **Calibración `calibracion_mastil_20261222b`.** Control: desnivel de la marca < 1 px. Tamaño (corte 72 mm) sin controlar con cinta.
- 640×480, detector v4 ~3 img/s, profundidad 0,40-1,15 m. Apagar: `~/vision_estereo/scripts/parar_vision.sh`.
- **ROS trabado al crear un nodo:** `fastdds shm clean` y borrar el `/dev/shm/fastrtps_port<N>` (sin `_el`) de 0 bytes. No cortar con KILL.
- `ros2 topic echo` se cuelga: usar `rclpy` con `FASTDDS_BUILTIN_TRANSPORTS=UDPv4 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`.
## Pi 5
- `r2d2@100.116.96.71` (Tailscale `r2d2-desktop`), fuente oficial de 27 W. La copia del repo es de `414496b` (21/12); lo del 22/12 se copió archivo
  por archivo al puente, a `~/scripts` y a `~/firmware`: falta `/pi-sync`.
