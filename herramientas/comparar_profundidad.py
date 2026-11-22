#!/usr/bin/env python3
"""
Compara fuera de línea el localizador actual con el de tamaño conocido + confiabilidad (etapa 2, 22/11).

Lee las grabaciones de datos/validacion_profundidad_20261122 (rosbag MCAP con /yolo/detecciones, /disparity,
/left/image_rect y /left/camera_info) y corre los DOS métodos sobre exactamente los mismos pares detección +
disparidad (mismo stamp):
- actual: yolo_ros.localizar.posicion, importada sin cambios (la de producción);
- nuevo:  posicion_tamano (solo acá): mismos grupos de profundidad que el actual, pero elige el grupo consistente
  con el tamaño del limón (lado menor de la caja = eje menor de la silueta = 5,26 cm) y con más píxeles, y
  rechaza si ninguno es confiable (banda, MAD de disparidad, % de válidos).
El objetivo de cada imagen es la caja más cercana al centro óptico (cx, cy de la P izquierda).

Parámetros del método nuevo fijados A PRIORI (geometría, antes de ver resultados): BANDA, MAD_MAX_PX,
VALIDOS_MIN. No se ajustaron con estas grabaciones; cualquier ajuste posterior necesita datos independientes.

Uso (desde la raíz del repo, con ROS 2 Jazzy):
    source /opt/ros/jazzy/setup.bash
    python3 herramientas/comparar_profundidad.py datos/validacion_profundidad_20261122
Escribe resultados/ (CSV por imagen, resumen.txt y gráficos PNG) dentro de la carpeta de datos.
"""

import csv
import statistics as st
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'ros_pkgs/yolo_ros'))
from yolo_ros import localizar  # noqa: E402  la de producción, sin cambios
from yolo_ros.localizar import posicion  # noqa: E402

Z_MIN, Z_MAX = 0.40, 0.95          # los de start_limon.sh (producción)
DIAMETRO_M = 0.0526                # eje menor del limón de utilería (largo 6,67 cm)
RADIO_M = DIAMETRO_M / 2           # superficie visible -> centro
BANDA = (0.85, 1.30)               # (Z_grupo + R) / Z_tamaño aceptado (a priori, ver docstring)
MAD_MAX_PX = 3.0                   # dispersión máxima de la disparidad del grupo (~2,5 cm a 0,75 m)
VALIDOS_MIN = 0.15                 # fracción mínima de la región con disparidad válida
ERROR_GRAVE_M = 0.03               # error que puede hacer fallar el agarre


def grupos(disp, caja, f, t, z_min, z_max, min_disparidad):
    """Todos los grupos de profundidad de la región central, con las MISMAS reglas que localizar.posicion
    (FRACCION_CENTRAL, SALTO_M, EXTENSION_M, MIN_PUNTOS). Devuelve (grupos, píxeles de la región, válidos)."""
    u, v, ancho, alto = caja
    alto_img, ancho_img = disp.shape
    medio_u = max(1.0, ancho * localizar.FRACCION_CENTRAL / 2.0)
    medio_v = max(1.0, alto * localizar.FRACCION_CENTRAL / 2.0)
    u0, u1 = int(max(0, np.floor(u - medio_u))), int(min(ancho_img, np.ceil(u + medio_u)))
    v0, v1 = int(max(0, np.floor(v - medio_v))), int(min(alto_img, np.ceil(v + medio_v)))
    if u0 >= u1 or v0 >= v1:
        return [], 0, 0
    vv, uu = np.mgrid[v0:v1, u0:u1]
    d = disp[v0:v1, u0:u1].astype(np.float64)
    total = d.size
    ok = np.isfinite(d) & (d > 0.0) & (d >= min_disparidad)
    d, uu, vv = d[ok], uu[ok], vv[ok]
    z = f * t / d
    rango = (z > z_min) & (z < z_max)
    z, uu, vv, d = z[rango], uu[rango], vv[rango], d[rango]
    validos = int(z.size)
    if validos < localizar.MIN_PUNTOS:
        return [], total, validos
    orden = np.argsort(z, kind='stable')
    z, uu, vv, d = z[orden], uu[orden], vv[orden], d[orden]
    cortes = np.where(np.diff(z) > localizar.SALTO_M)[0] + 1
    salida = []
    for ini, fin in zip(np.r_[0, cortes], np.r_[cortes, z.size]):
        if fin - ini < localizar.MIN_PUNTOS:
            continue
        n = int(np.searchsorted(z[ini:fin], z[ini] + localizar.EXTENSION_M, 'right'))
        if n < localizar.MIN_PUNTOS:
            continue
        sl = slice(ini, ini + n)
        salida.append({'z': z[sl], 'u': uu[sl], 'v': vv[sl], 'd': d[sl]})
    return salida, total, validos


