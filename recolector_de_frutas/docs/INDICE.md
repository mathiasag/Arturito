# Índice de documentos — Recolector de limones (Grupo 2, 2026S2)

Rutas desde `docs/`. `R1/` = `TPF R1/`, `R2/` = `TPF R2/` (una carpeta por entrega). Leer los `.md`, no PDF ni .ipynb
(los `.md` de los cuadernos nuevos salen con un script: texto y código, sin las salidas). Videos y artículos de
terceros quedan fuera de git (`.gitignore`).

**Consignas**
- `[2026S2] TPF_DescripcionGeneral.txt` — Consigna R1 (solo brazo): RRP/RRR sobre un eje lineal de 1,2 m; 2 primeros GDL con motor DC en lazo cerrado; ≥2 cámaras estéreo; limón = succión+torsión; ≥2 cajones por tamaño; zona de trabajo esfera Ø30 cm; fruta real sin daño; +4 pts al más rápido. Entregas E1–E9.
- `[2026S2]R2_GuiaTPF.txt` — Guía R2 v0.5 (27/07): robot ROS 2 de ≥40×35 cm y ≥5 kg, encoders+IMU+GPS, ≥3 sensores de distancia + 4 bumpers, autonomía ≥45 min, seta/luz/buzzer, FSM (INACTIVO…EMERGENCIA), rosbags, app móvil, hilera por GPS+visión. Opción B: ≥4 GDL; precisión y recobrado ≥0,80 (30 frutos); error 3D ≤35 mm; ≤45 s por fruto. Limón no figura entre las especies de la guía, pero **se acordó con el profesor usar limón**.

**Contexto**
- `elementos robot recogedor.md` — Hardware real (Pi 5 + ROS 2 Jazzy, 2 ESP32, 2 cámaras NoIR, motores 36GP-555 (J1), DC 895 planetario 53 rpm (tracción) y 5840-31ZY, 4 drivers (2 IBT-2 tracción, IBT-2 J1, L298N J2+J3), GPS UP501, IMU MPU-6500 (sin magnetómetro), LiDAR, HC-SR04).
- `Componentes_inventario.md` — Inventario con precios y correcciones.
- `fotos/` — Hojas del vendedor y fotos: `motor_traccion/` (42GM-895H, 189:1, encoder 11 PPR), `pinza/` (servo RDS3218), `rueda/` (inflable 150 mm, 45 mm de ancho, 650 g), `bateria/` (YONGZHI 10S2P 36 V 4400 mAh, 135×90×60 mm, XT60), `bucks/` (los 4 buck disponibles; el 3, ×2). **Decisión:** opción 6 de la tabla R1 (RRR-Limón), con pinza con tracción+rotación en vez de succión. Al 27/09: solo pruebas preliminares; estéreo sin validar (falta soporte de cámaras).

