"""Pruebas de yolo_ros.localizar con disparidades sintéticas."""

import numpy as np
import pytest

from yolo_ros.localizar import posicion

F = 680.0  # px, parecido a la calibración real
T = 0.0993  # m
CX, CY = 320.0, 240.0


def escena(z_fondo=1.0):
    """Disparidad de una pared a z_fondo metros."""
    return np.full((480, 640), F * T / z_fondo, dtype=np.float32)


def poner_objeto(disp, u, v, lado, z):
    """Cuadrado de lado píxeles centrado en (u, v) a z metros."""
    disp[v - lado // 2:v + lado // 2, u - lado // 2:u + lado // 2] = F * T / z


def test_objeto_delante_del_fondo():
    disp = escena(1.0)
    poner_objeto(disp, 400, 200, 60, 0.5)
    x, y, z, n = posicion(disp, (400, 200, 60, 60), F, T, CX, CY)
    assert z == pytest.approx(0.5, abs=1e-6)
    assert x == pytest.approx((400 - CX) * 0.5 / F, abs=1e-6)
    assert y == pytest.approx((200 - CY) * 0.5 / F, abs=1e-6)
    assert n >= 15


def test_caja_mas_grande_que_el_objeto_toma_el_objeto():
    # La caja de YOLO suele incluir fondo en los bordes: la zona central y el corte por salto lo
    # separan
    disp = escena(1.0)
    poner_objeto(disp, 320, 240, 40, 0.45)
    _, _, z, _ = posicion(disp, (320, 240, 90, 90), F, T, CX, CY)
    assert z == pytest.approx(0.45, abs=1e-6)


def test_pocos_pixeles_sueltos_mas_cerca_se_ignoran():
    disp = escena(1.0)
    poner_objeto(disp, 320, 240, 60, 0.6)
    disp[240, 320:325] = F * T / 0.2  # ruido: 5 píxeles a 20 cm
    _, _, z, _ = posicion(disp, (320, 240, 60, 60), F, T, CX, CY)
    assert z == pytest.approx(0.6, abs=1e-6)


def test_sin_disparidad_valida():
    disp = np.full((480, 640), np.nan, dtype=np.float32)
    assert posicion(disp, (320, 240, 60, 60), F, T, CX, CY) is None


def test_fuera_de_rango():
    disp = escena(5.0)  # más lejos que z_max
    assert posicion(disp, (320, 240, 60, 60), F, T, CX, CY) is None


def test_caja_en_el_borde_de_la_imagen():
    disp = escena(0.8)
    x, _, z, _ = posicion(disp, (635, 5, 40, 40), F, T, CX, CY)
    assert z == pytest.approx(0.8, abs=1e-6)
    assert x > 0


def test_caja_fuera_de_la_imagen():
    assert posicion(escena(), (900, 900, 20, 20), F, T, CX, CY) is None
