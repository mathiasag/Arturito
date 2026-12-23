# Arturito R2D2 — proyecto integrado

Robot móvil autónomo recolector de limones del Grupo 2 de FIUNA (Robótica I y II). Los tres componentes comparten una sola raíz, un historial Git y una compilación ROS 2.

## Estructura

| Módulo | Responsabilidad | Revisión incorporada |
|---|---|---|
| [recolector_de_frutas](recolector_de_frutas/README.md) | App Android, puente FastAPI, base ESP32-S3, ROS 2, Gazebo y documentación | `9e846ea` |
| [pruebas-esp32](pruebas-esp32/README.md) | Banco de pruebas, firmware vigente del brazo, cinemática y calibraciones | `d703119` |
| [vision_estereo](vision_estereo/README.md) | Cámaras, visión estéreo, YOLO, localización 3D | `f0086d1` |

Los nombres de las carpetas preservan los enlaces relativos de PlatformIO y las rutas internas de datos. Los tres historiales originales están incorporados como ancestros del historial de este repositorio.

## Funcionamiento

```mermaid
flowchart TD
  A[App Android] <-->|HTTP / WebSocket| B[Puente FastAPI]
  C[Visión estéreo y YOLO] -->|/limon/todos · metros| B
  B -->|planificación| D[punta.py e ir_a_parada.py]
  D -->|calibración y cinemática| B
  B <-->|ROS 2 / micro-ROS| E[ESP32-S3 · base]
  B <-->|ROS 2 / micro-ROS| F[ESP32-WROOM · brazo coordinado]
```

El puente encuentra los planificadores en el árbol integrado. La calibración `calibracion_mastil_20261222b` coincide con las matrices de proyección de `camara_brazo_aruco.json`. Los scripts de visión utilizan el árbol integrado y admiten instalaciones anteriores de la Pi.

## Preparación en una computadora de desarrollo

Python 3.12 y un entorno virtual con pip. Desde esta carpeta:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
PYTHON=python bash scripts/test_local.sh  # o make test PYTHON=python
```

Las pruebas locales ejecutan el puente, el localizador de visión y la lógica de ROS que no necesita sus mensajes. Las pruebas completas de ROS requieren Ubuntu 24.04 / ROS 2 Jazzy, Gazebo Harmonic y las dependencias enumeradas en los manifiestos `package.xml`.

## ROS 2 y firmware

```bash
make ros-build
make ros-test
make firmware-test
make firmware-build
```

`ros-build` compila `brazo_ik`, `mision`, `simulacion` y `yolo_ros` juntos en `recolector_de_frutas/ros2_ws/install`. `firmware-build` compila la base y el brazo real (prueba 20) con PlatformIO. Los enlaces entre bibliotecas y la configuración micro-ROS ya están dentro del proyecto. Para Android, con JDK y SDK configurados, ejecutar `make android-build`.

## Raspberry Pi 5

Conservar los prerrequisitos instalados en el robot: ROS 2 Jazzy, `~/camera_ws` con libcamera, `~/microros_ws`, `~/yolo_env` con Ultralytics/NCNN y el entorno Python del puente. Consultar la [documentación de visión](vision_estereo/README.md) y el [estado del robot](recolector_de_frutas/docs/ESTADO.md).

Los pesos YOLO y capturas no se versionaron en los repositorios originales. Colocar los modelos correspondientes en `vision_estereo/modelos/`, en particular `limon_yolo26n_v4_ncnn_model/` para la cosecha actual. Los directorios de datos y claves siguen siendo locales a la Pi. Se conservan las rutas de instalación anteriores del puente y las claves existentes.

El arranque real se hace desde `recolector_de_frutas/app/robot-bridge/arrancar_pi.sh`, con la instalación ROS creada y los prerrequisitos del robot disponibles. Revisar primero las reglas de alimentación y emergencia del proyecto principal. Para la simulación, aislar cada terminal con `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`.

Variables de integración opcionales: `ARTURITO_MARKER_TOOLS` para otra instalación de planificadores, `ARTURITO_VISION_ROOT` para otra instalación de visión, `ARTURITO_ROS_SETUP` para seleccionar el overlay en los scripts de visión y `MODELO` para seleccionar sus pesos.

La integración incorpora fuentes, configuración y calibraciones versionadas. El hardware, los modelos externos y los entornos específicos de la Pi requieren su instalación habitual.

## Colaboración con agentes y asistentes

Las instrucciones comunes están en [AGENTS.md](AGENTS.md) y en los archivos equivalentes de cada módulo. Los procedimientos de revisión y sincronización se encuentran en `recolector_de_frutas/.agents/`. Después de modificar firmware, ejecutar `make firmware-changed-test` o `bash scripts/test_firmware_changed.sh`. Antes de flashear o resetear, confirmar con el usuario que los 12 V están físicamente apagados y ejecutar el comando autorizado mediante `scripts/confirmar_12v.sh`.
