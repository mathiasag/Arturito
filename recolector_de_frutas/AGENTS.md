# AGENTS.md — recolector_de_frutas

**Hablar siempre en castellano** (rioplatense, como el usuario): respuestas, avisos intermedios y explicaciones,
también en sesiones largas o mientras se depura. Nunca pasar al inglés.

## Proyecto
Robot móvil autónomo recolector de limones "Arturito R2D2" (Grupo 2, FIUNA Mecatrónica, 2026S2). **Robótica I**
evalúa el brazo; **Robótica II**, el robot móvil con ROS 2. Objetivo mínimo: **el robot se mueve, detecta el limón con
YOLO, lo localiza con estéreo y lo agarra** (`docs/ARQUITECTURA.md`). **Fecha límite: a confirmar** (presentación final recalendarizada; antes 17/12, 4/12 y 27/11).

## Hardware clave (detalle en `docs/CONEXIONES.md` y `docs/ARQUITECTURA.md`)
- Pi 5 (Ubuntu 24.04, ROS 2 Jazzy; `r2d2@100.116.96.71`, Tailscale `r2d2-desktop`): visión estéreo + YOLO, IK,
  misión, GPS. Habla por USB (micro-ROS) con la **ESP32-S3** (base: tracción, sensores, seta, batería) y la
  **ESP32-WROOM-32D** (brazo RRR: J1-J3 con IBT-2, 2 servos).
- Base en T de madera (40 cm), tracción atrás con 2× 42GM-895H e IBT-2; brazo tipo uArm (herramienta siempre
  horizontal) atrás a la izquierda. 2 cámaras NoIR por CSI en un mástil adelante a la derecha, mirando a la izquierda
  y cabeza abajo (estéreo, baseline 100 mm).
- Potencia v0.6: LiPo 3S directa al bus de 12 V; Pi y ESP32 con el power bank. La demo es **afuera** (banderín ArUco
  y 2 o 3 arbolitos).

## Reglas
- **El estado va en `docs/ESTADO.md`, nunca en `AGENTS.md`.** Este archivo solo cambia si cambia una regla.
  Al cerrar o retomar una sesión, usar los procedimientos de la raíz en `../AGENTS.md`. Antes de push o de sincronizar la Pi, seguir `.agents/commands/verificar-robot.md`.
- **Hardware: trabajar con lo que hay, no con lo ideal** (sin presupuesto ni tiempo). Antes de proponer un circuito,
  componentes o un cambio de hardware: revisar `docs/fotos/` y `docs/Componentes_inventario.md` y **preguntar qué hay**
  si no hay certeza. Solo si es imposible con lo disponible: explicar por qué y proponer lo más simple y barato.
- **Pines de la S3 vigentes = los de `bb9263d`**: los v0.8 "por lado" se revirtieron el 16/10 a pedido del usuario;
  **no volver a proponerlos**. Pines solo en `include/pins.h` de cada placa.
- **Simulación aislada:** `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` en el launch y en cada terminal; si no, ve y comanda
  los ESP32 reales de la Pi (dominio 0). Con el robot real, no dejar agentes corriendo con el brazo armado si no se usa.
- **10S guardada:** si vuelve, buck 1 y divisor 120 k / 8,2 k **antes** de conectarla (el de 30 k quema el GPIO 1).
- **Seta:** el bloque B va al **GPIO 47, nunca al 1**. Bus de 12 V sin capacitores.
- **Apagar los 12 V antes de flashear o resetear** un ESP32. Solicitar confirmación física al usuario antes de ejecutar el comando y usar `../scripts/confirmar_12v.sh`.
- **No leer PDF** (bloqueados): usar sus `.txt`/`.md`. Los `.ipynb` se pueden leer; preferir su `.md` si existe.
- ROS 2: unidades SI y `frame_id` explícito; `colcon test`. Firmware: `pio test` y `pio run` sin warnings antes de un commit.
- Commits en castellano en `main`; push a GitHub (`HecVelaz/recolector_de_frutas`, **público**: sin claves ni fotos con personas) solo si el usuario lo pide.
- **Roles:** cualquier agente puede implementar, compilar, probar y revisar según el encargo del usuario. Una revisión solicitada se hace en solo lectura, y los hallazgos confirmados pueden aplicarse cuando el encargo lo autorice. Consultar `git log` y `git status` al iniciar.
- **Cuidar el contexto:** buscar primero (`grep -n`) y leer solo las líneas necesarias; nada de volcar archivos enteros ni
  releer lo ya leído. Salidas largas (revisión, compilación, logs): a un archivo y mostrar el final. Al cambiar de tarea,
  registrar el estado con el procedimiento de cierre.
