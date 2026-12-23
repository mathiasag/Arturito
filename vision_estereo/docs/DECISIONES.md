# Decisiones — vision_estereo

> Movido desde `AGENTS.md` el 2026-10-22.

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

## Calibrar con el soporte mirando al frente (12/11)
- Con el soporte mirando de costado, el brazo tapaba el tablero. Se giró el soporte entero sobre el mástil para
  que mire al frente, se calibró ahí (`calibracion_mastil`) y la idea es dejarlo mirando a la izquierda.
- Vale porque la calibración estéreo depende solo de la posición relativa de las cámaras, el foco, el modo y la
  orientación, no de hacia dónde mira el soporte. La TF cámara → brazo se mide con el soporte ya en su posición
  final. Al girarlo, controlar `dy` y repetir qué cámara es la izquierda (ver `docs/ESTADO.md`).

## Calibración sin poses cercanas ni columna izquierda (12/11)
- Se aceptó `calibracion_mastil` así: la columna izquierda es zona ciega de la disparidad igual, y el ensayo
  contra cinta dio escala correcta (cuadrado +0,04 a +0,24 %) con desfase constante +18 mm (origen de la cinta).
  Si el ensayo con el limón da peor, agregar cercanas con `capturar --continuar` (tablero apoyado).

## Ensayos con el limón en un soporte fijo (12/11)
- En la mano, la disparidad sobre el limón cae al 11 % y el localizador toma ruido (dispersión 20 mm, sistemática);
  en un soporte fijo, 91 % y dispersión 9,3 mm. Los ensayos contra cinta se hacen con el limón quieto en un
  soporte. Datos en `docs/ESTADO.md`.

## Calibraciones descartadas (historial)
- `config/calibracion_soporte_2/` (01/10): soporte de banco, cámaras sin girar, baseline 89,5 mm. Reemplazada
  por `config/calibracion_mastil/` al montar el soporte en el mástil cabeza abajo.
- v2 (`config/calibracion_2304x1296/`, baseline 99,3 mm, f ≈ 680 px): del montaje de cartón. Reemplazada por
  `config/calibracion_soporte_2/` (soporte rígido).
- v1 (`config/calibracion/*_corregida.yaml`, f ≈ 1076,5 px): de la configuración vieja (left = cámara 1, modo por
  defecto, autofoco). Ya no la usa nada; queda como historial.
