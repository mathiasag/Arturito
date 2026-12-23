# Arturito — proyecto integrado

Hablar en castellano. Los tres módulos conservan su historia, documentación y reglas de desarrollo. Antes de trabajar en un módulo, consultar su `AGENTS.md` y el estado vigente del proyecto principal (`recolector_de_frutas/docs/ESTADO.md`, `PENDIENTES.md`).

- La base vigente vive en `recolector_de_frutas/firmware/base`; el brazo físico en `pruebas-esp32/20-brazo-coordinado` (entorno `ros`).
- La misión física se coordina con `recolector_de_frutas/app/robot-bridge`; la visión estéreo vive en `vision_estereo`.
- Conservar los nombres de los módulos y las rutas relativas. Probar la integración desde la raíz con `make test`.
- Para simulación, mantener ROS aislado con `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`. Mantener las reglas de seguridad de alimentación y flasheo del robot real.
- Consultar los registros y calibraciones vigentes antes de modificar límites o geometría.

## Trabajo con cualquier agente

- El encargo del usuario determina si se implementa o se revisa. Cualquier agente puede editar, compilar y probar cuando corresponda. Ante una revisión solicitada, trabajar en solo lectura y entregar hallazgos reproducibles.
- Al retomar: revisar `git status`, `git log --oneline -5`, el estado y los pendientes del módulo. Al cerrar: dejar anotados los cambios, pruebas y pendientes; registrar cambios terminados según el encargo. Mantener commits en castellano y publicar solo cuando el usuario lo pida.
- Las reglas específicas están en los archivos `AGENTS.md` de los módulos y subcarpetas. Consultar además los procedimientos en `recolector_de_frutas/.agents/`.
- Antes de flashear o resetear cualquier ESP32, pedir confirmación física de que los 12 V están apagados y usar `scripts/confirmar_12v.sh` con el comando autorizado. Nunca flashear el firmware histórico del brazo del módulo principal como si fuera el vigente.
- Después de editar firmware ejecutar `bash scripts/test_firmware_changed.sh` (o `make firmware-changed-test`). Antes de un commit de firmware, compilar los componentes afectados sin warnings. Para verificar el robot antes de sincronizar o publicar, seguir `recolector_de_frutas/.agents/commands/verificar-robot.md`.
- Mantener la documentación local y sus recursos editables. Para las páginas publicadas, conservar el identificador histórico y usar el enlace de publicación que confirme el usuario.