def posicion_tamano(disp, caja, f, t, cx, cy, z_min, z_max, min_disparidad):
    """Método nuevo. Devuelve dict con x, y, z (superficie visible, como posicion) o motivo de rechazo."""
    gs, total, validos = grupos(disp, caja, f, t, z_min, z_max, min_disparidad)
    lado = min(caja[2], caja[3])
    z_tam = f * DIAMETRO_M / lado            # distancia al centro del limón por su tamaño aparente
    info = {'z_tamano': z_tam - RADIO_M, 'validos_pct': 100.0 * validos / total if total else 0.0,
            'n_grupos': len(gs), 'grupos_z': [float(np.median(g['z'])) for g in gs],
            'grupos_n': [int(g['z'].size) for g in gs]}
    if not gs:
        return dict(info, rechazo='sin grupo válido')
    if total and validos / total < VALIDOS_MIN:
        return dict(info, rechazo='pocos píxeles válidos')
    en_banda = [g for g in gs if BANDA[0] <= (float(np.median(g['z'])) + RADIO_M) / z_tam <= BANDA[1]]
    if not en_banda:
        return dict(info, rechazo='ningún grupo consistente con el tamaño')
    g = max(en_banda, key=lambda g: g['z'].size)
    mad = float(np.median(np.abs(g['d'] - np.median(g['d']))))
    # consistencia espacial: dispersión de los píxeles del grupo relativa al lado de la caja (solo se informa)
    dispersion = float(np.hypot(np.std(g['u']), np.std(g['v'])) / lado)
    info.update(mad_px=mad, dispersion=dispersion, n=int(g['z'].size))
    if mad > MAD_MAX_PX:
        return dict(info, rechazo='MAD alta')
    zg = g['z']
    return dict(info, x=float(np.median((g['u'] - cx) * zg / f)), y=float(np.median((g['v'] - cy) * zg / f)),
                z=float(np.median(zg)))


