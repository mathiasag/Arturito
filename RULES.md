# RULES.md — vision_estereo

**Hablar siempre en castellano** (rioplatense, como el usuario). Nunca pasar al inglés.

## 1. Proyecto
Visión estéreo del robot recolector de limones "Arturito R2D2" (repo hermano: `~/Documentos/recolector_de_frutas`,
que tiene el contexto general del robot en su `RULES.md`). Este repo: dos cámaras Raspberry Pi Camera Module 3
NoIR (IMX708) en una Pi 5 con ROS 2 Jazzy → rectificación → disparidad BM → YOLO (NCNN) → `/limon/posicion`
(`PointStamped`, metros, marco óptico RECTIFICADO de la cámara izquierda). Estructura y uso de cada script: `README.md`.

## 2. Dónde corre cada cosa
- **Todo corre en la Pi** (`ssh r2d2@100.116.96.71`, Tailscale `r2d2-desktop`; en la LAN `192.168.2.219`).
  Repo en `~/vision_estereo`, clon con `origin` en GitHub (`HecVelaz/vision_estereo`).
- La notebook (`~/Documentos/vision_estereo`) es para editar y revisar: sin cámaras ni ROS de la Pi.
  Flujo: editar acá → commit → push (solo si el usuario lo pide) → `git pull` en la Pi. Si se edita en la Pi,
  traer los cambios antes de seguir acá.
- `datos/` (capturas de calibración, foco, pruebas) y `modelos/` pesados están fuera de git y **solo se generan en la
  Pi**. Respaldo tras cada calibración o prueba:
  `rsync -a r2d2@100.116.96.71:vision_estereo/datos/ ~/Documentos/vision_estereo/datos/`
- Dependencias en la Pi (no mover): `~/camera_ws` (camera_ros + libcamera), `~/yolo_ws` (compila `ros_pkgs/yolo_ros`
  por symlink; recompilar tras cambiarlo, ver README), `~/yolo_env` (ultralytics). Son symlinks a `~/ros/` y `~/venvs/`.

## 3. Cómo trabajar acá
- Empezar por `git log --oneline -5` y `git status`, acá y en la Pi.
- Commits en castellano en `main`. Push solo si el usuario lo pide.
- ROS 2: unidades SI, `frame_id` explícito. Pruebas de `yolo_ros`: `colcon test` en `~/yolo_ws` (Pi) o
  `cd ros_pkgs/yolo_ros && python3 -m pytest test/test_localizar.py` (desde la raíz falla el import).
- Procesos largos por SSH: `setsid nohup <cmd> > /tmp/<log> 2>&1 < /dev/null &`. **No usar `pkill -f <patrón>`
  dentro de `ssh '...'`**: el patrón aparece en la línea de comandos de la propia sesión y la mata. Usar
  `pkill -x camera_node` (nombre de proceso, ≤ 15 caracteres).
- Ver las cámaras desde la notebook: `ros2 run web_video_server web_video_server --ros-args -p port:=8080` en la Pi y
  abrir `http://100.116.96.71:8080/stream?topic=/left/image_raw` (o `/right/...`, `/calibracion/vista`).
- Antes de cambiar `estereo.launch.py`/`limon.launch.py`, cortar las cámaras que estén corriendo
  (`pkill -x camera_node`): dos procesos no pueden abrir la misma cámara.

## 4. Roles: asistente de desarrollo y revisor
- asistente de desarrollo escribe, prueba en la Pi y hace commits. **revisor solo revisa** (instrucciones en `AGENTS.md`).
- Lanzar la revisión desde la carpeta del repo, con sandbox de solo lectura y stdin cerrado; esperar `tokens used`
  y confirmar a los ~20 s que abrió sesión:
  `revisor-cli exec -s read-only "Revisá según AGENTS.md los cambios de <commit o rango>" < /dev/null`
  (o `revisor-cli review --uncommitted` para lo no commiteado).
- Aplicar los hallazgos que se confirmen, con un commit que diga "Revisión técnica: ..." (como 1068964).
- Si se agota asistente de desarrollo y el usuario lo pide, revisor puede editar (`revisor --sandbox workspace-write`), siguiendo
  este archivo. Al volver, revisar `git log` antes de seguir.

## 5. Cámaras y calibración
- **Orden físico** (verificado el 26/09 y de nuevo el 01/10 con la paralaje de un objeto cercano):
  **cámara 0 de libcamera = izquierda**, cámara 1 = derecha (mirando hacia donde apuntan).
  - `start_cameras_full.sh`: correcto (0 = left), sensor completo 2304:1296, foco fijo (left 2,90 / right 2,15
    dioptrías), 30 FPS fijos.
  - `start_cameras.sh`, `estereo.launch.py`, `limon.launch.py`: **al revés** (left = 1) y sin modo de sensor ni foco
    fijo. Valen solo con la calibración v1, que se hizo con ese mismo orden. Igualarlos antes de usar una
    calibración nueva.
- La calibración vale solo para el mismo índice, modo de sensor, resolución y foco con que se capturó, y mientras
  las cámaras no se muevan entre sí.
- v1 (`config/calibracion/*_corregida.yaml`, f ≈ 1076,5 px): la que usan los launch hoy.
- v2 (`config/calibracion_2304x1296/`, RMS 0,32 px, baseline 99,3 mm, f ≈ 680 px): de un montaje de cartón. Hay que
  recalibrar con el soporte rígido.
- Herramientas: `ajustar_foco.py` (foco por cámara, tablero a la distancia de trabajo), `calibrar_estereo.py
  capturar|calcular` (tablero 9×6 esquinas, cuadrado de 25 mm), `medir_profundidad_tablero.py` (control de escala
  y planitud tras calibrar).
- `limon.launch.py` calcula la ventana de disparidad de BM desde la calibración (`CARPETA_CALIBRACION`, rango
  `z_min`-`z_max`). Al cambiar de calibración, revisar que lea los nombres de archivo correctos.

## 6. Estado (2026-10-01)
- Cinta CSI reemplazada: **las dos cámaras transmiten a 30 FPS** con `start_cameras_full.sh`.
- Próximo: unificar la configuración de cámaras (índices, modo, foco, FPS) entre scripts y launch, recalibrar con el
  soporte rígido, apuntar `limon.launch.py` a la nueva calibración y medir `/limon/posicion` contra cinta.
- Detector de limones (`modelos/limon_yolo26n_ncnn_model`, solo en la Pi): sin probar con limones reales.
