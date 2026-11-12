# Pendientes — vision_estereo

> Movido desde `RULES.md` el 2026-10-22. Ordenados por prioridad.

1. **Soporte en su posición final** (mirando a la izquierda): girarlo, controlar `dy` con unas poses del tablero
   (`medir_profundidad_tablero.py`, sin `--distancias`) y repetir la prueba de tapar la cámara para saber si la
   izquierda (`left` = cam 0) queda adelante o atrás (ver `docs/ESTADO.md`).
2. **Ensayo con el limón** con `calibracion_mastil` (`start_limon.sh` + `guia_limon.py --distancias 400 550 700 900`).
3. **Prueba de campo** (limón en un arbusto a 40/55/70/90 cm): `guia_limon.py --campo --distancias 400 550 700 900`
   con `start_limon.sh` (modelo `limon`). Además de Z, anota % de imágenes con detección, confianza media y % con
   posición. Lanzada el 01/10 y cancelada sin mediciones. Al aire libre ojo con las NoIR (sin filtro IR, con sol los
   colores salen rosados y el detector puede fallar).
4. Medir la TF cámara → brazo con el soporte en el robot, en pruebas-esp32 (`cinematica.py` / `punta.py`).
   Datos de partida en `docs/ESTADO.md` (posiciones de las cámaras en el marco del brazo, cámara de referencia).
   Absorbe el desfase de +18 mm del origen de la cinta.
5. Probar `mision` con el brazo real.
