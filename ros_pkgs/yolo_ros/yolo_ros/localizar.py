"""
Posición 3D de un objeto a partir de su caja y de la disparidad estéreo.

Sin ROS, para poder probarlo solo. Mismo criterio que herramientas/medir_objeto_cercano.py: se
ordenan las profundidades y se corta en el primer salto grande, que separa el objeto del fondo.
Acá se mira solo el centro de la caja de YOLO y se toma el primer grupo con suficientes puntos
(así se descartan unos pocos píxeles sueltos más cerca, que suelen ser ruido).
"""

import numpy as np

FRACCION_CENTRAL = 0.5  # lado de la zona central de la caja que se usa, relativo a la caja
SALTO_M = 0.05  # salto de profundidad que separa el limón del fondo (hojas, ramas)
MIN_PUNTOS = 15  # puntos mínimos para aceptar un grupo


def posicion(disp, caja, f, t, cx, cy, z_min=0.15, z_max=2.0):
    """
    Devuelve (x, y, z, puntos) en metros, en el marco óptico de la cámara, o None.

    disp: disparidad en píxeles (matriz alto x ancho), NaN o <= 0 donde no hay dato.
    caja: (u, v, ancho, alto) en píxeles, con (u, v) el centro, en la imagen rectificada.
    f, t: focal [px] y baseline [m] del par rectificado (los de stereo_msgs/DisparityImage).
    cx, cy: centro óptico [px] de la cámara izquierda rectificada (matriz P de camera_info).
    Marco óptico: x a la derecha, y hacia abajo, z hacia adelante.
    """
    u, v, ancho, alto = caja
    alto_img, ancho_img = disp.shape
    medio_u = max(1.0, ancho * FRACCION_CENTRAL / 2.0)
    medio_v = max(1.0, alto * FRACCION_CENTRAL / 2.0)
    u0, u1 = int(max(0, np.floor(u - medio_u))), int(min(ancho_img, np.ceil(u + medio_u)))
    v0, v1 = int(max(0, np.floor(v - medio_v))), int(min(alto_img, np.ceil(v + medio_v)))
    if u0 >= u1 or v0 >= v1:
        return None

    d = disp[v0:v1, u0:u1].astype(np.float64).ravel()
    d = d[np.isfinite(d) & (d > 0.0)]
    z = f * t / d
    z = np.sort(z[(z > z_min) & (z < z_max)])
    if z.size < MIN_PUNTOS:
        return None

    cortes = np.where(np.diff(z) > SALTO_M)[0] + 1
    for grupo in np.split(z, cortes):
        if grupo.size >= MIN_PUNTOS:
            zm = float(np.median(grupo))
            return ((u - cx) * zm / f, (v - cy) * zm / f, zm, int(grupo.size))
    return None
