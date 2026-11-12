# Pendientes — vision_estereo

> Movido desde `RULES.md` el 2026-10-22. Ordenados por prioridad.

1. `guia_limon.py`: dibujar la mira en `/limon/guia` aunque todavía no haya `/limon/posicion`.
2. **Prueba de campo** (limón en un arbusto a 40/55/70/90 cm): `guia_limon.py --campo --distancias 400 550 700 900`
   con `start_limon.sh` (modelo `limon`). Además de Z, anota % de imágenes con detección, confianza media y % con
   posición. Con viento el limón se mueve: ver si falla como en la mano (ESTADO, 12/11). Al aire libre ojo con
   las NoIR (sin filtro IR, con sol los colores salen rosados y el detector puede fallar).
3. Medir la TF cámara → brazo con el soporte en el robot, en pruebas-esp32 (`cinematica.py` / `punta.py`).
   Datos de partida en `docs/ESTADO.md` (posiciones de las cámaras en el marco del brazo, cámara de referencia).
   Absorbe el desfase de +18 mm del origen de la cinta.
4. Probar `mision` con el brazo real.
5. Si hace falta más precisión de cerca: agregar poses cercanas a la calibración (`capturar --continuar`,
   tablero apoyado) y ver si el limón con soporte se acerca a la dispersión del 01/10 (3,9 mm).
