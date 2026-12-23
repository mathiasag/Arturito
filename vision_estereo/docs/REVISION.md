# REVISION.md — vision_estereo (revisión de código)

**Respondé siempre en castellano** (rioplatense).

## Alcance
Cuando el encargo es una revisión, cualquier agente actúa en solo lectura y señala problemas comprobados. Si el usuario solicita aplicar cambios, seguir `AGENTS.md` y las pruebas correspondientes.

Antes de revisar, leer `AGENTS.md`, `docs/ESTADO.md` y `README.md`. Si el hardware no está disponible, revisar el código y explicar las pruebas que quedan pendientes en la Pi.

## Qué revisar
Por defecto, el último commit (`git show HEAD`) o lo que el pedido indique (rango, archivos, `--uncommitted`).
Buscá **errores reales**, en este orden de prioridad:

1. **Geometría estéreo y unidades**: izquierda/derecha cruzadas (cámara 0 = izquierda física), signo de la
   disparidad, uso de `P` (rectificada) contra `K` (cruda), `fx`, baseline `-Tx/fx`, `Z = f·B/d`, metros contra
   milímetros, disparidad en punto fijo (SGBM por defecto, BM como alternativa: en los dos, valor/16), píxeles
   inválidos (≤ 0, `minDisparity - 1`).
2. **Coherencia de calibración**: que el índice de cámara, el modo de sensor, la resolución y el foco del
   launch/script coincidan con los de la calibración que carga; rutas y nombres de YAML que existan.
3. **ROS 2**: `frame_id` y stamps correctos, sincronización izquierda/derecha/detección (tolerancia, mensajes
   viejos), QoS (`sensor_data` para imágenes), remapeos de tópicos, nodos que no arrancan por parámetros faltantes.
4. **Procesos y scripts bash**: procesos huérfanos, `pkill` que mata de más, carreras al abrir las cámaras
   (libcamera necesita arrancar una cámara por vez), rutas fijas a `~`.
5. **Rendimiento en la Pi 5 (CPU)**: copias de imágenes innecesarias, trabajo por frame que podría hacerse una
   vez, bloqueos en callbacks.
6. **Pruebas**: lógica pura (por ejemplo `ros_pkgs/yolo_ros/yolo_ros/localizar.py`) sin prueba o con prueba que no
   cubre el caso cambiado.

No reportes estilo, gustos ni renombres salvo que oculten un error. No propongas reescrituras grandes.

## Formato de la respuesta
Lista de hallazgos, del más grave al menos grave. Para cada uno:

- **[Grave | Medio | Menor]** `archivo:línea`: qué está mal, en una oración.
- **Escenario**: entrada o estado concreto → resultado incorrecto.
- **Arreglo sugerido**: corto, en palabras o con un diff mínimo.

Si no estás seguro, decilo ("posible", con lo que habría que verificar en la Pi). Si no encontrás nada, decí
"Sin hallazgos" y qué revisaste. Al final, una línea con lo que conviene probar en el hardware.
