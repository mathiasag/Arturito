# Decisiones — vision_estereo

> Movido desde `RULES.md` el 2026-10-22.

## Configuración única de cámaras en `config/camaras.yaml` (01/10)
- La leen `launch/camaras_comun.py` (y por él `camaras.launch.py`, `estereo.launch.py`, `limon.launch.py`,
  `start_cameras.sh`) y las herramientas de calibración, para no repetir índices, foco ni modo de sensor a mano en
  varios lados.

## SGBM como algoritmo por defecto (01/10)
- SGBM es el valor por defecto de `start_limon.sh` y `limon.launch.py` desde el 01/10 (BM sigue disponible con
  `ALGORITMO=0`).
- Por qué: en el ensayo del limón contra cinta, SGBM dio dispersión 3,9 mm contra 8,3 de BM, ruido ±0,3-0,9 mm
  contra ±2-3 mm y ~1000 puntos por limón contra ~500. Costo: disparidad a ~2,5 Hz contra ~10 de BM.
  Datos en `docs/ESTADO.md`.

## FPS menores en `estereo` y `limon`
- Las cámaras van a 30 FPS, pero a 10 en `estereo` y `limon`, para dejar CPU de la Pi 5 a rectificación,
  disparidad y YOLO.

## Calibraciones descartadas (historial)
- v2 (`config/calibracion_2304x1296/`, baseline 99,3 mm, f ≈ 680 px): del montaje de cartón. Reemplazada por
  `config/calibracion_soporte_2/` (soporte rígido).
- v1 (`config/calibracion/*_corregida.yaml`, f ≈ 1076,5 px): de la configuración vieja (left = cámara 1, modo por
  defecto, autofoco). Ya no la usa nada; queda como historial.
