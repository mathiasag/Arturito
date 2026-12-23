"""
Posición 3D de un objeto a partir de su caja y de la disparidad estéreo.

Sin ROS, para poder probarlo solo. Mismo criterio que herramientas/medir_objeto_cercano.py: se
ordenan las profundidades y se corta en el primer salto grande, que separa el objeto del fondo.
Acá se mira solo el centro de la caja de YOLO y se toma el primer grupo con suficientes puntos
(así se descartan unos pocos píxeles sueltos más cerca, que suelen ser ruido). Del grupo se usa
solo el frente (EXTENSION_M): una cadena de saltos chicos no lo une con el fondo. El punto sale
de los píxeles del grupo, no del centro de la caja (revisión técnica del 28/09).
"""

import numpy as np

FRACCION_CENTRAL = 0.5  # lado de la zona central de la caja que se usa, relativo a la caja
SALTO_M = 0.05  # salto de profundidad que separa el limón del fondo (hojas, ramas)
EXTENSION_M = 0.08  # profundidad máxima del grupo: un limón mide ~6 cm
FRACCION_MAYOR = 1 / 3  # un grupo vale si tiene al menos esto de los puntos del más grande
MIN_PUNTOS = 15  # puntos mínimos para aceptar un grupo
# 26/11 (herramientas/comparar_profundidad.py, etapa 2): con el diámetro del limón, solo valen los grupos cuya
# profundidad coincide con su tamaño aparente. En el robot un limón a ~95 cm salía a 42 cm (el grupo más cercano de la
# caja era otra cosa o un error del SGBM: (Z + R) / Z_tamaño ~0,45). Banda: arriba 1,30 como en la comparación; abajo
# 0,70 (allá 0,85) porque un limón tapado en parte tiene la caja más chica y parece más cerca
BANDA_TAMANO = (0.70, 1.30)


def posicion(disp, caja, f, t, cx, cy, z_min=0.15, z_max=2.0, min_disparidad=0.0, diametro=None):
    """
    Devuelve (x, y, z, puntos) en metros, en el marco óptico rectificado de la cámara, o None.

    disp: disparidad en píxeles (matriz alto x ancho).
    caja: (u, v, ancho, alto) en píxeles, con (u, v) el centro, en la imagen rectificada.
    f, t: focal [px] y baseline [m] del par rectificado (los de stereo_msgs/DisparityImage).
    cx, cy: centro óptico [px] de la cámara izquierda rectificada (matriz P de camera_info).
    min_disparidad: la del mensaje. stereo_image_proc marca "sin dato" con min_disparity - 1:
    toda disparidad menor que esta es inválida (stereo_msgs/DisparityImage).
    Marco óptico: x a la derecha, y hacia abajo, z hacia adelante.
    diametro: del objeto [m] (lado menor de la caja). Si se da, se usa el grupo con más puntos de los que
    coinciden con el tamaño aparente (BANDA_TAMANO) en vez del primero; si ninguno coincide, None.
    """
    u, v, ancho, alto = caja
    alto_img, ancho_img = disp.shape
    medio_u = max(1.0, ancho * FRACCION_CENTRAL / 2.0)
    medio_v = max(1.0, alto * FRACCION_CENTRAL / 2.0)
    u0, u1 = int(max(0, np.floor(u - medio_u))), int(min(ancho_img, np.ceil(u + medio_u)))
    v0, v1 = int(max(0, np.floor(v - medio_v))), int(min(alto_img, np.ceil(v + medio_v)))
    if u0 >= u1 or v0 >= v1:
        return None

    vv, uu = np.mgrid[v0:v1, u0:u1]
    d = disp[v0:v1, u0:u1].astype(np.float64)
    validos = np.isfinite(d) & (d > 0.0) & (d >= min_disparidad)
    d, uu, vv = d[validos], uu[validos], vv[validos]
    z = f * t / d
    en_rango = (z > z_min) & (z < z_max)
    z, uu, vv = z[en_rango], uu[en_rango], vv[en_rango]
    if z.size < MIN_PUNTOS:
        return None

    orden = np.argsort(z, kind='stable')
    z, uu, vv = z[orden], uu[orden], vv[orden]
    cortes = np.where(np.diff(z) > SALTO_M)[0] + 1
    z_tamano = f * diametro / min(ancho, alto) if diametro else None
    elegido = None
    grupos = list(zip(np.r_[0, cortes], np.r_[cortes, z.size]))
    minimo = max(MIN_PUNTOS, FRACCION_MAYOR * max(fin - ini for ini, fin in grupos))
    for ini, fin in grupos:
        if fin - ini < minimo:
            continue
        n_frente = int(np.searchsorted(z[ini:fin], z[ini] + EXTENSION_M, 'right'))
        zg, ug, vg = z[ini:ini + n_frente], uu[ini:ini + n_frente], vv[ini:ini + n_frente]
        if zg.size < MIN_PUNTOS:
            continue
        # 26/11, en el robot: el más cercano, no el de más puntos. Con más puntos, una hoja a 61 cm delante de un limón
        # a 95 dejaba de ganar, pero con hojas detrás (76 cm el limón, 88 lo de atrás, ~120 px cada uno: el limón liso
        # solo tiene disparidad en el borde) elegía el fondo la mitad de las veces. El más centrado también elegía el
        # fondo. Limitación conocida: algo delante del limón, dentro de la caja, gana
        if z_tamano is not None:
            razon = (float(np.median(zg)) + diametro / 2.0) / z_tamano
            if not BANDA_TAMANO[0] <= razon <= BANDA_TAMANO[1]:
                continue
        elegido = (zg, ug, vg)
        break
    if elegido is None:
        return None
    zg, ug, vg = elegido
    x = float(np.median((ug - cx) * zg / f))
    y = float(np.median((vg - cy) * zg / f))
    return (x, y, float(np.median(zg)), int(zg.size))
