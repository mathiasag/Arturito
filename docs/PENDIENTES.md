# Pendientes — vision_estereo

> Movido desde `RULES.md` el 2026-10-22. Ordenados por prioridad.

1. **Ensayo con el limón**: hecho el 12/11 con dispersión 20 mm (ver `docs/ESTADO.md`). Repetir 550 y 900 mirando
   `/limon/guia` (¿brazo o fondo en la caja de YOLO? ¿cinta desde la lente de atrás?).
2. **Prueba de campo** (limón en un arbusto a 40/55/70/90 cm): `guia_limon.py --campo --distancias 400 550 700 900`
   con `start_limon.sh` (modelo `limon`). Además de Z, anota % de imágenes con detección, confianza media y % con
   posición. Lanzada el 01/10 y cancelada sin mediciones. Al aire libre ojo con las NoIR (sin filtro IR, con sol los
   colores salen rosados y el detector puede fallar).
3. Medir la TF cámara → brazo con el soporte en el robot, en pruebas-esp32 (`cinematica.py` / `punta.py`).
   Datos de partida en `docs/ESTADO.md` (posiciones de las cámaras en el marco del brazo, cámara de referencia).
   Absorbe el desfase de +18 mm del origen de la cinta.
4. Probar `mision` con el brazo real.
