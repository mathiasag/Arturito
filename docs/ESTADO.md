# Estado — vision_estereo (2026-11-12)

> Movido desde `RULES.md` el 2026-10-22. Foto del estado actual; las reglas siguen en `RULES.md`.

## Hardware y configuración
- **Soporte en el mástil del robot, cámaras cabeza abajo** (28/10): `orientacion: 180` en `config/camaras.yaml`
  (libcamera aplica `Rotate180`, las imágenes salen derechas). Baseline 100 mm (antes 90 en el soporte de banco).
- Las dos cámaras transmiten a 30 FPS. Foco sin cambios: left 2,90 / right 2,15 dioptrías.
- **Orden izq/der verificado el 12/11 con el soporte girado**: la cámara 0 sigue siendo la izquierda (en el par,
  un objeto cercano sale ~60 px más a la derecha en cam 0 que en cam 1). No hubo que cambiar índices.
- **Cámara de referencia** (la "izquierda" del marco óptico RECTIFICADO, `left` = cam 0 = la de foco 2,90):
  con el soporte en su **posición final, mirando a la izquierda del robot (−x)**, es la de **atrás**,
  ≈ **(330, 195, 327) mm** en el marco del brazo (x a la derecha, y adelante, z sobre la tapa, origen en J1; centro
  del mástil ≈ (330, 245) mm; la derecha, cam 1, queda adelante en ≈ (330, 295, 327)). Verificado el 12/11:
  parado detrás de las cámaras, la del lado izquierdo es `left`. Antes del giro (soporte mirando a +x) la izquierda
  era la de adelante: la izquierda es siempre la del lado izquierdo del soporte mirando hacia donde apunta.
- El soporte gira sobre el mástil como un bloque: la calibración se hizo **mirando al frente** (de costado el
  brazo tapaba el tablero) y después se giró a su posición final, mirando a la izquierda. **Control tras el giro
  (12/11)**: con puntos SIFT de la escena rectificados con `calibracion_mastil`, error vertical mediano +0,17 px
  (p10 −0,63, p90 +0,65; 106 puntos): las cámaras no se movieron entre sí. (Con el tablero no se pudo: el brazo
  tapa media imagen izquierda.) Tras el giro la cámara derecha dejó de publicar hasta reiniciar las cámaras.
- El brazo se ve en la imagen izquierda. Para la calibración solo molesta si tapa el tablero; para localizar,
  donde cae en el borde izquierdo ya es zona ciega de la disparidad.
- Al cortar `limon.launch.py` con SIGINT, `rectify_node` y `disparity_node` hacen segfault (apport); no afecta.
- `camera_node` a veces sigue vivo pero desaparece de ROS (`ros2 node list` vacío): reiniciar las cámaras.
- `guia_limon.py` no dibuja `/limon/guia` (ni la mira) hasta recibir la primera `/limon/posicion`: sin limón
  detectado la vista queda negra y no hay cómo ubicar la mira. Usar `/yolo/left/image_annotated` mientras tanto.
- `calibrar_estereo.py capturar` usa un núcleo entero (~1 cuadro/s procesado).

## Calibración en uso: `config/calibracion_mastil/` (12/11)
- Capturas `datos/calibracion/20261112_173838`: 40 pares, 33 usados (3 sin detección precisa, 4 con error alto).
  RMS estéreo 0,22 px (mono 0,16 / 0,22), epipolar medio 0,19 px (p95 0,62), **baseline 100,3 mm**,
  fx rectificado 672,1 px, FOV rectificado 50,9° × 39,3°.
- **Sin poses "cercanas"** (tamaño > 0,45; la mayor fue 0,42): de cerca la herramienta no guardaba (quietud
  < 0,8 px, desfase < 20 ms, tablero entero en las dos). Para agregarlas: `capturar --continuar` con el tablero
  apoyado, no en la mano.
- **Columna izquierda de la imagen izquierda sin cobertura**: el tablero ahí se sale de la imagen derecha (la
  derecha ve todo corrido 50-150 px a la izquierda según la distancia). Es la misma franja de la zona ciega de la
  disparidad, así que se aceptó.
