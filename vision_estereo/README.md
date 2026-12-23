# vision_estereo

Visión estéreo con dos cámaras (ROS 2 Jazzy, Raspberry Pi) + detección con YOLO.

## Estructura

| Carpeta | Contenido |
|---|---|
| `launch/` | `camaras.launch.py`: solo las dos cámaras<br>`estereo.launch.py`: sistema estéreo completo (cámaras, rectificación, disparidad, nube `/points2`)<br>`limon.launch.py`: igual pero sin la nube y con disparidad SGBM (`ALGORITMO=0` para BM) cuya ventana se calcula desde la calibración para el rango `z_min`-`z_max` (con la calibración del soporte: 61-156 px = 0,38-0,96 m), para localizar limones<br>`camaras_comun.py`: arma los nodos de cámara desde `config/camaras.yaml` (lo importan los tres) |
| `config/` | `camaras.yaml`: **configuración única de las cámaras** (índices, modo de sensor, foco, FPS y carpeta de calibración en uso)<br>`calibracion_soporte_2/`: calibración en uso (soporte rígido, 01/10)<br>`calibracion_2304x1296/`: v2, montaje de cartón (historial)<br>`calibracion/`: v1 (`*_corregida.yaml`), de la configuración vieja (izquierda = cámara 1, modo por defecto): ya no la usa ningún launch |
| `herramientas/` | `disparity_to_cloud.py` (lo usa el launch) y medidores de distancia `medir_*.py` |
| `scripts/` | `start_cameras.sh`: arranca las cámaras con `config/camaras.yaml` (`left` = cam 0, sensor completo, foco fijo, 30 FPS); `FOCO_LEFT`, `FOCO_RIGHT` y `FPS` para probar sin editar el YAML. `start_cameras_full.sh` queda como alias<br>`start_yolo_web.sh`: cámaras + YOLO + visor web en el puerto 8080 (alias `yolo`)<br>`start_yolo.sh`: solo el nodo YOLO, sin cámaras ni visor<br>`start_estereo.sh`: arranca `launch/estereo.launch.py`<br>`start_limon.sh`: `launch/limon.launch.py` + `detector_node` (NCNN, sobre `/left/image_rect`) + `localizador_node` → `/limon/posicion` (~7-9 FPS de detección, ~2-4 Hz de posición). Rango de trabajo `Z_MIN`/`Z_MAX` (0,40-0,95 m) |
| `ros_pkgs/yolo_ros/` | Paquete ROS 2: `yolo_node` (solo imagen anotada), `detector_node` (publica `/yolo/detecciones`, modelo por parámetro) y `localizador_node` (detección + disparidad → `/limon/posicion`, `PointStamped` en metros). Se compila desde `~/yolo_ws` |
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

Alias en `~/.bashrc`: `camaras`, `yolo` (`scripts/start_yolo_web.sh`) y `estereo` (`scripts/start_estereo.sh`).

```bash
camaras                                   # arranca solo las cámaras (30 FPS)
yolo                                      # cámaras + YOLO + visor web (Ctrl+C corta todo)
```

`yolo` muestra la URL para abrir en el navegador de la notebook (red Tailscale):
`http://100.116.96.71:8080/stream?topic=/yolo/left/image_annotated`.
Si `camaras` o `estereo` ya están corriendo, usa esas cámaras en lugar de arrancar otras.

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
- Alternativa más lenta, sin navegador: conectarse con `ssh -X` y correr `ros2 run rqt_image_view rqt_image_view`.

## Cámaras y calibración

Todo (scripts, launch y herramientas) sale de `config/camaras.yaml`: `left` = cámara 0 (físicamente a la
izquierda), sensor completo 2304:1296, foco fijo por cámara, 30 FPS (10 en `estereo` y `limon`). La calibración
vale solo con esa configuración y mientras las cámaras no se muevan entre sí. En uso: `config/calibracion_soporte_2/`
(soporte rígido, 01/10): si el soporte se mueve o se cambia el foco, recalibrar.

```bash
~/vision_estereo/scripts/start_cameras.sh                              # cámaras según config/camaras.yaml
python3 ~/vision_estereo/herramientas/ajustar_foco.py                  # re-medir el foco (tablero a 55 cm); copiarlo a camaras.yaml
python3 ~/vision_estereo/herramientas/calibrar_estereo.py capturar     # captura guiada (vista: /calibracion/vista)
python3 ~/vision_estereo/herramientas/calibrar_estereo.py calcular --salida config/calibracion_<nombre>
# después: apuntar `calibracion:` de config/camaras.yaml a la carpeta nueva
python3 ~/vision_estereo/herramientas/medir_profundidad_tablero.py     # control de escala con la calibración en uso
```

Las capturas quedan en `datos/calibracion/` (fuera de git). Sin `--salida`, `calcular` sobrescribe la carpeta en uso.

## Historial

La versión original (`calibracion_estereo/`, con `estereo_ssh.launch.py`) se archivó y quedó en git.
Para recuperarla: `git checkout a3af035 -- calibracion_estereo`

## Convenciones

- Los scripts nuevos llevan nombres nuevos: nunca se sobrescribe uno que funciona.
- Un commit por cada cambio que funcione.
