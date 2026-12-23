"""Rutas de Arturito: árbol integrado o instalación histórica de la Pi."""
import os
from pathlib import Path

PROJECT_ROOT = next((parent for parent in Path(__file__).resolve().parents
                     if (parent / 'recolector_de_frutas').is_dir() and
                     (parent / 'pruebas-esp32').is_dir()), Path(__file__).resolve().parent)


def marker_tools():
    explicit = os.environ.get('ARTURITO_MARKER_TOOLS')
    if explicit:
        return Path(explicit).expanduser()
    bundled = PROJECT_ROOT / 'pruebas-esp32/27-aruco-arbol/tools'
    return bundled if bundled.is_dir() else Path.home() / 'scripts/27-aruco-arbol/tools'


def vision_root():
    explicit = os.environ.get('ARTURITO_VISION_ROOT')
    if explicit:
        return Path(explicit).expanduser()
    bundled = PROJECT_ROOT / 'vision_estereo'
    return bundled if bundled.is_dir() else Path.home() / 'vision_estereo'


def vision_launcher():
    bundled = PROJECT_ROOT / 'pruebas-esp32/25-teleop-pi/tools/vision.sh'
    return bundled if bundled.is_file() else Path.home() / 'scripts/vision.sh'
