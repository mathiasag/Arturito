# vision_estereo

Visión estéreo con dos cámaras (ROS 2 Jazzy, Raspberry Pi) + detección con YOLO.

## Estructura

| Carpeta | Contenido |
|---|---|
| `launch/` | `estereo.launch.py`: sistema estéreo completo (cámaras, rectificación, disparidad, nube `/points2`) |
| `config/calibracion/` | Calibraciones `left_corregida.yaml` y `right_corregida.yaml` |
| `herramientas/` | `disparity_to_cloud.py` (lo usa el launch) y medidores de distancia `medir_*.py` |
| `scripts/` | `start_cameras.sh`: arranca las cámaras `left` (cam 1) y `right` (cam 0) a 640x480<br>`start_yolo.sh`: arranca el nodo YOLO sobre la cámara izquierda<br>`start_estereo.sh`: arranca `launch/estereo.launch.py` |
| `ros_pkgs/yolo_ros/` | Paquete ROS 2 del nodo YOLO (se compila desde `~/yolo_ws`) |
| `modelos/` | `yolo26n.pt` (fuera de git) |
| `datos/pruebas/` | Imágenes y salidas de prueba (fuera de git) |
| `docs/` | Documentación del proyecto |

## Dependencias fuera del repo (no mover)

- `~/camera_ws`: workspace ROS 2 compilado con `camera_ros` y `libcamera`
- `~/yolo_env`: venv de Python con ultralytics
- `~/yolo_ws`: workspace que compila `yolo_ros`. Su `src/yolo_ros` es un enlace a `ros_pkgs/yolo_ros`.
  Después de cambiar el paquete, recompilar:
  `cd ~/yolo_ws && source /opt/ros/jazzy/setup.bash && colcon build --symlink-install --packages-select yolo_ros`

## Enlaces de compatibilidad en `~`

Algunos scripts usan rutas fijas, así que en `~` quedan enlaces simbólicos:

- `~/start_cameras.sh` → `scripts/start_cameras.sh` (alias `camaras` en `.bashrc`)
- `~/yolo26n.pt` → `modelos/yolo26n.pt` (lo usa `yolo_node.py`)

No borrar estos enlaces mientras los scripts sigan usando esas rutas.

## Uso

Alias en `~/.bashrc`: `camaras`, `yolo` (`scripts/start_yolo.sh`) y `estereo` (`scripts/start_estereo.sh`).

```bash
camaras                                   # arranca solo las cámaras (30 FPS)
~/vision_estereo/scripts/start_yolo.sh    # YOLO sobre /left/image_raw (en otra terminal)
```

Sistema estéreo completo. Arranca sus propias cámaras (a 10 FPS), así que antes hay que cortar `camaras`:

```bash
~/vision_estereo/scripts/start_estereo.sh
```

Medir distancia, con el launch corriendo y en otra terminal:

```bash
source /opt/ros/jazzy/setup.bash
python3 ~/vision_estereo/herramientas/medir_objeto_cercano.py    # o medir_centro_pixel.py / medir_distancia_centro.py
```

- YOLO publica en `/yolo/left/image_annotated` (unos 5 FPS en CPU).
- Para ver las imágenes por SSH: conectarse con `ssh -X` y correr `ros2 run rqt_image_view rqt_image_view`.
  Para la cámara conviene elegir el tópico `/compressed`, que pesa menos.

## Historial

La versión original (`calibracion_estereo/`, con `estereo_ssh.launch.py`) se archivó y quedó en git.
Para recuperarla: `git checkout a3af035 -- calibracion_estereo`

## Convenciones

- Los scripts nuevos llevan nombres nuevos: nunca se sobrescribe uno que funciona.
- Un commit por cada cambio que funcione.
