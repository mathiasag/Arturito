#!/bin/bash
# Se mantiene por compatibilidad: desde el 01/10 start_cameras.sh ya arranca las cámaras con el
# sensor completo y foco fijo (config/camaras.yaml). Acepta las mismas variables (FOCO_LEFT, ...).
exec "$(dirname "$(readlink -f "$0")")/start_cameras.sh" "$@"
