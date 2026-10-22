# RULES.md — vision_estereo

**Hablar siempre en castellano** (rioplatense, como el usuario). Nunca pasar al inglés.

## Proyecto
Visión estéreo del robot recolector de limones "Arturito R2D2" (repo hermano: `~/Documentos/recolector_de_frutas`,
que tiene el contexto general del robot en su `RULES.md`). Este repo: dos cámaras Raspberry Pi Camera Module 3
NoIR (IMX708) en una Pi 5 con ROS 2 Jazzy → rectificación → disparidad SGBM → YOLO (NCNN) → `/limon/posicion`
(`PointStamped`, metros, marco óptico RECTIFICADO de la cámara izquierda). Estructura y uso de cada script: `README.md`.

## Reglas
- El estado va en `docs/ESTADO.md`, nunca en `RULES.md`. Este archivo solo cambia si cambia una regla.
- Al cerrar una sesión: `/cerrar`; al empezar: `/retomar`.

### Dónde corre cada cosa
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

### Cómo trabajar acá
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

### Roles: asistente de desarrollo y revisor
- asistente de desarrollo escribe, prueba en la Pi y hace commits. **revisor solo revisa** (instrucciones en `docs/REVISION.md`).
- Lanzar la revisión desde la carpeta del repo, con sandbox de solo lectura y stdin cerrado; esperar `tokens used`
  y confirmar a los ~20 s que abrió sesión:
  `revisor-cli exec -s read-only "Revisá según docs/REVISION.md los cambios de <commit o rango>" < /dev/null`
  (o `revisor-cli review --uncommitted` para lo no commiteado).
- Aplicar los hallazgos que se confirmen, con un commit que diga "Revisión técnica: ..." (como 1068964).
- Si se agota asistente de desarrollo y el usuario lo pide, revisor puede editar (`revisor --sandbox workspace-write`), siguiendo
  este archivo. Al volver, revisar `git log` antes de seguir.

### Cámaras y calibración
- **Configuración única: `config/camaras.yaml`**. No poner índices, foco ni modo de sensor a mano en otro lado.
- **Orden físico: cámara 0 de libcamera = izquierda**, cámara 1 = derecha (mirando hacia donde apuntan).
- Sensor completo 2304:1296 a 640x480, foco fijo (left 2,90 / right 2,15 dioptrías), 30 FPS
  (10 en `estereo` y `limon`).
- La calibración vale solo para el mismo índice, modo de sensor, resolución y foco con que se capturó, y mientras
  las cámaras no se muevan entre sí.
- Calibración en uso: la que apunta `calibracion:` en `config/camaras.yaml` (hoy `config/calibracion_soporte_2/`).
  Para recalibrar: `calcular --salida config/calibracion_<nombre>` y apuntar `calibracion:` de `camaras.yaml`.
  Al capturar, que los primeros 10 pares incluyan poses cercanas (si no, los avisos `CAMARAS MOVIDAS` salen falsos).
- Herramientas (`herramientas/`): `ajustar_foco.py` (foco por cámara, tablero a la distancia de trabajo),
  `calibrar_estereo.py capturar|calcular` (tablero 9×6 esquinas, cuadrado de 25 mm), `medir_profundidad_tablero.py`
  (control de escala y planitud tras calibrar; con `--distancias`, ensayo guiado contra cinta), `guia_limon.py` (con
  `start_limon.sh`: zona ciega de BM sombreada, mira en el eje y ensayo de `/limon/posicion` contra cinta, en
  `/limon/guia`).
- Zona ciega: la disparidad empieza en u ≈ min_disparity + rango + 7: un limón en el borde izquierdo de la imagen
  izquierda se detecta pero no se localiza.
- `limon.launch.py` calcula la ventana de disparidad (SGBM por defecto; BM con `ALGORITMO=0`) desde la calibración
  de `camaras.yaml` (rango `z_min`-`z_max`) y la loguea al arrancar.

## Qué leer para cada cosa
| Para… | Leer |
|---|---|
| Estado actual, mediciones, calibración en uso | `docs/ESTADO.md` |
| Próximos pasos | `docs/PENDIENTES.md` |
| Por qué SGBM, config única, calibraciones viejas | `docs/DECISIONES.md` |
| Scripts, estructura y uso | `README.md` |
| Revisión con asistencia de IA | `docs/REVISION.md` |
| Configuración de cámaras | `config/camaras.yaml`, `launch/camaras_comun.py` |
| Contexto general del robot | `~/Documentos/recolector_de_frutas/RULES.md` |
