# Arturito — proyecto integrado

Hablar en castellano. Los tres módulos conservan su historia, documentación y reglas de desarrollo. Antes de trabajar en un módulo, consultar su `AGENTS.md` y el estado vigente del proyecto principal (`recolector_de_frutas/docs/ESTADO.md`, `PENDIENTES.md`).

- La base vigente vive en `recolector_de_frutas/firmware/base`; el brazo físico en `pruebas-esp32/20-brazo-coordinado` (entorno `ros`).
- La misión física se coordina con `recolector_de_frutas/app/robot-bridge`; la visión estéreo vive en `vision_estereo`.
- Conservar los nombres de los módulos y las rutas relativas. Probar la integración desde la raíz con `make test`.
- Para simulación, mantener ROS aislado con `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`. Mantener las reglas de seguridad de alimentación y flasheo del robot real.
- Consultar los registros y calibraciones vigentes antes de modificar límites o geometría.
