# Pendientes — vision_estereo

> Movido desde `AGENTS.md` el 2026-10-22. Ordenados por prioridad.

1. `guia_limon.py`: dibujar la mira en `/limon/guia` aunque todavía no haya `/limon/posicion`.
2. **Prueba de campo, segunda parte**: limones bajos (30-45 cm del suelo) con el soporte inclinado ~15° hacia abajo
   (a 0° y 40-55 cm solo ve limones de ≳ 40 cm; cámaras a ~58,5 cm del suelo); ver si el 30 % de imágenes sin
   posición molesta en el agarre; al aire libre ojo con las NoIR y con el viento (limón en movimiento falla).
   `guia_limon.py --campo`: bajar la tolerancia de ±10 cm o esperar confirmación, y elegir un limón (no el de
   mayor confianza) cuando hay varios.
3. Medir la TF cámara → brazo con el soporte en el robot, en pruebas-esp32 (`cinematica.py` / `punta.py`).
   Datos de partida en `docs/ESTADO.md` (posiciones de las cámaras en el marco del brazo, cámara de referencia).
   Absorbe el desfase de +18 mm del origen de la cinta (limón: +9 mm) y el sesgo de X.
   Si se inclina el soporte, la TF tiene que incluir el ángulo.
4. Probar `mision` con el brazo real.
5. Si hace falta más precisión de cerca: agregar poses cercanas a la calibración (`capturar --continuar`,
   tablero apoyado) y ver si el limón con soporte se acerca a la dispersión del 01/10 (3,9 mm).
