# 🍋 Arturito R2D2 · Robot recolector de limones

Robot móvil autónomo que **recorre una hilera de arbolitos, detecta los limones con YOLO, los ubica en 3D con visión
estéreo, los agarra con un brazo de 3 articulaciones y los deja en su canasta**. Proyecto final del Grupo 2
(FIUNA, Ingeniería Mecatrónica, 2026S2): **Robótica I** evalúa el brazo y **Robótica II**, el robot móvil con ROS 2.

![ESP32](https://img.shields.io/badge/ESP32--S3_%2B_WROOM--32D-E7352C?logo=espressif&logoColor=white)
![Raspberry Pi](https://img.shields.io/badge/Raspberry_Pi_5-Ubuntu_24.04-A22846?logo=raspberrypi&logoColor=white)
![ROS 2](https://img.shields.io/badge/ROS_2-Jazzy_%2B_micro--ROS-22314E?logo=ros&logoColor=white)
![YOLO](https://img.shields.io/badge/YOLO26n-mAP50_0%2C97-00FFFF)
![Gazebo](https://img.shields.io/badge/Gazebo-Harmonic-F58113)
![Android](https://img.shields.io/badge/App-Android-3DDC84?logo=android&logoColor=white)
![Python](https://img.shields.io/badge/Python-FastAPI-3776AB?logo=python&logoColor=white)

<table>
<tr>
<td width="50%"><img src="docs/TPF%20R1/Entrega%209/Imagenes/Robot_05_vista_general_oblicua.jpg" alt="Arturito"><br>
<sub><b>Arturito</b>: base en T con la canasta, el brazo tipo uArm con su pinza y la electrónica arriba.</sub></td>
<td width="50%"><img src="docs/TPF%20R1/Entrega%209/Imagenes/Robot_04_detalle_brazo_manipulador.jpg" alt="Brazo"><br>
<sub><b>El brazo</b>: J2 y J3 con motores DC y reductoras helicoidales; paralelogramo que mantiene la pinza
horizontal.</sub></td>
</tr>
</table>

## Cómo funciona

```mermaid
flowchart LR
    APP["📱 App Arturito<br/>Recolector · Rodear árbol · Hilera"] -->|Wi-Fi / Tailscale| PUENTE
    subgraph PI["🧠 Raspberry Pi 5 · ROS 2 Jazzy"]
        PUENTE["Puente FastAPI<br/>misiones y seguridad"]
        VIS["👁️ YOLO + estéreo<br/>posición 3D del limón"]
        IK["Cinemática inversa<br/>y ajuste del agarre"]
        VIS --> PUENTE --> IK
    end
    CAM["📷 2 cámaras NoIR<br/>baseline 100 mm"] -->|CSI| VIS
    PUENTE -->|micro-ROS USB| S3
    IK -->|micro-ROS USB| WR
    subgraph S3["ESP32-S3 · base"]
        T["2 motores de tracción + encoders<br/>odometría con IMU"]
        SEG["3 ultrasonidos · bumpers · seta · batería"]
    end
    subgraph WR["ESP32-WROOM · brazo"]
        J["J1 · J2 · J3 en lazo cerrado<br/>motores DC + IBT-2"]
        P["Pinza y muñeca (servos)<br/>lidar TFmini-S"]
    end
```

## Una recolección, paso a paso

| | Paso | Qué hace |
|---|---|---|
| 1️⃣ | **Llegar** | El lidar lateral encuentra la maceta y la base se acomoda a 32-34 cm |
| 2️⃣ | **Ver** | YOLO marca los limones y el estéreo da su posición 3D (con el robot quieto) |
| 3️⃣ | **Elegir** | Solo los que caen en la zona segura del brazo (45-62 cm de J1) |
| 4️⃣ | **Agarrar** | El brazo va frente al limón, entra de frente de a 2,5 cm y cierra la pinza |
| 5️⃣ | **Guardar** | Deja el limón en la canasta y sigue al próximo árbol de la hilera (cada 80 cm) |

## Números

| | Resultado |
|---|---|
| Detector YOLO26n v3 (validación) | P 1,00 · R 0,93 · **mAP50 0,97** · 68 ms por imagen en la Pi |
| Profundidad con estéreo | útil de 0,40 a 1,15 m · error en Z de +7 a +11 mm en el arbusto |
| **Repetibilidad del brazo** (J1 / J2 / J3) | **0,13° / 0,20° / 0,06°** |
| Recolección completa | limón a la canasta en ~49 s · vuelta al punto de partida a 0,9 cm / 4° |
| Pruebas automáticas | firmware 38 · ROS 2 80 · puente 174 |

## Lo que ve el robot

<table>
<tr>
<td width="60%"><img src="vision/entrenamiento_limon/versiones/v3/resultados/val_batch0_pred.jpg" alt="Detecciones YOLO"><br>
<sub><b>Detector de limones</b> (v3) sobre las fotos de validación: los arbolitos de la demo, afuera.</sub></td>
<td width="40%"><img src="docs/TPF%20R1/Entrega%209/Imagenes/Robot_06_detalle_electronica.jpg" alt="Electrónica"><br>
<sub><b>Electrónica</b>: la Pi 5 en el mástil, con el GPS y las cintas CSI de las dos cámaras; abajo, la
seta de emergencia.</sub></td>
</tr>
</table>

## 🎬 Videos

Todas las pruebas filmadas están en el [canal de YouTube](https://www.youtube.com/@hectordejesusvelazquezojed6437/playlists),
una lista por entrega. Tocá una miniatura para abrir la lista.

<table>
<tr>
<td width="33%" align="center"><a href="https://www.youtube.com/playlist?list=PLWtzqMv9awVo"><img src="https://i.ytimg.com/vi/RdY4UUS9w7Y/hqdefault.jpg" alt="Entrega 5 Robótica 1"></a><br><sub><b>Robótica 1 · Entrega 5</b></sub></td>
<td width="33%" align="center"><a href="https://www.youtube.com/playlist?list=PLQCLakFxinI0"><img src="https://i.ytimg.com/vi/N8ZAt2xnw8k/hqdefault.jpg" alt="Entrega 6 Robótica 1"></a><br><sub><b>Robótica 1 · Entrega 6</b></sub></td>
<td width="33%" align="center"><a href="https://www.youtube.com/playlist?list=PLCqFYF4AEA5M"><img src="https://i.ytimg.com/vi/bvTBD7E0DD0/hqdefault.jpg" alt="Entrega 8 Robótica 1"></a><br><sub><b>Robótica 1 · Entrega 8</b></sub></td>
</tr>
<tr>
<td align="center"><a href="https://www.youtube.com/playlist?list=PLfR0IEEcg7ws"><img src="https://i.ytimg.com/vi/G4drQcdQL2o/hqdefault.jpg" alt="Entrega 9 Robótica 1"></a><br><sub><b>Robótica 1 · Entrega 9</b></sub></td>
<td align="center"><a href="https://www.youtube.com/playlist?list=PLa3OAG4TCwaY"><img src="https://i.ytimg.com/vi/UKhHBwPL9gA/hqdefault.jpg" alt="Entrega 1 Robótica 2"></a><br><sub><b>Robótica 2 · Entrega 1</b></sub></td>
<td align="center"><a href="https://www.youtube.com/playlist?list=PLUWFQWl_KQVU"><img src="https://i.ytimg.com/vi/9pYp3Bza95c/hqdefault.jpg" alt="Entrega 7 Robótica 2"></a><br><sub><b>Robótica 2 · Entrega 7</b></sub></td>
</tr>
</table>

## Qué hay en el repo

```
recolector_de_frutas/
├── firmware/
│   ├── lib/          drivers compartidos: IBT-2, encoders PCNT, HC-SR04, MPU9250, UP501, control, micro-ROS
│   ├── base/         ESP32-S3: tracción diferencial, odometría, sensores y seguridad (PlatformIO)
│   └── brazo/        ESP32-WROOM-32D: J1-J3 en lazo cerrado + pinza (PlatformIO)
├── ros2_ws/src/
│   ├── brazo_ik/     cinemática inversa (/brazo/objetivo → /brazo/joint_cmd)
│   ├── mision/       máquina de estados de la demo y TF cámara → brazo
│   └── simulacion/   Gazebo Harmonic: robot, arbolitos y banderín ArUco
├── app/
│   ├── android-app/  app Arturito de la tablet (control, misiones, mapa, estado)
│   └── robot-bridge/ puente FastAPI en la Pi (puerto 8001): misiones, seguridad, batería
├── vision/           entrenamiento del detector YOLO (versiones v1-v3 con resultados)
└── docs/             entregas R1 y R2, arquitectura, conexiones, manual LaTeX, bitácora
```

> 📌 Empezar por [`docs/INDICE.md`](docs/INDICE.md). El estado del día está en [`docs/ESTADO.md`](docs/ESTADO.md)
> y el conexionado, en [`docs/CONEXIONES.md`](docs/CONEXIONES.md).

## Comandos

```bash
PIO=~/.platformio/penv/bin/pio
cd firmware/base
$PIO test -e native              # pruebas de la lógica en la PC, sin placa (igual en firmware/brazo)
$PIO run -e ros -t upload        # flashear la versión micro-ROS (12 V de los motores APAGADOS)

cd ../../ros2_ws && source /opt/ros/jazzy/setup.bash
colcon build --symlink-install && colcon test && colcon test-result --verbose
```

## Repos hermanos

| Repo | Qué tiene |
|---|---|
| [`pruebas-esp32`](https://github.com/HecVelaz/pruebas-esp32) | Banco de pruebas: cada sensor y motor por separado, con sus mediciones. El firmware del brazo que corre hoy es su prueba `20-brazo-coordinado` |
| [`vision_estereo`](https://github.com/HecVelaz/vision_estereo) | Nodos de cámaras, YOLO y estéreo que corren en la Pi |

**Fuera de git:** los videos de evidencias (≈500 MB, en el canal de YouTube, arriba), los artículos de
terceros y `graphify-out/`.