**Diseño**
- `resumen_pruebas_20261119.pdf` — **Resumen ilustrado de las pruebas de `pruebas-esp32`** (19/11, 16 págs., no técnico): en orden de fechas (23/09 → 19/11), 7 etapas con línea de tiempo y fechas clave, y al final lo que falta para la demo (estado de cada paso, plan día por día y riesgos); qué es, cómo se hizo, qué resultó y qué significa cada prueba (00–27), con fotos, gráficos y diagramas. Lo genera un script de reportlab (fuera del repo).
- `manual/manual.pdf` — **Manual completo del sistema** (14/10, LaTeX, 71 págs.): mecánica, potencia, placas, firmware, ROS 2 desde cero, micro-ROS y armado, visión, cinemática, misión y recorrido, simulación, puesta en marcha paso a paso, diagnóstico y referencia. Compilar con `pdflatex manual` (dos pasadas) en `docs/manual/`.
- `ARQUITECTURA.md` — Arquitectura del objetivo mínimo (moverse + YOLO + estéreo + agarrar): reparto de los ESP32, nodos ROS 2, control en cascada, máquina de estados, plan de 5 etapas y preguntas para la cátedra.
- `PENDIENTES_HISTORIAL.md` — Pendientes hasta el 21/12, completos (solo para buscar).
- `ESTADO.md` / `PENDIENTES.md` / `DECISIONES.md` — Estado actual, próximos pasos y decisiones (salieron de `AGENTS.md` el 22/10). `FLUJO_DE_TRABAJO.md`: plugins, revisor, graphify, hooks y reglas de trabajo en detalle.
- `BITACORA.md` — Bitácora por fecha: lo hecho, commits, revisiones del revisor y comandos usados Solo el mes en curso; los meses anteriores, en `bitacora/AAAA-MM.md`.
- `ENGRANAJES_J1.md` — Doble helicoidales 15 → 80 (5,333:1) para J1: **descartados el 27/11** por problemas de montaje (J1 sigue con la correa); queda como registro.
- `CONEXIONES.md` — Conexionado v0.6 (08/10): pines de la S3, la WROOM (3 IBT-2, propuesta) y la Pi, prueba integrada mínima, circuito de potencia solo con lo que hay (LiPo 3S directa para motores, power bank para la Pi y los ESP32; la 10S guardada), cables de cada motor, consumo y autonomía, y lista de verificación antes de conectar. `html/conexiones.html`: lo mismo como diagrama.
- `COMPRAS.md` — Lista de compras con casillas, del conexionado v0.4.
- `html/placa_s3.html` / `html/placa_wroom.html` — Placas de las ESP32 (05/10): cableado de cada periférico a su pin, montaje (S3 sobre la Freenove + dos perforadas solo con resistencias, sin capacitores desde el 13/10; WROOM HW-394 en shield de borneras + perforada de distribución, pines v0.5 del 12/10), tabla pin por pin y orden de armado y prueba.
- `html/seta.html` — La seta cable por cable (10/10): el bloque A corta el + del bus de 12 V y el B avisa al GPIO 47; qué tornillo es cuál (foto), los 4 cables numerados (directo a las borneras, sin capacitor), qué hace la Pi (solo software) y cómo probarla.

**R2 (robot móvil "Arturito R2D2")**
- `R2/Entrega 1/Entrega1.md` — E1 (30/08): estado del arte en cítricos, componentes (batería y LiDAR sin definir), pruebas de IMU/GPS/bumpers/ultrasonido con video.
- `R2/Entrega 2/Entrega2.md` — E2 (27/09, v2.1): diseño y primeros montajes: base de madera 400×400 mm, 2 ruedas motrices de ~150 mm + 2 locas, batería 36 V 4400 mAh, ubicación propuesta de sensores, estéreo de banco en cartón. MPU-6500 y ROS 2 Jazzy/Ubuntu 24.04.5 (corregido el 05/10).
- `R2/Entrega 3/Entrega3.md` — E3 (27/09): **dimensiones de la base**: caja en T de 40 cm de largo; adelante la parte ancha 40×23 cm (brazo, sobre base impresa en 3D), atrás la angosta 34×17 cm con las ruedas de tracción en rebajes de 3 cm; paredes de 18 cm, madera de 1 cm, 3 bumpers (frente y laterales) con final de carrera, ruedas de 15 cm × 6 cm. Figuras en Drive (enlaces del cuaderno).
- `R2/Entrega 4/Entrega4.ipynb` (y `.md`) — E4 (fecha 04/10; contenido al 08/10): **actuadores y autonomía**: selección (pares de tracción, J1-J3 y pinza), montaje, control en cascada, consumo, ciclo de cosecha (34,5 W, ~2,1 h con la LiPo; power bank ~5 h), circuito de potencia v0.6. Imágenes adjuntas en el cuaderno; diagramas editables en `Diagramas/*.drawio`. Participación y video: PENDIENTE.

