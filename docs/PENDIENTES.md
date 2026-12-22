# Próximos pasos

Solo lo vigente. Lo hecho va a `BITACORA.md`; el detalle y lo viejo, en `PENDIENTES_HISTORIAL.md` (buscar con `grep` el código entre
paréntesis, no leerlo entero). Fecha límite: **a confirmar**. Estado: `ESTADO.md`.

## 0. Primero: cerrar lo del 21/12
1. **Nodo de los EN de la tracción (GPIO 38):** dejarlo firme (soldado o en bornera, con el 10 k a GND) y sujeto; después,
   sacudir los cables sin tensión y repetir. Sin eso, no bajar el robot al piso.
2. **Tracción con la app**, ruedas en el aire: adelante, atrás y giros; que no salte `atasco`.
3. **Cable USB de la S3:** los cortes de enlace siguen (ver 2.1).
4. **Buzzer:** probar cada bumper y la seta (en el registro hay una sola emergencia) y ver por qué quedó sordo a las 22:18.
5. Republicar `pi5.html` y `todo.html` en sus links (buzzer en IO13).

## 1. Antes de volver a cosechar, en orden (0000u)
1. **Batería:** tester en el bus de 12 V y, a la vez, voltímetro de la caja y app → fijar `BATTERY_SCALE` (hoy 0,959; contra el
   voltímetro daría 0,989). Ver en uso que el puente descarte los saltos falsos.
2. **Cinta contra la visión:** cámara izquierda → cara del limón, grande y chico, a ~60, ~80 y ~100 cm (la visión dijo 81,4; se
   espera 79-81). Fijar `SIZE_THRESHOLD_MM` (72; quizás 68).
3. **Rehacer el ajuste fino** (`~/fotos_aruco/ajuste_app.py`) y revisar la zona segura; después, un Recolector con un solo limón.
4. Cuando haya tablero: `calibrar_estereo.py` y comparar con `calibracion_mastil_20261221`.

## 2. Estabilidad del robot (0000v, 0000w)
1. **Cortes de la S3 moviendo el brazo:** mover cada motor por separado mirando `destroy_session` en `~/logs/agente_base.log`;
   después ordenar cables (USB lejos de los motores y sujeto, ferrita si hay). Revisar la correa de J1.
2. Con un corte real: que el homing no se frene por `BATTERY_TOO_OLD` y que `vigilar_agentes.sh` relance un agente muerto.
3. Puente colgado en `publish` de `/brazo/comando`; visión caída sin aviso (el puente la cree prendida: relanzarla o avisar).
4. `vision.sh` / `parar_vision.sh`: `fastdds shm clean` y borrar los puertos vacíos de `/dev/shm` (preguntar antes de cambiarlos).
5. Que la Pi relance el agente si la base deja de publicar más de 2 s. HC-SR04 izquierdo: falló y volvió el 21/12, vigilar.
6. Lógica de los IBT-2 del brazo con buck propio (después de la demo; puede tener que ver con el 1).

## 3. Para la presentación
1. **Visión al sol** con las NoIR (2-3 limones a 60-100 cm, sol y sombra) y color de los limones de la demo (0000z.2).
2. **ArUco:** chequeo de la cámara con 3-4 poses fijas y grabar la referencia (0000w.1).
3. **Hilera de punta a punta:** banderín → 2-3 árboles → 3 limones por árbol; la FSM de `mision` no habla con el puente (0000x #7).
   Despejar hojas delante de cada limón. Medir las macetas 2 y 3 (MEDIR).
4. El día antes: ensayo general afuera, video de respaldo y **hoja de recuperación de cada pieza**; repasar `checklist_demo.html`.
5. Ver en pantalla la lista de limones con grande / chico (app → Visión).

## 4. Software, si sobra tiempo
- Agarre: ajuste fino según la distancia y reubicarse a 61 cm antes del 2.º intento (0000y, "después de la demo").
- Usar la corriente de la pinza para decidir "agarró" (> 2 A sí, < 1 A no); leer en el chip la variante del ACS712 (escala).
- `punta.py`: achicar `TIRON_J1`, exigir plegado medido antes del giro a la canasta (0000x #4) y revisar el camino igual que el
  firmware (0000y.6). Saltear planes a < 3-4° de un límite y reintentar una parada fallida: preguntar antes (0000y.7).
- `arrancar_pi.sh` puede dar bien con la WROOM muda o YOLO caído (0000x #9/#10). Vuelta al origen sin sensor atrás (#3).
- Seta: ver si al soltarla el brazo corrige solo al volver los 12 V (0000x #1).
- Prueba automática del "retrocedo 15 cm" de la Hilera (0000w.8). Buzzer: `mision` / `fin` desde el puente (0000z.1b).
- Pasar `20-brazo-coordinado` a `firmware/brazo` (000b) y el modelo medido de la punta a `brazo_ik` (8).
- Limón verde sin detectar; decidir si grande / chico llega a dos cajones.

## 5. Hardware y mediciones
- Portafusible y Deans → XT60 de la LiPo (1). Peso y autonomía reales (5). Prisionero de la rueda derecha y falso contacto del
  encoder izquierdo, sin confirmar (2). TFmini-S: tensión y `SENSOR_AHEAD_MM` (0000z.7).
- Valores `MEDIR` del código.

## 6. Entregas, documentos y repos
- Manual: regenerar `manual.pdf` y subirlo a Drive; pies de foto a confirmar (0000y.11).
- R1 Entrega 7: video y rodamientos (00). R2 Entrega 4 en Drive: PB2020MI y divisor (0). Tarea VA, si no se entregó (2b).
- `potencia.html` (luz piloto, 18/12): confirmar que se republicó. Commitear de la Pi `ajuste_app.py` y sus CSV (0000w.7).
- Push de los tres repos cuando el usuario lo pida (`/verificar-robot` antes). Avisar a Mathias de los cambios de la misión.
- Preguntas a la cátedra: eje lineal de 1,2 m, GDL en R2, cajones, si exigen 4 bumpers (6, 9).
