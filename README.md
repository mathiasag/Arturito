# vision_estereo

Visión estéreo con dos cámaras (ROS 2 Jazzy, Raspberry Pi) + detección con YOLO.

## Estructura

| Carpeta | Contenido |
|---|---|
| `calibracion_estereo/` | Launch estéreo, calibraciones `*_corregida.yaml` y herramientas de medición |
| `scripts/` | `start_cameras.sh`: arranca las cámaras `left` (cam 1) y `right` (cam 0) a 640x480 |
| `modelos/` | `yolo26n.pt` (fuera de git) |
| `datos/pruebas/` | Imágenes y salidas de prueba (fuera de git) |
| `docs/` | Documentación del proyecto |

## Dependencias fuera del repo (no mover)

- `~/camera_ws`: workspace ROS 2 compilado con `camera_ros` y `libcamera`
- `~/yolo_env`: venv de Python con ultralytics
- `~/yolo_ws`: workspace del paquete `yolo_ros` (se integra en la etapa 2)

## Enlaces de compatibilidad en `~`

Algunos scripts usan rutas fijas, así que en `~` quedan enlaces simbólicos:

- `~/calibracion_estereo` → `calibracion_estereo/` (lo usa `estereo_ssh.launch.py`)
- `~/start_cameras.sh` → `scripts/start_cameras.sh` (alias `camaras` en `.bashrc`)
- `~/yolo26n.pt` → `modelos/yolo26n.pt` (lo usa `yolo_node.py`)

No borrar estos enlaces mientras los scripts sigan usando esas rutas.

## Uso

```bash
camaras                                   # arranca ambas cámaras
ros2 launch ~/calibracion_estereo/estereo_ssh.launch.py
```

## Convenciones

- Los scripts nuevos llevan nombres nuevos: nunca se sobrescribe uno que funciona.
- Un commit por cada cambio que funcione.
