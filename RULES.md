# RULES.md — vision_estereo

**Hablar siempre en castellano** (rioplatense, como el usuario). Nunca pasar al inglés.

## 1. Proyecto
Visión estéreo del robot recolector de limones "Arturito R2D2" (repo hermano: `~/Documentos/recolector_de_frutas`,
que tiene el contexto general del robot en su `RULES.md`). Este repo: dos cámaras Raspberry Pi Camera Module 3
NoIR (IMX708) en una Pi 5 con ROS 2 Jazzy → rectificación → disparidad SGBM → YOLO (NCNN) → `/limon/posicion`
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
- **Configuración única: `config/camaras.yaml`** (desde el 01/10). La leen `launch/camaras_comun.py` (y por él
  `camaras.launch.py`, `estereo.launch.py`, `limon.launch.py`, `start_cameras.sh`) y las herramientas de calibración.
  No poner índices, foco ni modo de sensor a mano en otro lado.
- **Orden físico** (verificado el 26/09 y de nuevo el 01/10 con la paralaje de un objeto cercano):
  **cámara 0 de libcamera = izquierda**, cámara 1 = derecha (mirando hacia donde apuntan).
- Sensor completo 2304:1296 a 640x480, foco fijo (left 2,90 / right 2,15 dioptrías), 30 FPS
  (10 en `estereo` y `limon`, para dejar CPU). `start_cameras_full.sh` quedó como alias de `start_cameras.sh`.
- La calibración vale solo para el mismo índice, modo de sensor, resolución y foco con que se capturó, y mientras
  las cámaras no se muevan entre sí.
- **En uso: `config/calibracion_soporte_2/`** (soporte rígido, 01/10; capturas `datos/calibracion/20261001_205848`):
  34 pares, RMS estéreo 0,36 px, epipolar medio 0,08 px (p95 0,21), baseline 89,5 mm (con regla: 90 mm),
  f rectificada 654,3 px.
  Ventana de `limon` 61-156 px (0,38-0,96 m). Una primera sesión el mismo día (`20261001_203622`, baseline
  89,7 mm) dio lo mismo: cruzadas, cada calibración alinea las fotos de la otra con ~0,2 px de error vertical. Para recalibrar: `calcular --salida config/calibracion_<nombre>` y
  apuntar `calibracion:` de `camaras.yaml`.
- v2 (`config/calibracion_2304x1296/`, baseline 99,3 mm, f ≈ 680 px): del montaje de cartón, historial.
- v1 (`config/calibracion/*_corregida.yaml`, f ≈ 1076,5 px): de la configuración vieja (left = cámara 1, modo por
  defecto, autofoco). Ya no la usa nada; queda como historial.
- Herramientas: `ajustar_foco.py` (foco por cámara, tablero a la distancia de trabajo), `calibrar_estereo.py
  capturar|calcular` (tablero 9×6 esquinas, cuadrado de 25 mm), `medir_profundidad_tablero.py` (control de escala
  y planitud tras calibrar; con `--distancias`, ensayo guiado contra cinta), `guia_limon.py` (con `start_limon.sh`:
  zona ciega de BM sombreada, mira en el eje y ensayo de `/limon/posicion` contra cinta, en `/limon/guia`).
- Zona ciega: la disparidad empieza en u ≈ min_disparity + rango + 7 (con la calibración actual, ~163 px de 640):
  un limón en el cuarto izquierdo de la imagen izquierda se detecta pero no se localiza.
- `limon.launch.py` calcula la ventana de disparidad (SGBM por defecto; BM con `ALGORITMO=0`) desde la calibración de `camaras.yaml` (rango
  `z_min`-`z_max`) y la loguea al arrancar.

## 6. Estado (2026-10-01, cierre de sesión)
- Cinta CSI reemplazada: **las dos cámaras transmiten a 30 FPS**.
- Configuración de cámaras unificada en `config/camaras.yaml` y probada en la Pi (cámaras a 30 FPS, `limon.launch.py`
  con rectificación y disparidad a 10 Hz). Al cortar `limon.launch.py` con SIGINT, `rectify_node` y
  `disparity_node` hacen segfault (apport); no afecta el funcionamiento.
