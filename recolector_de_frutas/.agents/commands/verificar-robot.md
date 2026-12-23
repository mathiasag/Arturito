---
description: Verificar el repo sin cambiar nada - git, docs, firmware, ROS 2 y qué copiaría /pi-sync
---

Desde la raíz integrada, revisá el proyecto, en castellano, **sin modificar, commitear ni sincronizar nada** (las salidas de compilación en
`.pio/`, `build/`, `install/` y `log/` están ignoradas por git y no cuentan). Seguí aunque falle un punto.

1. **Git**
   - `git status --short` vacío.
   - Los `AGENTS.md` de la raíz y los tres módulos son archivos de texto reales (modo `100644`). Revisar las reglas de carpeta pertinentes.
   - Nada indebido versionado: `git ls-files | grep -E 'settings\.local\.json|^graphify-out/|\.(mp4|mov|avi|mkv)$'`
     vacío. Revisar los tamaños de los PDF (`git ls-files -z '*.pdf' | xargs -0 -r du -k`), respetando los manuales y entregas ya autorizados.
2. **Docs**
   - Toda ruta citada entre backticks en los `AGENTS.md` de cada módulo y el de `recolector_de_frutas/firmware` existe (las de `{a,b}` expandirlas; las
     relativas de `firmware/AGENTS.md`, probarlas desde `firmware/` y desde la raíz; ignorar comandos, URLs y rutas
     de la Pi o de otro repo como `HecVelaz/vision_estereo`).
   - `AGENTS.md` < 8 KB (`wc -c`); `docs/ESTADO.md` < 80 líneas (`wc -l`).
   - Sin estado con fechas en `AGENTS.md`: `grep -nE '[0-9]{1,2}/[0-9]{1,2}'` y juzgar cada línea; una fecha dentro
     de una regla (fecha límite, "se revirtieron el 16/10") es aceptable, un "hoy/quedó/falta" con fecha no.
3. **Código** (`~/.platformio/penv/bin/pio`), en `recolector_de_frutas/firmware/base` y en `pruebas-esp32/20-brazo-coordinado` (firmware vigente; probar también el histórico si se modifica):
   - `pio test -e native` pasa.
   - `pio run` (env por defecto) y `pio run -e ros` sin errores **ni warnings** (`grep -i warning` en la salida).
   - Desde la raíz: `make ros-test` y `make test` (con Jazzy sourceado y
     `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`). Si no está compilado, `colcon build` antes y decirlo.
4. **Pi**: conexión y rsync del paso 0 y 2 de `recolector_de_frutas/.agents/skills/pi-sync/SKILL.md`, **solo con `-n`** (dry-run).
   Mostrar la lista de lo que copiaría, agrupada por carpeta. Si la Pi no responde, FALLA "Pi no accesible".
   - Commit de la Pi: `ssh $PI 'cat ~/recolector_de_frutas/.commit'` igual a `git rev-parse HEAD`. Si difiere, tiene
     `-dirty` o no existe, FALLA "Pi en <hash corto> (o sin .commit), notebook en <hash corto>".

Al final, una tabla `| Punto | Resultado | Detalle |` con una fila por chequeo (1a, 1b, …) y `OK` / `FALLA`; en
Detalle, el motivo corto de cada falla.