**R1 (brazo)**
- `R1/Entrega 1/Entrega1_v1.md` — E1 (18/08): 4R = 3R de posición + J4 que rota la pinza; paralelogramo tipo uArm con motores en la base; 150/300/300/50 mm.
- `R1/Entrega 2/Entrega2_v1.md` — E2 (27/08): primer espacio de trabajo; límites q1 ±75°, q2 −25…135°, q3 ±50°; CAD de la pinza.
- `R1/Entrega 3/Entrega3.md` — E3 (13/09): cinemática directa (geometría y DH), cierre del cuatro barras, simulación 3D.
- `R1/Entrega 4/Entrega4.md` — E4 (23/09): cinemática inversa con filtros. **Medidas vigentes** (reemplazan a las de E1–E2 por la evolución del diseño): 150/350,22/329,51, l4 338, balancines 40 mm; **no es Grashof** (sugiere balancín de 60 mm).
- `R1/Entrega 5/Entrega 5.md` — E5 (27/09, versión final): lazo abierto. Base G = 1,58/(0,065s+1), articulación G = 1,33/(0,059s+1); zona muerta 16 % (25 % con carga) y 20-40 %; coincide con el firmware. Código en github.com/HecVelaz/pruebas-esp32.

**Referencias (.txt extraídos de PDF)**
- `R2/…/s10462-023-10674-2.txt` — Zhang 2024, revisión de cosecha automática.
- `R1/Entrega 2/Artículos…/`: `sensors-14-11557` (Font 2014, estéreo + brazo), `agriculture-14-01310` (Han 2024, efectores finales), `agronomy-16-01127` (Ghonimy 2026, integración), `N159.1 … Barrientos` (libro de texto).
- `R1/Entrega 3/Artículos/matecconf…04014.txt` — Schütz 2024, cinemática del uArm Swift.
- `R1/Entrega 4/artículos/`: Tao 2014 (paletizador 4-DOF), Nguyen 2024 (robot con paralelogramo), Gebel 2020 (síntesis del cuatro barras).

**Pendientes / inconsistencias**
1. La lista de componentes de R2 E1 no coincide con el hardware real (2 ESP32, L298N).
2. ~~R2 E2: MPU-6050 → MPU-6500; Humble/22.04.5 → Jazzy/24.04.5~~ y ~~R2 E3: drivers~~: corregidos el 05/10 (.md y .ipynb;
   E3 con el diseño v0.4: 5 IBT-2, 3 del brazo).

**Estructura del repo** (movido de `AGENTS.md` §3, 22/10)
- `docs/`: consignas, `TPF R1/` y `TPF R2/` (una carpeta por entrega), `fotos/` (`motor_j1/2/3`, `motor_traccion`, pinza, rueda,
  `bateria 1` = 10S, `bateria 2` = LiPo, `bateria 3` = power bank, `IMU` (GY-9250/6500), bumpers, `llaves` (seta y selector), `conectores` (XT60), `esp32 s3 wroom`, `esp32 wroom 32D`), `COMPRAS.md` (lista de
  compras con casillas), `INDICE.md`, `ARQUITECTURA.md`, `CONEXIONES.md`, `html/` (páginas: conexiones, potencia, placas, seta, continuidad de tracción y del brazo (`checklist_*`) y `pi5` (Pi, GPS, cámaras y USB); `html/fotos` es un enlace a `fotos/`),
  `manual/` (manual completo en LaTeX: `manual.tex` + `capitulos/`, PDF compilado; `capturar.py` regenera las figuras de los HTML),
  inventario, bitácora.
- `firmware/lib/`: drivers y lógica compartidos (`ControlArticulacion`, `EnlaceMicroRos`, BTS7960,
  EncoderPCNT, HCSR04, MPU9250, UP501). `firmware/brazo/` y `firmware/base/`: un proyecto PlatformIO por placa.
- `ros2_ws/src/brazo_ik/`: nodo de cinemática inversa; `ros2_ws/src/mision/`: FSM de la demo y TF cámara → brazo. `ros2_ws/src/simulacion/`: Gazebo Harmonic (hilera + robot). `vision/entrenamiento_limon/`: cuaderno de Colab del
  detector. `graphify-out/`: grafo del repo (local, fuera de git).
- `app/` (traída el 20/11 de la carpeta de Mathias, hecha con asistencia de IA): `android-app/` = app **Arturito** (Kotlin +
  Compose, tablet Xiaomi Pad 5; telemetría, mapa y geocerca, mando manual, visión, recolección) y `robot-bridge/` =
  puente FastAPI de la Pi (puerto 8001, `API_V1.md`) entre la app y ROS 2. `.firmware-build/` (local, fuera de git):
  compilación micro-ROS del brazo del 19/11 y respaldo de la flash de la WROOM.