- Historial: `calibracion_soporte_2` (01/10, soporte de banco sin girar, RMS 0,36, epipolar 0,08, baseline
  89,5 mm, ventana de `limon` 61-156 px) ya no vale con las cámaras giradas y en el mástil.

## Mediciones
### 12/11 — calibración del mástil, soporte mirando al frente
- Tablero centrado en el eje y de frente (`medir_profundidad_tablero.py --distancias 400 550 700 900`, log
  `datos/pruebas/profundidad_tablero_mastil_20261112.log`): estéreo 418,4 / 566,1 / 721,4 / 916,8 mm contra
  cinta 400 / 550 / 700 / 900. **Error +16 a +21 mm, medio +18,2, dispersión 2,0 mm**: desfase constante, no
  crece con Z. El cuadrado medido da 25,01-25,06 mm (+0,04 a +0,24 %): la escala está bien. El desfase es el
  origen de la cinta (centro óptico detrás del vidrio, y tal vez la cinta apoyada en el frente del soporte);
  se absorbe al medir la TF cámara → brazo. Ruido ±0,5-5,4 mm, `dy` −0,36 a −0,56 px.

### 12/11 — limón contra cinta, soporte en posición final (mirando a la izquierda)
- `start_limon.sh` (SGBM, modelo `limon`; ventana 70-181 px, 0,37-0,96 m) + `guia_limon.py --distancias 400 550
  700 900`, log `datos/pruebas/limon_cinta_mastil_20261112.log`: estéreo 414,4 / 586,8 / 697,0 / 883,3 mm contra
  cinta 400 / 550 / 700 / 900. **Error Z +14,4 / +36,8 / −3,0 / −16,7 mm (medio +7,9, dispersión 20,0)**, X −8 a
  +8 mm, 3D máximo 38 mm. Ruido de cada medición ±1,7-3,3 mm.
- Mucho peor que el tablero (dispersión 2,0) y que el limón del 01/10 (3,9). No parece la calibración (el tablero
  a las mismas Z da desfase constante). Sospechas: colocación del limón contra la cinta; brazo (más cerca) o
  fondo dentro de la caja de YOLO, con el brazo ocupando la mitad izquierda de la imagen izquierda (llega a
  u ≈ 280 px). Repetición de 550 y 900 (`limon_cinta_mastil_repeticion_20261112.log`): +41,8 y −9,4 mm,
  sistemático.
- **Causa: el limón estaba en la mano.** Diagnóstico de un cuadro a ~550 mm (`datos/pruebas/diag_550*`): en la
  mano, solo 11 % de disparidad válida en el centro de la caja y el localizador tomó ruido (372,6 mm, manchas en
  la disparidad máxima); en un soporte fijo (con aro de luz), 91 % válido, 1511 puntos, Z 552,2 mm (p5-p95
  548-566). Probable: las cámaras no disparan sincronizadas y el limón se mueve. Cambió también la luz (aro),
  así que no se separaron las dos causas. **Los ensayos con limón van con el limón en un soporte fijo.**
- **Ensayo válido, limón en soporte** (`limon_cinta_mastil_soporte_20261112.log`): estéreo 415,0 / 557,6 /
  689,4 / 902,9 mm contra cinta 400 / 550 / 700 / 900. **Error Z +15,0 / +7,6 / −10,6 / +2,9 mm (medio +3,7,
  dispersión 9,3; ≤ 3,8 %)**, X +4,7 a +10,2 mm (medio +6,9, dispersión 2,1), 3D máximo 15,8 mm. Ruido ±2,5-3,3.
  Peor que el 01/10 con SGBM (dispersión 3,9) pero dentro del ±4 % del agarre.

### 01/10 — calibración `soporte_2` (historial, otro montaje)
- Tablero contra cinta: error −14 a +3 mm (≤ 3 %). Limón contra cinta: BM error −0,4 a +21 mm; SGBM +4 a
  +15 mm (dispersión 3,9 contra 8,3 de BM). Limón a los costados (SGBM): error Z +2 a +13 mm, X −10 a +17 mm.
  Logs en `datos/pruebas/*_20261001.log`.

## A medias
- Prueba de campo (limón en un arbusto): lanzada el 01/10 y cancelada sin mediciones. Ver `docs/PENDIENTES.md`.
