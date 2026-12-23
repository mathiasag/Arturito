"""Pruebas de yolo_ros.localizar con disparidades sintéticas."""

import numpy as np
import pytest

from yolo_ros.localizar import posicion

# Calibración que usa el launch (config/calibracion/*_corregida.yaml, 640x480): f*t = -P_der[3]
F = 1076.537901  # px
T = 106.854141 / F  # m (99,3 mm)
CX, CY = 413.072323, 231.098270
MIN_D = 112.0  # ventana de disparidad para 0,40-0,95 m con esta calibración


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
    assert x == pytest.approx((400 - CX) * 0.5 / F, abs=1e-3)
    assert y == pytest.approx((200 - CY) * 0.5 / F, abs=1e-3)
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


def test_marca_sin_dato_de_stereo_image_proc_no_es_una_distancia():
    # stereo_image_proc marca "sin dato" con min_disparity - 1: con 111 px daría z = 0,96 m,
    # dentro de z_max. Toda disparidad menor que min_disparity es inválida (revisión técnica)
    disp = np.full((480, 640), MIN_D - 1, dtype=np.float32)
    assert posicion(disp, (320, 240, 60, 60), F, T, CX, CY, min_disparidad=MIN_D) is None


def test_limon_rodeado_de_sin_dato():
    disp = np.full((480, 640), MIN_D - 1, dtype=np.float32)
    poner_objeto(disp, 320, 240, 20, 0.5)  # 400 píxeles válidos entre píxeles sin dato
    _, _, z, _ = posicion(disp, (320, 240, 60, 60), F, T, CX, CY, min_disparidad=MIN_D)
    assert z == pytest.approx(0.5, abs=1e-6)


def test_disparidad_igual_al_minimo_es_valida():
    disp = np.full((480, 640), MIN_D, dtype=np.float32)
    _, _, z, _ = posicion(disp, (320, 240, 60, 60), F, T, CX, CY, min_disparidad=MIN_D)
    assert z == pytest.approx(F * T / MIN_D, abs=1e-6)


def test_cadena_de_saltos_chicos_no_une_limon_y_fondo():
    # Profundidad que crece de a poco (sin saltos de 5 cm) de 0,50 a 0,90 m: sin límite de
    # extensión, la mediana caería en ~0,70 m. Se toma solo el frente (8 cm)
    disp = escena(1.0)
    zs = np.linspace(0.50, 0.90, 30)  # filas 225-254: la zona central de la caja
    for k, zk in enumerate(zs):
        disp[225 + k, 290:350] = F * T / zk
    _, _, z, _ = posicion(disp, (320, 240, 60, 60), F, T, CX, CY)
    assert 0.50 <= z <= 0.58


def test_punto_sale_de_los_pixeles_del_grupo_no_del_centro_de_la_caja():
    # El centro de la caja no tiene dato; el limón está a un costado de la zona central
    disp = np.full((480, 640), np.nan, dtype=np.float32)
    disp[225:255, 305:315] = F * T / 0.8
    x, _, z, _ = posicion(disp, (320, 240, 60, 60), F, T, CX, CY)
    assert z == pytest.approx(0.8, abs=1e-6)
    assert x == pytest.approx((309.5 - CX) * 0.8 / F, abs=1e-3)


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


def test_con_el_diametro_descarta_lo_cercano_que_no_coincide_con_el_tamano():
    # 26/11, en el robot: un limón a ~95 cm salía a 42 cm (algo más cerca dentro de su caja)
    d = 0.0526
    lado = int(round(F * d / (0.95 + d / 2)))   # caja de un limón a 95 cm
    disp = escena(1.5)
    poner_objeto(disp, 320, 240, lado, 0.95)
    poner_objeto(disp, 320, 240, lado // 3, 0.42)   # lo que tapa el centro
    # sin el diámetro gana lo que tapa (el más cercano)
    assert posicion(disp, (320, 240, lado, lado), F, T, CX, CY, z_max=1.15)[2] == pytest.approx(0.42, abs=1e-3)
    _, _, z, _ = posicion(disp, (320, 240, lado, lado), F, T, CX, CY, z_max=1.15, diametro=d)
    assert z == pytest.approx(0.95, abs=1e-3)


def test_con_el_diametro_sin_grupo_coherente_no_hay_posicion():
    disp = escena(1.5)
    poner_objeto(disp, 320, 240, 60, 0.42)   # caja de 60 px: un limón de 5,26 cm estaría a ~0,94 m
    assert posicion(disp, (320, 240, 60, 60), F, T, CX, CY, z_max=1.15, diametro=0.0526) is None


def test_grupo_chico_mas_cerca_no_le_gana_al_limon():
    # 23/12, en el robot: 15-62 puntos falsos a 47 cm contra ~1700 del limón a 61
    disp = escena(0.61)
    disp[235:240, 315:323] = F * T / 0.466  # 40 puntos
    _, _, z, _ = posicion(disp, (320, 240, 90, 90), F, T, CX, CY)
    assert z == pytest.approx(0.61, abs=1e-3)


def test_hojas_detras_con_tantos_puntos_como_el_limon():
    # 26/11: limón a 76 cm y hojas a 88, ~120 puntos cada uno: sigue ganando el limón
    disp = np.full((480, 640), np.nan, dtype=np.float32)
    disp[230:240, 315:327] = F * T / 0.76
    disp[241:251, 315:327] = F * T / 0.88
    _, _, z, _ = posicion(disp, (320, 240, 60, 60), F, T, CX, CY)
    assert z == pytest.approx(0.76, abs=1e-3)