- Recalibrado con el soporte rígido (01/10, §5). Los avisos `CAMARAS MOVIDAS` de `calibrar_estereo.py capturar`
  pueden ser falsos: la referencia se arma con los primeros 10 pares, y si son todos lejanos falla en las poses
  cercanas (sesión 2: 18 avisos de +3 a +11 px, pero cruzando sesiones el soporte no se movió). Conviene que
  los primeros 10 pares incluyan poses cercanas.
- Baseline verificado con regla (90 mm). Ensayo de profundidad con el tablero centrado en el eje y de frente
  (`medir_profundidad_tablero.py --distancias 400 550 700 900`, log en `datos/pruebas/profundidad_tablero_20261001.log`):
  estéreo 387,5 / 536,2 / 702,7 / 898,7 mm contra cinta 400 / 550 / 700 / 900 (error -14 a +3 mm, ≤ 3 %).
  El cuadrado medido da +0,4 % a 0,39 m y +1,0 % a 0,90 m: Z sobreestimada ~1 % a 0,9 m (sesgo de disparidad
  ~-0,6 px), dentro de la precisión que pide el agarre. La dispersión contra la cinta (±7 mm) es sobre todo de
  la colocación a mano y del origen de la cinta (frente de la lente, no el centro óptico).
- **Primer ensayo con un limón real (01/10)**, `start_limon.sh` con el modelo `limon` + `guia_limon.py --distancias
  400 550 700 900` (log en `datos/pruebas/limon_cinta_20261001.log`): YOLO lo detecta (confianza 0,41-0,88,
  mediana 0,80) y `/limon/posicion` da 409,5 / 549,6 / 717,1 / 921,4 mm contra cinta 400 / 550 / 700 / 900
  (error -0,4 a +21 mm; tres de cuatro ~+2,4 %, ruido ±2-3 mm) con BM.
- Mismo ensayo con SGBM (`ALGORITMO=1`, log `datos/pruebas/limon_cinta_sgbm_20261001.log`): 409,3 / 554,3 /
  712,5 / 914,6 mm (error +4 a +15 mm, dispersión 3,9 mm contra 8,3 de BM), ruido ±0,3-0,9 mm (uno ±3,8) y
  ~1000 puntos por limón (BM ~500). Disparidad a ~2,5 Hz (BM ~10). Queda un desfase de ~+1 cm que puede ser
  el origen de la cinta (frente de la lente contra centro óptico) más ~+1 % de escala.
- SGBM es el valor por defecto de `start_limon.sh` y `limon.launch.py` desde el 01/10.
- Limón a los costados (01/10, SGBM, `guia_limon.py --puntos 400,-100 400,70 550,-150 550,100 700,-200 700,120`,
  log `datos/pruebas/limon_costados_regla_20261001.log`): lateral con una regla perpendicular a la cinta, la cinta
  alineada antes con el eje (x ≈ 0 a 40 y 70 cm). Error Z +2 a +13 mm (+0,4 a +3 %), error X -10 a +17 mm (medio
  +0,2, dispersión 8,3), 3D máximo 17 mm. Correrse del eje no empeora Z. Un primer intento llevando el limón a la
  mira dio X circular (la mira sale del propio estéreo): fuera del eje la guía tolera 4 cm en X y manda la regla.
- Prueba de campo (limón en un arbusto a 40/55/70/90 cm): `guia_limon.py --campo --distancias 400 550 700 900`
  con `start_limon.sh` (modelo `limon`). Además de Z, anota % de imágenes con detección, confianza media y % con
  posición. Lanzada el 01/10 y cancelada sin mediciones: **pendiente**. Al aire libre ojo con las NoIR (sin filtro
  IR, con sol los colores salen rosados y el detector puede fallar).
- Próximo: la prueba de campo; después medir la TF cámara → brazo con el soporte en el robot y probar `mision`
  con el brazo real.
- Al cerrar la sesión del 01/10 quedó todo apagado en la Pi (cámaras, `start_limon.sh`, `web_video_server`).
- Detector de limones (`modelos/limon_yolo26n_ncnn_model`, solo en la Pi): sin probar con limones reales.
