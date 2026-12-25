![Arturito R2D2 · Robot móvil recolector de limones · FIUNA · Robótica I y II](readme-assets/portada.png)

**ROS 2 Jazzy** · Raspberry Pi 5 · ESP32 · YOLO26n · OpenCV · Python · C++ · Android

¿A qué distancia está el limón y por dónde puede entrar la pinza? Arturito combina dos cámaras, una base móvil y un brazo de tres articulaciones para recoger la fruta y llevarla a bordo.

[Cosecha](#01-del-árbol-a-la-canasta) · [Robot](#02-el-robot-por-dentro) · [Visión](#03-cómo-ve-la-fruta) · [Recorridos](#04-tres-recorridos-de-cosecha) · [App](#05-la-consola-android) · [Resultados](#06-resultados-del-prototipo) · [Instalación](#07-explorar-el-proyecto) · [Equipo](#08-integrantes-del-grupo-2)

## 01 Del árbol a la canasta

![El lidar guía la aproximación a la maceta. El brazo se alinea, cierra la pinza y gira para soltar la fruta en la canasta.](readme-assets/cosecha.png)

## 02 El robot por dentro

![Prototipo en exteriores e interior de la base con motores, alimentación y electrónica](readme-assets/robot.png)

### Arquitectura de control

La Raspberry Pi 5 coordina la misión. Dos microcontroladores se reparten el trabajo de mover las ruedas y controlar el brazo.

![La app y las cámaras se comunican con la Raspberry Pi 5, que controla la base mediante un ESP32-S3 y el brazo mediante un ESP32-WROOM](readme-assets/arquitectura.png)

Ambos ESP32 devuelven su estado por micro-ROS sobre USB.

### Brazo y pinza

![Diseños del brazo de tres articulaciones y de la pinza con mecanismo de paralelogramo](readme-assets/brazo.png)

El [planificador](pruebas-esp32/20-brazo-coordinado/tools/cinematica.py) calcula los ángulos a partir de la posición del limón y comprueba el recorrido para evitar la caja, el mástil y el piso.

## 03 Cómo ve la fruta

<table><tr><td width="46%"><img src="recolector_de_frutas/docs/manual/figuras/g_predicciones.jpg" alt="Predicciones de YOLO sobre imágenes de validación"></td><td>

**Detección con YOLO**  
El detector dibuja una caja alrededor de cada limón en la imagen izquierda.

**Distancia por visión estéreo**  
Las cámaras están separadas 100 mm. El sistema compara dónde aparece el mismo punto en ambas vistas para calcular su profundidad.

**Calibración**  
Una transformación lleva las coordenadas de la cámara al sistema de referencia del brazo.

[Documentación de visión](vision_estereo/README.md)

</td></tr></table>

## 04 Tres recorridos de cosecha

![Recolector escanea un árbol. Rodear árbol usa hasta cuatro paradas. Hilera busca las siguientes macetas y regresa por el costado.](readme-assets/rutas.png)

Los esquemas ilustran el recorrido sin escala. Según el [estado del 22/12/2026](recolector_de_frutas/docs/ESTADO.md), Rodear árbol e Hilera seguían pendientes de validación con el brazo recalibrado.

## 05 La consola Android

Desde la tablet, el operador revisa los sensores, ve las detecciones y supervisa la misión.

![Capturas de las pantallas Estado, Visión y Recolector](readme-assets/app.png)

## 06 Resultados del prototipo

![Repetibilidad angular del brazo en el ensayo histórico. J1 0,13°, J2 0,20° y J3 0,06°.](readme-assets/resultados.png)

**90 segundos para un limón.** En el ensayo del 22/12/2026, el modo Recolector depositó en la canasta el único limón del ensayo. Falta repetir la prueba para estimar el tiempo medio y la tasa de éxito.

**1,5 mm de error de calibración.** El ajuste entre cámara y brazo usó 35 poses con una marca ArUco. La precisión de un agarre requiere una medición aparte.

[Estado del robot](recolector_de_frutas/docs/ESTADO.md) · [Videos de los ensayos](https://www.youtube.com/@hectordejesusvelazquezojed6437/playlists)

## 07 Explorar el proyecto

| Módulo | Responsabilidad | Revisión incorporada |
|---|---|---|
| [recolector_de_frutas](recolector_de_frutas/README.md) | App Android, puente FastAPI, base ESP32-S3, ROS 2, Gazebo y documentación | `9e846ea` |
| [pruebas-esp32](pruebas-esp32/README.md) | Banco de pruebas, firmware vigente del brazo, cinemática y calibraciones | `d703119` |
| [vision_estereo](vision_estereo/README.md) | Cámaras, visión estéreo, YOLO, localización 3D | `f0086d1` |

Los nombres de las carpetas preservan los enlaces relativos de PlatformIO y las rutas internas de datos. Los tres historiales originales están incorporados como ancestros del historial de este repositorio.

### Pruebas locales

Python 3.12 y un entorno virtual con pip. Desde esta carpeta:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
PYTHON=python bash scripts/test_local.sh  # o make test PYTHON=python
```

Las pruebas locales ejecutan el puente, el localizador de visión y la lógica de ROS que no necesita sus mensajes. Las pruebas completas de ROS requieren Ubuntu 24.04 / ROS 2 Jazzy, Gazebo Harmonic y las dependencias enumeradas en los manifiestos `package.xml`.

<details>
<summary>ROS 2 y firmware</summary>

```bash
make ros-build
make ros-test
make firmware-test
make firmware-build
```

`ros-build` compila `brazo_ik`, `mision`, `simulacion` y `yolo_ros` juntos en `recolector_de_frutas/ros2_ws/install`. `firmware-build` compila la base y el brazo real (prueba 20) con PlatformIO. Los enlaces entre bibliotecas y la configuración micro-ROS ya están dentro del proyecto. Para Android, con JDK y SDK configurados, ejecutar `make android-build`.

</details>

<details>
<summary>Raspberry Pi 5</summary>

Conservar los prerrequisitos instalados en el robot: ROS 2 Jazzy, `~/camera_ws` con libcamera, `~/microros_ws`, `~/yolo_env` con Ultralytics/NCNN y el entorno Python del puente. Consultar la [documentación de visión](vision_estereo/README.md) y el [estado del robot](recolector_de_frutas/docs/ESTADO.md).

Los pesos YOLO y capturas no se versionaron en los repositorios originales. Colocar los modelos correspondientes en `vision_estereo/modelos/`, en particular `limon_yolo26n_v4_ncnn_model/` para la cosecha actual. Los directorios de datos y claves siguen siendo locales a la Pi. Se conservan las rutas de instalación anteriores del puente y las claves existentes.

El arranque real se hace desde `recolector_de_frutas/app/robot-bridge/arrancar_pi.sh`, con la instalación ROS creada y los prerrequisitos del robot disponibles. Revisar primero las reglas de alimentación y emergencia del proyecto principal. Para la simulación, aislar cada terminal con `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`.

Variables de integración opcionales: `ARTURITO_MARKER_TOOLS` para otra instalación de planificadores, `ARTURITO_VISION_ROOT` para otra instalación de visión, `ARTURITO_ROS_SETUP` para seleccionar el overlay en los scripts de visión y `MODELO` para seleccionar sus pesos.

La integración incorpora fuentes, configuración y calibraciones versionadas. El hardware, los modelos externos y los entornos específicos de la Pi requieren su instalación habitual.

</details>

<details>
<summary>Colaboración con agentes y asistentes</summary>

Las instrucciones comunes están en [AGENTS.md](AGENTS.md) y en los archivos equivalentes de cada módulo. Los procedimientos de revisión y sincronización se encuentran en `recolector_de_frutas/.agents/`. Después de modificar firmware, ejecutar `make firmware-changed-test` o `bash scripts/test_firmware_changed.sh`. Antes de flashear o resetear, confirmar con el usuario que los 12 V están físicamente apagados y ejecutar el comando autorizado mediante `scripts/confirmar_12v.sh`.

</details>

## 08 Integrantes del Grupo 2

| Robótica I | Robótica II |
|---|---|
| Mathias Aguilar | Mathias Aguilar |
| Héctor Velázquez | Héctor Velázquez |
| Pablo Otazu | Pablo Otazu |
| Gabriela Orrego | Pedro Vera |

**FIUNA · Ingeniería Mecatrónica · 2026**　[Volver al inicio](#01-del-árbol-a-la-canasta)
