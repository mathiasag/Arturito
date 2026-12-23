# Cómo trabajar en el repo (detalle)

Movido de `AGENTS.md` §4 el 22/10 (texto completo). Resumen en `AGENTS.md`; reglas de firmware en `firmware/AGENTS.md` y de entregas en `docs/TPF R1/AGENTS.md`.

- Empezar por `docs/INDICE.md`, `git log --oneline -5` y `git status`. **No leer PDF**: usar sus `.txt`/`.md`. Los `.ipynb` se pueden leer (11/10); preferir su `.md` si existe.
- Firmware: `~/.platformio/penv/bin/pio`; pines solo en `include/pins.h`; drivers por `symlink://../lib/X`; lógica
  sin Arduino con pruebas `pio test -e native`. Verificar `pio test` y `pio run` sin warnings antes de un commit.
  **Apagar los 12 V antes de flashear o resetear.** ROS 2: unidades SI y `frame_id` explícito; `colcon test`.
- **Entregas (`docs/TPF R*/`): el usuario las edita a mano en Drive/Colab** (el profesor sigue el panel de actividad).
  el agente edita el `.ipynb` y el `.md` locales y le pasa qué
  copiar. Imágenes por link `lh3.googleusercontent.com/d/<ID>=w2400`: al cambiar una, subir nueva versión en Drive (mismo
  ID) y cambiar el `=w` para saltear la caché. Diagramas: `.drawio` → PNG con Firefox headless + visor de diagrams.net
  (no hay draw.io instalado; el snap de Firefox no ve `/tmp`: usar `~/snap/firefox/common/render/`).
  **Formato desde la E7 de R1 (17/10):** el `.md` es la fuente; el cuaderno se arma desde él (una celda por cada
  `<!-- celda -->`). El que va a Colab es `Entrega7_.ipynb`, con links `lh3` (no incrustar imágenes en base64: la celda
  queda ilegible en Colab). Diagramas `.drawio` + PNG en `Diagramas/`, figuras en `Imagenes/FigN_*`; tablas y figuras
  grandes (diagramas con letra de 16-20 pt), párrafos cortos, sin emojis. Los IDs que pasa el usuario se verifican
  bajando cada `lh3` y comparando el tamaño con el archivo local. El conector de Drive no tiene permiso de escritura:
  el usuario sube todo a mano. **Si el usuario edita en Colab, manda su versión:** bajar el `.ipynb` de Drive y
  reconstruir el `.md` desde él antes de tocar nada.
- Manual (`docs/manual/`): conservar el LaTeX y regenerar `manual.pdf` cuando cambien sus capítulos. La versión compilada se comparte por Drive y está versionada desde diciembre.
- Commits en castellano en `main`; push a GitHub (`HecVelaz/recolector_de_frutas`, público) solo si el usuario lo pide.
- Herramientas opcionales: `graphify query` para analizar dependencias y conexiones entre componentes. Confirmar las aristas inferidas en el código. Actualizar el grafo con `--code-only` cuando cambie la arquitectura; los documentos se procesan solo si el usuario lo pide.
- Procedimientos comunes: `AGENTS.md` en el módulo y en la raíz integrada, `.agents/commands/verificar-robot.md` para revisión previa y `.agents/skills/pi-sync/SKILL.md` para sincronizar la Pi. Las reglas específicas viven en `.agents/rules/` y en los `AGENTS.md` de cada carpeta.
- Protección de firmware: confirmar físicamente los 12 V apagados con el usuario antes de un flasheo/reset. Usar `../scripts/confirmar_12v.sh` para ejecutar el comando autorizado. Al editar firmware, ejecutar `../scripts/test_firmware_changed.sh` o `make firmware-changed-test` desde la raíz para probar los componentes afectados.
- Roles: cualquier agente implementa o revisa según el encargo del usuario. Para revisión, usar solo lectura; para implementación, respetar las reglas de seguridad, pruebas y continuidad del proyecto.
- **Hardware: trabajar con lo que hay, no con lo ideal** (sin presupuesto ni tiempo para conseguir piezas). Antes de
  proponer un circuito, una lista de componentes o un cambio de hardware (sobre todo potencia: baterías, step-down,
  fusibles, protecciones, cableado, conectores; también sensores o placas): 1) revisar `docs/fotos/` y
  `docs/Componentes_inventario.md`; 2) **preguntar qué componentes hay ahora mismo** si no hay certeza, en vez de
  completar con el componente "ideal". Solo si es imposible con lo disponible: explicar por qué no alcanza y proponer
  la alternativa más simple y barata, sin listas largas de piezas nuevas.
