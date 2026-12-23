#!/usr/bin/env bash
# Prueba los firmwares afectados por cambios locales o por las rutas recibidas.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if (($#)); then
    archivos=("$@")
else
    mapfile -d '' -t archivos < <(git diff --name-only -z HEAD; git ls-files --others --exclude-standard -z)
fi
declare -A proyectos=()
for archivo in "${archivos[@]}"; do
    archivo="${archivo#"$ROOT/"}"
    archivo="${archivo#./}"
    case "$archivo" in
        */.pio/*) continue ;;
        recolector_de_frutas/firmware/lib/*)
            proyectos[recolector_de_frutas/firmware/base]=1
            proyectos[recolector_de_frutas/firmware/brazo]=1
            proyectos[pruebas-esp32/20-brazo-coordinado]=1 ;;
        recolector_de_frutas/firmware/base/*) proyectos[recolector_de_frutas/firmware/base]=1 ;;
        recolector_de_frutas/firmware/brazo/*) proyectos[recolector_de_frutas/firmware/brazo]=1 ;;
        pruebas-esp32/20-brazo-coordinado/*|pruebas-esp32/06-motor-36gp555/lib/*|pruebas-esp32/21-servo-mg996r-pinza/lib/*)
            proyectos[pruebas-esp32/20-brazo-coordinado]=1 ;;
    esac
done
if ((${#proyectos[@]} == 0)); then
    echo 'Sin cambios en los firmwares supervisados.'
    exit 0
fi
PIO="${PIO:-$HOME/.platformio/penv/bin/pio}"
if ! command -v "$PIO" >/dev/null 2>&1; then
    PIO=pio
fi
if ! command -v "$PIO" >/dev/null 2>&1; then
    echo 'PlatformIO no está instalado: pruebas de firmware pendientes.' >&2
    exit 2
fi
resultado=0
for proyecto in "${!proyectos[@]}"; do
    echo "Pruebas nativas de $proyecto"
    (cd "$proyecto" && "$PIO" test -e native) || resultado=2
done
exit "$resultado"
