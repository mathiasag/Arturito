#!/usr/bin/env bash
# Ejecuta un comando de flasheo/reset autorizado después de una confirmación explícita.
set -euo pipefail
if (($# == 0)); then
    echo 'Uso: confirmar_12v.sh comando [argumentos...]' >&2
    exit 2
fi
printf 'Confirmá físicamente que los motores están sin alimentación de 12 V. Escribí 12V APAGADOS: ' >&2
if ! IFS= read -r confirmacion || [[ "$confirmacion" != '12V APAGADOS' ]]; then
    echo 'Operación cancelada: falta confirmar los 12 V apagados.' >&2
    exit 1
fi
exec "$@"