def leer(uri):
    """Pares (stamp, detecciones, disparidad) del mismo stamp, la P izquierda y las imágenes por stamp."""
    import rosbag2_py
    from rclpy.serialization import deserialize_message
    from rosidl_runtime_py.utilities import get_message
    r = rosbag2_py.SequentialReader()
    r.open(rosbag2_py.StorageOptions(uri=str(uri), storage_id='mcap'), rosbag2_py.ConverterOptions('', ''))
    tipos = {t.name: get_message(t.type) for t in r.get_all_topics_and_types()}
    dets, disps, imgs, P = {}, {}, {}, None
    while r.has_next():
        topico, data, _ = r.read_next()
        if topico not in ('/yolo/detecciones', '/disparity', '/left/image_rect', '/left/camera_info'):
            continue
        m = deserialize_message(data, tipos[topico])
        if topico == '/left/camera_info':
            P = P or list(m.p)
            continue
        s = (m.header.stamp.sec, m.header.stamp.nanosec)
        if topico == '/yolo/detecciones':
            dets[s] = [(d.bbox.center.position.x, d.bbox.center.position.y, d.bbox.size_x, d.bbox.size_y)
                       for d in m.detections]
        elif topico == '/disparity':
            im = m.image
            disps[s] = (np.frombuffer(im.data, dtype=np.float32).reshape(im.height, im.width).copy(),
                        m.f, m.t, m.min_disparity)
        else:
            canales = {'mono8': 1, 'rgb8': 3, 'bgr8': 3, 'bgra8': 4, 'rgba8': 4}.get(m.encoding)
            if canales:
                a = np.frombuffer(m.data, dtype=np.uint8).reshape(m.height, m.step // canales, canales)[:, :m.width]
                imgs[s] = a[..., :3][..., ::-1] if m.encoding.startswith('bgr') else a[..., :3]
    pares = [(s, dets[s], disps[s]) for s in sorted(dets) if s in disps and dets[s]]
    return pares, P, imgs


def resumen_metodo(filas, clave, real_m):
    acept = [f for f in filas if f[clave + '_z'] is not None]
    out = {'n': len(filas), 'aceptadas': len(acept), 'rechazadas_pct': 100.0 * (len(filas) - len(acept)) / len(filas)
           if filas else 0.0}
    if acept:
        z = [f[clave + '_z'] for f in acept]
        e = [zz - real_m for zz in z]
        ae = [abs(x) for x in e]
        out.update(z_med=st.median(z), err_med=st.median(e), err_abs_med=st.median(ae), err_abs_max=max(ae),
                   z_std=st.pstdev(z), z_rango=max(z) - min(z),
                   x_std=st.pstdev(f[clave + '_x'] for f in acept), y_std=st.pstdev(f[clave + '_y'] for f in acept),
                   graves=sum(1 for x in ae if x > ERROR_GRAVE_M),
                   menores_1cm=sum(1 for x in ae if x <= 0.01), de_1_a_3cm=sum(1 for x in ae if 0.01 < x <= 0.03),
                   t_med_ms=st.median(f[clave + '_ms'] for f in filas))
    return out


def main(carpeta):
    carpeta = Path(carpeta)
    salida = carpeta / 'resultados'
    salida.mkdir(exist_ok=True)
    casos = [r for r in csv.DictReader(open(carpeta / 'casos.csv')) if r['distancia_cm']]
    todos, lineas, recortes = {}, [], {}
    for caso in casos:
        nombre, real = caso['caso'], float(caso['distancia_cm']) / 100
        pares, P, imgs = leer(carpeta / nombre)
        fx, cx, cy = P[0], P[2], P[6]
        filas = []
        for s, cajas, (disp, f, t, mind) in pares:
            caja = min(cajas, key=lambda b: (b[0] - cx) ** 2 + (b[1] - cy) ** 2)
            t0 = time.perf_counter()
            viejo = posicion(disp, caja, f, t, cx, cy, Z_MIN, Z_MAX, mind)
            t1 = time.perf_counter()
            nuevo = posicion_tamano(disp, caja, f, t, cx, cy, Z_MIN, Z_MAX, mind)
            t2 = time.perf_counter()
            filas.append({'stamp': f'{s[0]}.{s[1]:09d}', 'caja_u': caja[0], 'caja_v': caja[1], 'caja_w': caja[2],
                          'caja_h': caja[3], 'actual_x': viejo and viejo[0], 'actual_y': viejo and viejo[1],
                          'actual_z': viejo and viejo[2], 'actual_n': viejo and viejo[3], 'actual_ms': (t1 - t0) * 1e3,
                          'nuevo_x': nuevo.get('x'), 'nuevo_y': nuevo.get('y'), 'nuevo_z': nuevo.get('z'),
                          'nuevo_n': nuevo.get('n'), 'nuevo_ms': (t2 - t1) * 1e3, 'nuevo_rechazo': nuevo.get('rechazo', ''),
                          'z_tamano': nuevo['z_tamano'], 'validos_pct': nuevo['validos_pct'],
                          'mad_px': nuevo.get('mad_px'), 'dispersion': nuevo.get('dispersion'),
                          'grupos_z': ' '.join(f'{z:.3f}' for z in nuevo['grupos_z']),
                          'grupos_n': ' '.join(str(n) for n in nuevo['grupos_n'])})
            if s in imgs and nombre not in recortes:
                recortes[nombre] = []
            if s in imgs and len(recortes.get(nombre, [])) < 4:
                u, v, w, h = caja
                a = imgs[s]
                recortes[nombre].append(a[max(0, int(v - h)):int(v + h), max(0, int(u - w)):int(u + w)])
        todos[nombre] = (real, filas)
        with open(salida / f'{nombre}.csv', 'w', newline='') as fh:
            wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
            wr.writeheader()
            wr.writerows(filas)
        a, n = resumen_metodo(filas, 'actual', real), resumen_metodo(filas, 'nuevo', real)
        motivos = {}
        for fl in filas:
            if fl['nuevo_rechazo']:
                motivos[fl['nuevo_rechazo']] = motivos.get(fl['nuevo_rechazo'], 0) + 1
        lineas.append(f'== {nombre}: distancia medida {real * 100:.0f} cm (superficie visible), {len(filas)} pares; '
                      f'tamaño -> superficie mediana {st.median(fl["z_tamano"] for fl in filas) * 100:.1f} cm; '
                      f'% válidos mediana {st.median(fl["validos_pct"] for fl in filas):.0f} %; '
                      f'grupos por imagen {st.median(len(fl["grupos_n"].split()) for fl in filas):.0f}')
        for etiqueta, r in (('actual', a), ('nuevo ', n)):
            if 'z_med' in r:
                lineas.append(
                    f'  {etiqueta}: aceptadas {r["aceptadas"]}/{r["n"]} (rechazo {r["rechazadas_pct"]:.0f} %), '
                    f'Z mediana {r["z_med"] * 100:.1f} cm, error mediano {r["err_med"] * 100:+.1f} cm, '
                    f'|error| mediano {r["err_abs_med"] * 100:.1f} / máx {r["err_abs_max"] * 100:.1f} cm, '
                    f'desvío Z {r["z_std"] * 1000:.1f} mm, rango Z {r["z_rango"] * 1000:.0f} mm, '
                    f'desvío X/Y {r["x_std"] * 1000:.1f}/{r["y_std"] * 1000:.1f} mm, '
                    f'|e|<=1 cm {r["menores_1cm"]}, 1-3 cm {r["de_1_a_3cm"]}, >3 cm {r["graves"]}, '
                    f'{r["t_med_ms"]:.2f} ms/detección')
            else:
                lineas.append(f'  {etiqueta}: ninguna aceptada de {r["n"]}')
        if motivos:
            lineas.append(f'  rechazos del nuevo: {motivos}')
    (salida / 'resumen.txt').write_text('\n'.join(lineas) + '\n')
    print('\n'.join(lineas))
    graficos(todos, salida)
    if recortes:
        recortes_png(recortes, salida)


def graficos(todos, salida):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    n = len(todos)
    fig, ejes = plt.subplots(n, 1, figsize=(10, 2.6 * n), sharex=False)
    for ax, (nombre, (real, filas)) in zip(np.atleast_1d(ejes), todos.items()):
        i = range(len(filas))
        ax.axhline(real * 100, color='k', lw=1, label='cinta (superficie)')
        ax.plot(i, [fl['z_tamano'] * 100 for fl in filas], ':', color='gray', label='tamaño de la caja')
        ax.plot(i, [fl['actual_z'] * 100 if fl['actual_z'] else np.nan for fl in filas], 'o-', ms=3, label='actual')
        ax.plot(i, [fl['nuevo_z'] * 100 if fl['nuevo_z'] else np.nan for fl in filas], 's-', ms=3, label='nuevo')
        rech = [k for k, fl in enumerate(filas) if fl['nuevo_rechazo']]
        ax.plot(rech, [real * 100] * len(rech), 'rx', label='nuevo rechaza')
        ax.set_title(nombre)
        ax.set_ylabel('Z [cm]')
    np.atleast_1d(ejes)[0].legend(fontsize=7, ncol=5)
    np.atleast_1d(ejes)[-1].set_xlabel('par detección + disparidad (orden temporal)')
    fig.tight_layout()
    fig.savefig(salida / 'z_por_imagen.png', dpi=110)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4))
    datos, etiquetas = [], []
    for nombre, (real, filas) in todos.items():
        for clave in ('actual', 'nuevo'):
            datos.append([(fl[clave + '_z'] - real) * 100 for fl in filas if fl[clave + '_z'] is not None])
            etiquetas.append(f'{nombre}\n{clave}')
    ax.boxplot(datos, labels=etiquetas, showfliers=True)
    ax.axhline(0, color='k', lw=0.8)
    for y in (3, -3):
        ax.axhline(y, color='r', lw=0.6, ls='--')
    ax.set_ylabel('error Z - cinta [cm]')
    ax.tick_params(axis='x', labelsize=7)
    fig.tight_layout()
    fig.savefig(salida / 'errores.png', dpi=110)
    plt.close(fig)

    if 'd90' in todos:   # grupos de profundidad de cada imagen de d90 y la banda de tamaño
        real, filas = todos['d90']
        fig, ax = plt.subplots(figsize=(10, 3.5))
        for k, fl in enumerate(filas):
            zs = [float(z) for z in fl['grupos_z'].split()]
            ns = [int(n) for n in fl['grupos_n'].split()]
            ax.scatter([k] * len(zs), [z * 100 for z in zs], s=[max(8, n / 3) for n in ns], c='C0', alpha=.6)
            zt = fl['z_tamano'] + RADIO_M
            ax.vlines(k, (zt * BANDA[0] - RADIO_M) * 100, (zt * BANDA[1] - RADIO_M) * 100, color='C2', alpha=.3, lw=4)
        ax.axhline(real * 100, color='k', lw=1)
        ax.set_title('d90: grupos de profundidad (tamaño del punto = píxeles) y banda de tamaño (verde)')
        ax.set_ylabel('Z del grupo [cm]')
        fig.tight_layout()
        fig.savefig(salida / 'd90_grupos.png', dpi=110)
        plt.close(fig)


def recortes_png(recortes, salida):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ejes = plt.subplots(len(recortes), 4, figsize=(8, 2.1 * len(recortes)))
    for fila, (nombre, rs) in zip(np.atleast_2d(ejes), recortes.items()):
        for ax, r in zip(fila, rs + [None] * (4 - len(rs))):
            ax.axis('off')
            if r is not None:
                ax.imshow(r)
        fila[0].set_title(nombre, fontsize=8, loc='left')
    fig.tight_layout()
    fig.savefig(salida / 'recortes.png', dpi=110)
    plt.close(fig)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'datos/validacion_profundidad_20261122')
