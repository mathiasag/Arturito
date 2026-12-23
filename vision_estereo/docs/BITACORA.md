# Bitácora — vision_estereo

> Una entrada por sesión, la más nueva arriba. El estado actual va en `docs/ESTADO.md`.

## 2026-12-21 — Recalibración sin tablero

Cámaras corridas entre sí; giro relativo recalculado con la escena (`config/calibracion_mastil_20261221/reporte.txt`).
Detalle en la bitácora de `recolector_de_frutas`, 21/12.

## 2026-11-12 — Calibración en el mástil y ensayo del limón

**Contexto**: el soporte estéreo quedó montado en el mástil del robot con las cámaras cabeza abajo
(`orientacion: 180`, commit 940548d del 28/10). La calibración `soporte_2` ya no valía.

**Hecho**
- Pi sincronizada: tenía la orientación sin commitear (idéntica a 940548d, que no estaba en GitHub). Se descartó la
  copia y se llevó el commit con `git bundle` (así todos los commits del día, hasta el push del final).
- Orden izq/der con las cámaras giradas: la cam 0 sigue siendo la izquierda (paralaje de la planta, ~60 px).
- Captura de calibración con el soporte **mirando al frente** (de costado, el brazo tapaba el tablero):
  `datos/calibracion/20261112_173838`, 40 pares. Problemas: la columna izquierda de la imagen izquierda no se
  puede cubrir (el tablero se sale de la imagen derecha) y las poses cercanas no se guardaban (quietud < 0,8 px y
  desfase < 20 ms con el tablero en la mano); la mayor quedó en tamaño 0,42 (umbral "cerca" 0,45).
- `calcular --salida config/calibracion_mastil` (b55bde5): 33 pares usados, RMS 0,22 px, epipolar 0,19 px
  (p95 0,62), baseline 100,3 mm, fx 672,1 px.
- Tablero contra cinta, mirando al frente (`profundidad_tablero_mastil_20261112.log`): error +16 a +21 mm,
  desfase constante +18,2 (dispersión 2,0), cuadrado 25,01-25,06 mm.
- Soporte girado a su posición final (mirando a la izquierda): la derecha dejó de publicar hasta reiniciar las
  cámaras. Control de alineación con SIFT de la escena rectificada: dy mediano +0,17 px. Cámara izquierda = la de
  atrás (antes del giro era la de adelante). Con el tablero no se pudo (el brazo tapa media imagen).
- Limón contra cinta **en la mano** (`limon_cinta_mastil_20261112.log`): error +14 / +37 / −3 / −17 mm
  (dispersión 20); repetido 550 y 900: +42 / −9 (sistemático).
- Diagnóstico de un cuadro (script ad hoc, imágenes en `datos/pruebas/diag_550*`): en la mano 11 % de disparidad
  válida en la caja y Z de ruido (372,6 mm); en soporte fijo con aro de luz 91 % y Z 552,2 mm.
- Limón **en soporte** (`limon_cinta_mastil_soporte_20261112.log`): error +15 / +8 / −11 / +3 mm (medio +3,7,
  dispersión 9,3), X +5 a +10 mm, 3D máximo 15,8.

**Comandos útiles**
- Llevar commits a la Pi sin push: `git bundle create /tmp/o.bundle <desde>..main`, `scp`, y en la Pi
  `git pull --ff-only /tmp/o.bundle main`.
- Cuadro de cada cámara por ROS (no hay `rpicam-still` en la Pi): suscribirse a `/left|right/image_raw` (bgra8).
- Por SSH, `pkill -f` corta la sesión si el patrón aparece en **cualquier parte** del comando (pasó dos veces, una
  con `[g]uia_limon` y el nombre del script más adelante en el mismo comando). Matar por PID o en un ssh aparte.
- Un `while pgrep -f "<patrón>"` dentro de `ssh '...'` se encuentra a sí mismo y no termina nunca.

**Commits**: b55bde5, 15f4785, bbfab26, 99d61b6, f4fac8a (+ 940548d del 28/10); push a GitHub al final.

**Después del cierre (misma tarde)**
- Altura: tapa a 25,5-26 cm del suelo, cámaras a ~58,5 cm; los limones del arbusto cuelgan a 30-60 cm. A 0° y
  40-55 cm solo se ven los de ≳ 40 cm; con el soporte inclinado ~15° se verían todos desde 40 cm. Se probó a 0°.
- Modelo: los ensayos usaban la v1; se pasó a la **v3** (`limon_yolo26n_v3_ncnn_model`, idéntica a la descarga
  `R2_TPF2026S2_limones/best_ncnn_model`).
- Campo con la guía automática: dos limones visibles (el localizador alterna) y registro mientras se mueve el
  robot (tolerancia ±10 cm): errores ±5 cm, descartado.
- Campo a mano (`medir_campo.py` ad hoc: 15 s de `/limon/posicion` y `/yolo/detecciones` tras "listo"): un limón,
  robot quieto: +7,3 / +9,8 / +11,2 mm a 550 / 700 / 900, detección 100 %, posición 67-71 %.
- Al final quedaron corriendo en la Pi `start_limon.sh` (v3) y `web_video_server`.

## 2026-10-01 — Soporte rígido, calibración `soporte_2` y ensayos (resumen, del `AGENTS.md` viejo)
- Cinta CSI reemplazada: las dos cámaras a 30 FPS. Configuración única en `config/camaras.yaml`.
- `calibracion_soporte_2` (`datos/calibracion/20261001_205848`): 34 pares, RMS 0,36 px, epipolar 0,08 px,
  baseline 89,5 mm (regla: 90), f 654,3 px, ventana de `limon` 61-156 px. Una primera sesión el mismo día
  (`20261001_203622`) dio lo mismo.
- Tablero contra cinta: 387,5 / 536,2 / 702,7 / 898,7 mm contra 400 / 550 / 700 / 900 (−14 a +3 mm).
- Limón contra cinta: BM 409,5 / 549,6 / 717,1 / 921,4 mm; SGBM 409,3 / 554,3 / 712,5 / 914,6 mm (dispersión 3,9
  contra 8,3, ~1000 puntos por limón contra ~500, disparidad a ~2,5 Hz contra ~10). Limón a los costados (SGBM,
  regla): error Z +2 a +13 mm, X −10 a +17 mm. Logs en `datos/pruebas/*_20261001.log`.
- Prueba de campo lanzada y cancelada sin mediciones.