- **Bitácora:** `docs/BITACORA.md` es el mes en curso; lo anterior, en `docs/bitacora/`. No leerla entera: buscar con
  `grep -rn` en las dos y agregar la entrada nueva al final con `cat >>`. Al empezar un mes, mover el anterior a
  `docs/bitacora/AAAA-MM.md`.
- `PENDIENTES.md` lleva solo lo vigente (< 8 KB): lo hecho se borra de ahí y va a la bitácora.
- graphify (`graphify query`) para preguntas amplias sobre el código; sus aristas INFERRED pueden estar mal: confirmar
  en el archivo. Rehacerlo con `--code-only` (no gasta tokens; `.graphifyignore` deja afuera `docs/`); con
  documentos cuesta ~75-115 k tokens por tanda: solo si el usuario lo pide.
- Valores marcados `MEDIR` en el código son provisorios: no darlos por medidos ni copiarlos a una entrega como reales.
- Reglas que valen solo para una carpeta, en sus `AGENTS.md` y en `.agents/rules/`: entregas
  (`docs/TPF R*/`), páginas HTML (`docs/html/`) y visión (`vision/`, `ros2_ws/src/{mision,simulacion}/`).
- Videos (~500 MB) y artículos de terceros fuera de git.

## Qué leer para cada cosa
| Para… | Leer |
|---|---|
| Empezar una sesión | `docs/ESTADO.md`, `docs/PENDIENTES.md`, `git log --oneline -5`, `git status` (o `/retomar`) |
| Índice de todos los documentos y estructura del repo | `docs/INDICE.md` |
| Lo hecho día por día, mediciones, revisiones de código | `docs/BITACORA.md` (mes en curso) y `docs/bitacora/` (con `grep`) |
| Por qué se decidió algo | `docs/DECISIONES.md` |
| Pines, potencia, borneras, autonomía, IDs de las páginas publicadas | `docs/CONEXIONES.md` |
| Diagramas y cableado | `docs/html/` (`conexiones`, `potencia`, `placa_s3`, `placa_wroom`, `seta`, `checklist_*`, `pi5`) |
| Arquitectura del objetivo mínimo, nodos, FSM | `docs/ARQUITECTURA.md` |
| Manual completo (LaTeX) | `docs/manual/` |
| Firmware, PlatformIO, flasheo, micro-ROS | `firmware/AGENTS.md` |
| Entregas en Colab/Drive | `docs/TPF R1/AGENTS.md` |
| Herramientas opcionales, verificaciones y procedimientos locales | `docs/FLUJO_DE_TRABAJO.md` |
| Inventario y compras | `docs/Componentes_inventario.md`, `docs/COMPRAS.md`, `docs/fotos/` |
| IK, misión, simulación | `ros2_ws/src/{brazo_ik,mision,simulacion}/` (README de cada paquete) |
| Visión estéreo + YOLO | módulo `../vision_estereo` (su `AGENTS.md`); datos en `docs/ESTADO.md` |
| Entrenamiento del detector | `vision/entrenamiento_limon/` |

## Al compactar
Conservar comandos usados, hashes de commits, mediciones con sus unidades, qué placa o nodo se tocó y qué falta.
