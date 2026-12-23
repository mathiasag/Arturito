# Estado — vision_estereo (2026-11-12, cierre de sesión)

> Foto del estado actual. Historia y mediciones viejas en `docs/BITACORA.md`; reglas en `AGENTS.md`.

## Hardware y montaje
- **Soporte en el mástil del robot, cámaras cabeza abajo**: `orientacion: 180` en `config/camaras.yaml`
  (libcamera aplica `Rotate180`, las imágenes salen derechas). Baseline 100 mm.
- Dos cámaras a 30 FPS; foco left 2,90 / right 2,15 dioptrías. Cam 0 = izquierda (verificado el 12/11 con las
  cámaras giradas).
- **Posición final: el soporte mira a la izquierda del robot (−x).** El soporte gira sobre el mástil como un
  bloque; se calibró mirando al frente y se giró después (dy tras el giro +0,17 px: no se movieron entre sí).
- **Cámara de referencia** (marco óptico RECTIFICADO de `left` = cam 0): en la posición final es la de **atrás**,
  ≈ **(330, 195, 327) mm** en el marco del brazo (x a la derecha, y adelante, z sobre la tapa, origen en J1;
  centro del mástil ≈ (330, 245) mm). La derecha (cam 1) queda adelante, ≈ (330, 295, 327). La izquierda es la del
  lado izquierdo del soporte mirando hacia donde apunta: si se gira el soporte, cambia cuál es en el robot.
- **El brazo ocupa la mitad izquierda de la imagen izquierda** (hasta u ≈ 280 px). Más allá de la zona ciega
  (u < ~190 px): un limón detrás del brazo no se ve. Los limones se localizan en la mitad derecha.

## Calibración en uso: `config/calibracion_mastil_20261221/` (21/12, sin tablero)
- Las cámaras se movieron entre sí (+11,3 px de diferencia vertical). Lentes y baseline del 12/11; el giro de la derecha se
  ajustó con puntos de la escena (0,17 px). Falta control con cinta y calibrar con tablero. Detalle en su `reporte.txt`.

## Calibración anterior: `config/calibracion_mastil/` (12/11)
- `datos/calibracion/20261112_173838`: 40 pares, 33 usados. RMS estéreo 0,22 px (mono 0,16 / 0,22), epipolar
  medio 0,19 px (p95 0,62), **baseline 100,3 mm**, fx rectificado 672,1 px, FOV 50,9° × 39,3°.
- Ventana de `limon` (z 0,40-0,95): disparidad 70-181 px, mide de 0,37 a 0,96 m.
- Limitaciones aceptadas: sin poses "cercanas" (tamaño > 0,45; la mayor 0,42) y sin cobertura de la columna
  izquierda de la imagen izquierda (el tablero se sale de la derecha; es zona ciega igual). Para agregar
  cercanas: `capturar --continuar` con el tablero apoyado.

## Mediciones con `calibracion_mastil`
- **Tablero contra cinta** (soporte al frente, `datos/pruebas/profundidad_tablero_mastil_20261112.log`):
  418,4 / 566,1 / 721,4 / 916,8 mm contra 400 / 550 / 700 / 900. **Desfase constante +18,2 mm (dispersión
  2,0)**, cuadrado 25,01-25,06 mm (escala bien). El desfase es el origen de la cinta (frente de la lente o del
  soporte contra el centro óptico); lo absorbe la TF cámara → brazo.
- **Limón en soporte fijo contra cinta** (posición final, SGBM, modelo `limon`,
  `datos/pruebas/limon_cinta_mastil_soporte_20261112.log`): 415,0 / 557,6 / 689,4 / 902,9 mm contra
  400 / 550 / 700 / 900. **Error Z +15 / +8 / −11 / +3 mm (medio +3,7, dispersión 9,3; ≤ 3,8 %)**, X +5 a
  +10 mm (sesgo +6,9), 3D máximo 15,8. Ruido ±2,5-3,3. Peor que el 01/10 (dispersión 3,9), dentro del agarre.
- **Limón en la mano: no sirve.** Disparidad válida en la caja 11 % (en soporte 91 %) y el localizador toma
  ruido: el ensayo en la mano dio dispersión 20 mm, sistemática. Probable: cámaras sin sincronizar + limón en
  movimiento (cambió también la luz, un aro, así que no se separaron las causas). Diagnóstico en
  `datos/pruebas/diag_550*`. **Los ensayos con limón van con el limón en un soporte fijo.**
- **Prueba de campo, arbusto en maceta, soporte a 0°, modelo v3, un solo limón** (12/11, medido a mano 15 s con
  el robot quieto en la marca; `datos/pruebas/limon_campo_mastil_v3_manual_20261112.log`): 557,3 / 709,8 /
  911,2 mm contra 550 / 700 / 900. **Error Z +7,3 / +9,8 / +11,2 mm (medio +9,4, dispersión 2)**, detección
  100 % (confianza 0,84-0,90), **posición solo en 67-71 % de las imágenes** (p10-p90 de Z < 1 mm).
- La guía automática de campo no sirve todavía: con ±10 cm de tolerancia registra mientras se mueve el robot
  (errores de ±5 cm, valores entre una marca y la otra); con dos limones visibles el localizador alterna entre
  ellos (publica el de mayor confianza). Logs `limon_campo_mastil_v3*_20261112.log`, descartados.

## Detector
- En uso para los ensayos: **`modelos/limon_yolo26n_v3_ncnn_model`** (YOLO26n, entrenado el 12/11; val P 0,97,
  R 0,91, mAP50 0,97, mAP50-95 0,77). Se pasa con `MODELO=` a `start_limon.sh` (sin `MODELO=` usa COCO).
  En la Pi también están v1 (`limon_yolo26n_ncnn_model`, 28/09) y v2 (28/10). Los ensayos de adentro del 12/11
  usaron la v1.

## Problemas conocidos
- `camera_node` a veces sigue vivo pero desaparece de ROS (`ros2 node list` vacío), o una cámara deja de
  publicar tras mover el soporte: reiniciar las cámaras.
- `guia_limon.py` no dibuja `/limon/guia` (ni la mira) hasta la primera `/limon/posicion`: la vista queda negra
  sin limón detectado. Mientras tanto, `/yolo/left/image_annotated`.
- `calibrar_estereo.py capturar` usa un núcleo entero (~1 cuadro/s procesado).
- Al cortar `limon.launch.py` con SIGINT, `rectify_node` y `disparity_node` hacen segfault (apport); no afecta.

## Al cierre
- Ver al pie de la bitácora del 12/11 qué quedó corriendo en la Pi.
