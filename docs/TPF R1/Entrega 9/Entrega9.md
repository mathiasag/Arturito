---
**UNIVERSIDAD NACIONAL DE ASUNCIÓN**

**FACULTAD DE INGENIERÍA**

# **ROBÓTICA I**

TRABAJO PRÁCTICO FINAL 2026S2

## **"Robot móvil recogedor de frutas"**

<!-- celda -->

---
### **Grupo [2]:**

---

*   Pablo Junior Otazu Lujan
*   Gabriela Belén Orrego Arzamendia
*   Héctor Dejesús Velázquez Ojeda
*   Mathias Ramón Aguilar Delvalle

**ENTREGA [9]:** Integración y control (completamente funcional) — Informe final

**Fecha:** 27/11/2026 (actualizado al 03/12/2026)

**Versión:** [1.1]

<!-- celda -->

---
## **Resumen**

Este cuaderno es el informe final del trabajo práctico. Reúne lo hecho en las Entregas 1 a 8, corrige lo que cambió en el camino y presenta el resultado de la integración: el robot «Arturito R2D2», una base móvil con un brazo de tres articulaciones, una pinza con muñeca giratoria y un par de cámaras, que se ubica junto al limonero, detecta los limones, los arranca y los deposita en una canasta que lleva encima.

Esta versión (1.1) actualiza el informe al 03/12: la cosecha se maneja desde la app Arturito, con tres tareas (Recolector estático, Rodear árbol e Hilera), el robot se ubica junto a la maceta con un lidar, el brazo se reimprimió con una biela nueva y el punto de agarre se recalibró. Las secciones que cambiaron son la 1, la 2, la 3, la 5, la 7, la 8, la 9, la 10, la 11, la 12 y la 13.

#### Estado del sistema al cierre del informe

| Subsistema | Estado |
| :--- | :--- |
| Base móvil y seguridad | Mando desde la app Arturito en el celular; frena sola a 20 cm de un obstáculo; paragolpes, seta, detección de vuelco y corte por batería baja |
| Brazo (J1, J2, J3) | Control en lazo cerrado; J2 y J3 coordinadas dentro de la zona segura del cuatro barras; repetibilidad de 0,06° a 0,2°. Reimpreso el 30/11 con una biela nueva |
| Pinza y muñeca | Sujeta limones de 51 mm (abre 73 mm); la muñeca gira ±90° para desprenderlos |
| Visión | YOLO26n en la Raspberry Pi 5 (P = 0,894 y R = 0,832 en la Entrega 8; P = 0,929 y R = 0,922 con fotos propias después) y posición 3D corregida con un ajuste fino de 9 puntos (error típico de ±0,7 cm lateral, ±0,9 cm en altura y ±2,4 cm en profundidad) |
| Ubicación junto al árbol | Lidar TFmini-S lateral: el robot se corre solo para quedar a 32–34 cm de la maceta (hasta 2 reintentos) |
| Cosecha autónoma | Tres tareas desde la app: Recolector estático (3 de 3 el 23/11), Rodear árbol en 4 paradas (3 de 3 el 1/12) e Hilera de 1 a 3 árboles (2 de 2 en el primer árbol el 2/12) |
| Navegación con banderín ArUco | Programada y probada en la simulación (Gazebo); en el robot real el árbol se ubica con el lidar |


<p align="center">
<img src="https://drive.google.com/uc?export=view&id=1CUmff9ExtZHR_bXWc9y8raOICxY9rA8u" width="500">
  <br>
  <b>Fig. 1.</b> El robot «Arturito R2D2» con el brazo, la pinza y el mástil de las cámaras.
</p>

<!-- celda -->

---
## **1. Tarea y alcance**

<!-- celda -->

#### Objetivo

Desarrollar e integrar una plataforma robótica autónoma capaz de detectar, localizar, alcanzar y cosechar limones sin dañar el fruto, coordinando la navegación de la base, la visión tridimensional, el control del brazo y los actuadores de la herramienta.

#### Secuencia de trabajo del robot

<div align="center">

Ubicarse junto al árbol $\rightarrow$ Escanear $\rightarrow$ Detectar $\rightarrow$ Localizar en 3D $\rightarrow$ Aproximar $\rightarrow$ Sujetar $\rightarrow$ Traccionar y girar $\rightarrow$ Retirar $\rightarrow$ Depositar $\rightarrow$ Siguiente limón o siguiente parada

</div>

#### Cambios respecto de la consigna y del plan inicial

| Tema | Plan inicial | Solución final | Motivo |
| :--- | :--- | :--- | :--- |
| Desplazamiento | Recorrido lineal de 1,20 m | Tres tareas: una parada junto al árbol, 4 paradas alrededor o una hilera de 1 a 3 árboles | Una parada alcanza ≈ 31 % de los limones; 4 paradas, el 100 % (prueba 26) |
| Extracción | Succión | Pinza de dos dedos: tracción de 2 cm, giro de la muñeca y arrastre de la rama | Imita la cosecha manual [2], [3] |
| Depósito | Cajones clasificados por tamaño | Una canasta sobre la base | La clasificación no llegó a implementarse |
| Localización del árbol | — | Lidar TFmini-S que mide la distancia a la maceta; el banderín ArUco quedó en la simulación | La IMU no tiene brújula, el GPS tiene ≈ 21 m de error (σ medida) y el lidar da la distancia a la maceta en cada parada |
| Operación | Programa de misión en la Pi | App Arturito en el celular, conectada a un puente en la Pi | El operador elige la tarea, ve la cámara y puede detener el robot |

<!-- celda -->

---
## **2. Recorrido del proyecto**

<!-- celda -->

Cada entrega tiene su propio cuaderno y su carpeta en el Drive, con las imágenes, los artículos y las evidencias que la respaldan.

| Entrega | Fecha | Tema | Lo que quedó en el diseño final | Cuaderno | Carpeta |
| :---: | :---: | :--- | :--- | :---: | :---: |
| 1 | 18/08 | Morfología y arquitectura | Brazo articulado RRR + muñeca + pinza sobre base móvil | [Entrega 1](https://colab.research.google.com/drive/1Ltd5p6Lq3HyzwvGrcAJnMvAD3GCphSxD) | [Carpeta](https://drive.google.com/drive/folders/1KLtyCSA4u9uv7SOvmWjEF8aYAyjyzecy) |
| 2 | 27/08 | Diseño preliminar | Concepto de pinza con agarre y torsión | [Entrega 2](https://colab.research.google.com/drive/1lps3s6gnkc93p9WymxKzls_sqqeZXVQv) | [Carpeta](https://drive.google.com/drive/folders/1nXj8BahvRe38q4iQLY7ArUY7yPdVS07O) |
| 3 | 13/09 | Cinemática directa | Modelo geométrico y DH con el cierre del cuatro barras | [Entrega 3](https://colab.research.google.com/drive/1PFKagJ53QLwO6Cc_TZpM57lRlltGWZYR) | [Carpeta](https://drive.google.com/drive/folders/1sWFpIJqjQAOVR080sJgbWZhThWlI3i-U) |
| 4 | 23/09 | Cinemática inversa | Método en dos etapas (recalculado aquí con el balancín de 90 mm) | [Entrega 4](https://colab.research.google.com/drive/11de830SOgnsykDCb0t3x-RM53J1F49R2) | [Carpeta](https://drive.google.com/drive/folders/131Ic1-VF8VYrxtsPvdpfBfK8vZduF9w9) |
| 5 | 27/09 | Motores en lazo abierto | Modelo de primer orden del 36GP-555 | [Entrega 5](https://colab.research.google.com/drive/1Rrn4dWGVKXe_XMmJ5GAswFPNMkFraPts) | [Carpeta](https://drive.google.com/drive/folders/1J_SVqib-3sdKWRr_Rzmlh3v7vJH1lyjB) |
| 6 | 04/10 | Control en lazo cerrado | Control en cascada P + PI con compensación de zona muerta | [Entrega 6](https://colab.research.google.com/drive/1sFDSmahgVNA_Mv-j_dXyPVC5CnD05ANs) | [Carpeta](https://drive.google.com/drive/folders/1APAea6dg3GC0EV6JO6RZKu5142ZqOOEa) |
| 7 | 18/10 | Diseño final y montaje | Balancín alargado a 60 mm (90 mm en el diseño final), PLA-CF, IBT-2, motores 36-555 en J2 y J3 | [Entrega 7](https://colab.research.google.com/drive/1n5vEfSEfTQcbQZ_wEXqIo_hP_W6MWpTt) | [Carpeta](https://drive.google.com/drive/folders/1OcwLbmNgLVJzRCwKmk2IdGpUL9unyhHC) |
| 8 | 01/11 | Visión artificial | YOLO26n en la Raspberry Pi 5 y visión estéreo | [Entrega 8](https://colab.research.google.com/drive/14EYIK5PjD4RKbt4TvPuuG4uEJSVy7NhZ) | [Carpeta](https://drive.google.com/drive/folders/1jMpml2V6CARzGf1UwgtPQUHwf8NQ-H_Q) |


Cada componente (sensor, motor y servomotor) fue validado inicialmente de forma individual mediante su propio programa de prueba. Solo tras confirmar su correcto funcionamiento se los integró en un sistema completo. La siguiente celda genera la línea de tiempo correspondiente a este proceso.

<!-- celda -->

```python
# @title Línea de tiempo de las pruebas (23/09 – 03/12/2026)
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import date

etapas = [  # (etapa, inicio, fin, color)
    ("1. Primeros pasos",        date(2026, 9, 23), date(2026, 9, 25), "#7fa7d4"),
    ("2. Conocer los motores",   date(2026, 9, 25), date(2026, 9, 26), "#4f81bd"),
    ("3. Primer control",        date(2026, 10, 1), date(2026, 10, 13), "#2f5f9a"),
    ("4. Articulaciones",        date(2026, 10, 17), date(2026, 10, 31), "#5ba35b"),
    ("5. Brazo completo",        date(2026, 10, 31), date(2026, 11, 11), "#2e6b30"),
    ("6. Pinza y sensores",      date(2026, 11, 6), date(2026, 11, 6), "#b8960c"),
    ("7. Robot completo",        date(2026, 11, 11), date(2026, 11, 19), "#c0392b"),
    ("8. Tareas desde la app",   date(2026, 11, 20), date(2026, 12, 3), "#8e44ad"),
]
fig, ax = plt.subplots(figsize=(11, 4.2))
for i, (nom, a, b, c) in enumerate(etapas):
    ini = mdates.date2num(a)
    ax.barh(i, max(mdates.date2num(b) - ini, 0.6), left=ini, color=c, height=0.55)
    ax.text(mdates.date2num(b) + 0.6, i, f"{a:%d/%m}–{b:%d/%m}", va="center", fontsize=8)
hitos = {"Agarre con visión (13/11)": date(2026, 11, 13),
         "Cosecha 2 de 3 (18/11)": date(2026, 11, 18),
         "Recolector 3 de 3 (23/11)": date(2026, 11, 23),
         "Rodear 3 de 3 (1/12) · Hilera (2/12)": date(2026, 12, 1)}
for j, (t, d) in enumerate(hitos.items()):
    ax.axvline(mdates.date2num(d), color="gray", ls="--", lw=0.8)
    ax.text(mdates.date2num(d) - 0.4, 1.6, t, fontsize=7.5, ha="right", va="center", rotation=90, color="dimgray")
ax.set_yticks(range(len(etapas)), [e[0] for e in etapas])
ax.invert_yaxis()
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
ax.set_title("Etapas de las pruebas de integración")
ax.grid(axis="x", alpha=0.3)
plt.tight_layout(); plt.show()
```

<!-- celda -->

---
## **3. Morfología y diseño final**

<!-- celda -->

El robot tiene dos partes: una base móvil de tracción diferencial y un brazo articulado RRR montado atrás a la izquierda de la base. El brazo sigue la arquitectura del uArm Swift o del Dobot Magician [5]: los motores del hombro y del codo están en la base, y el codo se acciona mediante un mecanismo de cuatro barras, de modo que el antebrazo no carga el peso de un motor [4], [6].

| Articulación | Función | Rango de diseño | Actuador y transmisión |
| :--- | :--- | :---: | :--- |
| J1 (base) | Orienta el brazo hacia el limón | 45° a 225° | 36GP-555 + correa GT2 18 → 84 |
| J2 (hombro) | Levanta la barra principal | −25° a 135° | 36-555 + engranajes helicoidales dobles 15 → 75 |
| J3 (codo) | Mueve el balancín del cuatro barras | −50° a 50° | 36-555 + engranajes helicoidales dobles 15 → 75 |
| J4 (muñeca) | Gira la pinza para desprender el limón | −90° a 90° | Servo RDS3218 |
| Pinza | Sujeta el limón | 0 a 73 mm | Servo RDS3218 |

En J1, 90° apunta hacia la izquierda del robot, que es el lado donde se estaciona el árbol. J2 y J3 no son independientes: el cuatro barras solo se puede armar en una franja de combinaciones de $(q_2, q_3)$, medida en el robot con un joystick (prueba 17), que el firmware usa como límite de seguridad.

El concepto es el mismo que el de los robots industriales de paletizado, como el KUKA KR 40 PA (4 ejes, 40 kg de carga y 2091 mm de alcance) [15]: el motor del codo queda cerca del hombro y mueve el antebrazo a través de un sistema de barras, y es ese sistema, no los servos, el que mantiene la pinza paralela mientras el brazo sube, baja o se estira [6]. La diferencia es que el KUKA usa un paralelogramo y en este brazo las barras tienen largos distintos (ver la nota siguiente); aun así, en el robot la pinza se mantiene paralela por el sistema de barras. Los servos solo giran la pinza sobre su eje (J4) y la abren o cierran.

> Nota. En las Entregas 1, 3 y 7 se llamó "paralelogramo" al mecanismo del codo. En rigor no lo es: la barra principal (350,22 mm) y el acoplador (338 mm) tienen largos distintos, igual que los balancines (90 y 40 mm). Por eso el ángulo del antebrazo $q_{3O}$ no es lineal en $q_3$ y se obtiene con el cierre del cuatro barras (sección 4).


<p align="center">
<img src="https://drive.google.com/uc?export=view&id=1HGrjBzB5KM3XzJsMMhDXzSZXTtaJGPwf" width="800">
  <br>
  <b>Fig. 2.</b> Cadena cinemática del brazo, desde la base móvil hasta la pinza.
</p>

<p align="center">
<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI3NjAiIGhlaWdodD0iNjAwIiB2aWV3Qm94PSIwIDAgNzYwIDYwMCIgZm9udC1mYW1pbHk9IkFyaWFsLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iMTMiIGZpbGw9IiMyMjIiPjxyZWN0IHdpZHRoPSI3NjAiIGhlaWdodD0iNjAwIiBmaWxsPSJ3aGl0ZSIvPjx0ZXh0IHg9IjM4MCIgeT0iMjgiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtc2l6ZT0iMTUiIGZvbnQtd2VpZ2h0PSJib2xkIj5DdWF0cm8gYmFycmFzIGRlbCBjb2RvIGNvbiBlbCBiYWxhbmPDrW4gcm9qbyBkZSA5MCBtbTwvdGV4dD48bGluZSB4MT0iMzMwLjAiIHkxPSI1MjAuMCIgeDI9IjMzMC4wIiB5Mj0iNTY2LjAiIHN0cm9rZT0iIzg4OCIgc3Ryb2tlLXdpZHRoPSI1IiBzdHJva2UtbGluZWNhcD0icm91bmQiLz48bGluZSB4MT0iMjUwLjciIHkxPSI0NTMuNSIgeDI9IjM3NC41IiB5Mj0iODUuMCIgc3Ryb2tlPSIjZTZiODAwIiBzdHJva2Utd2lkdGg9IjYiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIvPjxsaW5lIHgxPSIzMzAuMCIgeTE9IjUyMC4wIiB4Mj0iMzk5LjkiIHkyPSIxMjMuNCIgc3Ryb2tlPSIjMmNhMDJjIiBzdHJva2Utd2lkdGg9IjYiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIvPjxsaW5lIHgxPSIzOTkuOSIgeTE9IjEyMy40IiB4Mj0iNjA5LjIiIHkyPSI0MzkuMyIgc3Ryb2tlPSIjMWY1ZmQ2IiBzdHJva2Utd2lkdGg9IjYiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIvPjxsaW5lIHgxPSIzNzQuNSIgeTE9Ijg1LjAiIHgyPSIzOTkuOSIgeTI9IjEyMy40IiBzdHJva2U9IiMzZmE5ZjUiIHN0cm9rZS13aWR0aD0iNiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIi8+PGxpbmUgeDE9IjMzMC4wIiB5MT0iNTIwLjAiIHgyPSIyNTAuNyIgeTI9IjQ1My41IiBzdHJva2U9IiNlMDMwMzAiIHN0cm9rZS13aWR0aD0iNiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIi8+PGNpcmNsZSBjeD0iMzMwLjAiIGN5PSI1MjAuMCIgcj0iNiIgZmlsbD0id2hpdGUiIHN0cm9rZT0iIzMzMyIgc3Ryb2tlLXdpZHRoPSIyIi8+PGNpcmNsZSBjeD0iMzk5LjkiIGN5PSIxMjMuNCIgcj0iNiIgZmlsbD0id2hpdGUiIHN0cm9rZT0iIzMzMyIgc3Ryb2tlLXdpZHRoPSIyIi8+PGNpcmNsZSBjeD0iMjUwLjciIGN5PSI0NTMuNSIgcj0iNiIgZmlsbD0id2hpdGUiIHN0cm9rZT0iIzMzMyIgc3Ryb2tlLXdpZHRoPSIyIi8+PGNpcmNsZSBjeD0iMzc0LjUiIGN5PSI4NS4wIiByPSI2IiBmaWxsPSJ3aGl0ZSIgc3Ryb2tlPSIjMzMzIiBzdHJva2Utd2lkdGg9IjIiLz48Y2lyY2xlIGN4PSI2MDkuMiIgY3k9IjQzOS4zIiByPSI3IiBmaWxsPSIjMjIyIiBzdHJva2U9IiMzMzMiIHN0cm9rZS13aWR0aD0iMiIvPjx0ZXh0IHg9IjM0OC4wIiB5PSI1MjQuMCIgdGV4dC1hbmNob3I9InN0YXJ0Ij5Ib21icm8gQTwvdGV4dD48dGV4dCB4PSIzNDguMCIgeT0iNTQyLjAiIHRleHQtYW5jaG9yPSJzdGFydCI+SjIgbXVldmUgbGEgYmFycmEgdmVyZGUgwrcgSjMgbXVldmUgZWwgYmFsYW5jw61uIHJvam88L3RleHQ+PHRleHQgeD0iNDEzLjkiIHk9IjExNS40IiB0ZXh0LWFuY2hvcj0ic3RhcnQiIGZvbnQtd2VpZ2h0PSJib2xkIj5Db2RvIEI8L3RleHQ+PHRleHQgeD0iNjIzLjIiIHk9IjQ0NC4zIiB0ZXh0LWFuY2hvcj0ic3RhcnQiIGZvbnQtd2VpZ2h0PSJib2xkIj5NdcOxZWNhIFAzPC90ZXh0Pjx0ZXh0IHg9IjIzOC43IiB5PSI0NTcuNSIgdGV4dC1hbmNob3I9ImVuZCI+QmFsYW5jw61uIHJvam8gbDMsMCA9IDkwIG1tPC90ZXh0Pjx0ZXh0IHg9IjIzOC43IiB5PSI0NzQuNSIgdGV4dC1hbmNob3I9ImVuZCI+KG1vdmlkbyBwb3IgSjMpPC90ZXh0Pjx0ZXh0IHg9IjM2Mi41IiB5PSI3MS4wIiB0ZXh0LWFuY2hvcj0iZW5kIj5CYWxhbmPDrW4gZGUgc2FsaWRhIGwzLDEgPSA0MCBtbTwvdGV4dD48dGV4dCB4PSIzNjIuNSIgeT0iODguMCIgdGV4dC1hbmNob3I9ImVuZCI+KHRyYW1vIGNvcnRvIGRlbCBhbnRlYnJhem8pPC90ZXh0Pjx0ZXh0IHg9IjMwMC42IiB5PSIyNjkuMiIgdGV4dC1hbmNob3I9ImVuZCI+QWNvcGxhZG9yIGw0ID0gMzM4IG1tPC90ZXh0Pjx0ZXh0IHg9IjM3OS4wIiB5PSIzNjEuNyIgdGV4dC1hbmNob3I9InN0YXJ0Ij5CYXJyYSB2ZXJkZSBsMiA9IDM1MCwyMiBtbTwvdGV4dD48dGV4dCB4PSIzNzkuMCIgeT0iMzc4LjciIHRleHQtYW5jaG9yPSJzdGFydCI+KGhvbWJybyDihpIgY29kbyk8L3RleHQ+PHRleHQgeD0iNTE2LjYiIHk9IjI3MS4zIiB0ZXh0LWFuY2hvcj0ic3RhcnQiPkFudGVicmF6byBsMyA9IDMyOSw1MSBtbTwvdGV4dD48dGV4dCB4PSIzODAiIHk9IjU4NSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzU1NSI+UG9zZSBkaWJ1amFkYTogcTIgPSA4MMKwLCBxMyA9IOKIkjUwwrAgKM6zNCA9IOKIkjYwwrApLCBjb2RvIHEzTyA9IOKIkjEzNiw1wrAsIMOhbmd1bG8gZGUgdHJhbnNtaXNpw7NuIM68ID0gNTLCsC4gQSBlc2NhbGEuPC90ZXh0Pjwvc3ZnPg==" width="800">
  <br>
  <b>Fig. 3.</b> Cuatro barras del codo con el balancín rojo de 90 mm del diseño final, a escala.
</p>



<!-- celda -->

#### Medidas y masas

| Símbolo | Elemento | Medida [mm] |
| :---: | :--- | :---: |
| $h_1$ | Altura del hombro | 150,00 |
| $l_2$ | Barra principal | 350,22 |
| $l_3$ | Antebrazo (codo → muñeca $P_3$) | 329,51 |
| $l_4$ | Acoplador | 338,00 |
| $l_{3,0}$ | Balancín de entrada (rojo) | 90,00 |
| $l_{3,1}$ | Balancín de salida | 40,00 |
| $L_p$ | Pinza | 190,00 |

El balancín rojo cambió dos veces a lo largo del proyecto. Empezó con 40 mm (Entregas 1 a 4); con ese largo el cuatro barras no cumplía el criterio de Grashof y tenía puntos muertos. En la Entrega 7 se alargó a 60 mm y, en el último cambio, a 90 mm, que es el largo del robot final y el que usan todos los cálculos de este informe. Con 90 mm el mecanismo cumple Grashof: la barra más corta más la más larga suman $40 + 350{,}22 = 390{,}22$ mm, menos que las otras dos, $90 + 338 = 428$ mm. El codo recorre ≈ 149° con un ángulo de transmisión entre 15° y 165°.

| Balancín rojo $l_{3,0}$ | Entregas | Grashof ($s + l$ frente a $p + q$) | Recorrido del codo |
| :---: | :--- | :---: | :---: |
| 40 mm | 1 a 4 | 390,22 > 378: no cumple | ≈ 113° |
| 60 mm | 7 y 8 | 390,22 ≤ 398: cumple | ≈ 147° |
| 90 mm | Diseño final (9) | 390,22 ≤ 428: cumple | ≈ 149° |

Reimpresión del 30/11. El 26/11 se rompió una pieza del brazo y se reimprimió la biela del cuatro barras (350 mm entre agujeros). Con la pieza nueva se volvieron a medir la franja de $(q_2, q_3)$ con el joystick, el modelo de la punta (12 poses medidas con cinta, 17 mm de error medio) y el ajuste fino del agarre (sección 7). En el robot, el giro de J1 hacia afuera queda limitado por el mástil de las cámaras, que el brazo toca si sigue girando.

| Componente | Masa [g] |
| :--- | ---: |
| Barra principal (estimada del CAD) | 515,9 |
| Antebrazo sin pinza (estimado del CAD) | 362,6 |
| Pinza anterior armada con sus dos servos (pesada en la Entrega 7) | 246 |
| Limón de diseño | 200 |
| Total de piezas impresas (17 piezas, pesadas) | 1177 |

#### Materiales

Las piezas del brazo y de la pinza se imprimieron en PLA con fibra de carbono (Elegoo Neptune 4), más rígido que el PLA común [7], con las capas a lo largo de los eslabones [8]. La base es de madera de 1 cm.

#### Transmisiones: engranajes helicoidales dobles

En J2 y J3, el motor mueve la articulación a través de un par de engranajes de 15 y 75 dientes (5:1). La primera versión usaba engranajes helicoidales simples, y con el peso del brazo saltaban dientes de vez en cuando: la articulación perdía la posición sin que el encoder lo detectara, porque el encoder está en el motor y el salto ocurre después.

Por eso se reemplazaron por engranajes helicoidales dobles (dentado en "V", tipo espina de pescado), con dos hileras de dientes inclinadas en sentidos opuestos:

- Más dientes en contacto a la vez: la carga se reparte y es más difícil que un diente salte.
- Empuje axial compensado: cada hilera empuja hacia un lado y las fuerzas se anulan, así que el engranaje no tiende a desplazarse sobre su eje ni a separarse del piñón.
- Menos juego y menos ruido, porque los dientes engranan en forma gradual.

Con los engranajes dobles, los saltos de dientes disminuyeron considerablemente.

| Articulación | Transmisión inicial | Transmisión final | Motivo del cambio |
| :--- | :--- | :--- | :--- |
| J1 | Correa GT2 18 → 84 (4,67:1) | Sin cambios | — |
| J2 y J3 | Helicoidales simples 15 → 75 (5:1) | Helicoidales dobles 15 → 75 (5:1) | Saltaban dientes con el peso del brazo |

#### Pinza

La pinza agarra el limón, tracciona 2 cm para tensar el pedúnculo y gira para cortarlo [2], [3]. En el diseño final tiene dos dedos accionados por un servo a través de un brazo en estrella y cuatro uniones con pernos; un segundo servo, ubicado atrás, gira toda la pinza (J4). El conjunto mide ≈ 198 × 160 × 128 mm. Abre 73 mm y sujeta firme un limón de 51 mm (medido el 18/11), lo que deja margen si el brazo llega algo corrido. Los dos servos DSSERVO RDS3218 se alimentan a 6 V desde un convertidor independiente.

<p align="center">
  <img src="https://drive.google.com/uc?export=view&id=1rL35StXvDwxIsOmN8bIoPRTdQoLtfUE4" width="400">
  <br>
  <b>Fig. 4.</b> Modelo CAD del brazo.
</p>

<p align="center">
  <img src="data:image/jpeg;base64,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" width="400">
  <br>
  <b>Fig. 5.</b> Diseño final de la pinza con la muñeca (J4).
</p>



<!-- celda -->

---
## **4. Cinemática definitiva**

<!-- celda -->

El desarrollo completo de la cinemática está en las Entregas 3 (directa) y 4 (inversa). Aquí se resume con la geometría final (balancín de 90 mm) y se verifica con código.

Directa. El cierre del cuatro barras da el ángulo del antebrazo a partir de $\gamma_4 = q_2 + q_3 - \frac{\pi}{2}$:

$$
q_{3O}=\operatorname{atan2}\!\left(l_{3,0}\sin\gamma_4,\; l_2-l_{3,0}\cos\gamma_4\right)-\cos^{-1}\!\left(\frac{L^2+l_{3,1}^2-l_4^2}{2\,L\,l_{3,1}}\right),\qquad L=\sqrt{l_2^2+l_{3,0}^2-2\,l_2\,l_{3,0}\cos\gamma_4}
$$

$$
\mathbf{P}_3=
\begin{bmatrix}
\left[l_2\cos q_2+l_3\cos(q_2+q_{3O})\right]\cos q_1\\
\left[l_2\cos q_2+l_3\cos(q_2+q_{3O})\right]\sin q_1\\
h_1+l_2\sin q_2+l_3\sin(q_2+q_{3O})
\end{bmatrix}
$$

Inversa (dos etapas).
1. Brazo equivalente: $q_1=\operatorname{atan2}(y,x)$; por ley de cosenos se obtiene $q_{3O}$ y luego $q_2$.
2. Inversión del cuatro barras: a partir de $q_{3O}$ se calcula $\gamma_4$, y de ahí $q_3=\gamma_4-q_2+\frac{\pi}{2}$.

Cada solución se acepta solo si respeta los límites articulares, la rama física del mecanismo ($-180°<\gamma_4<0°$) y un ángulo de transmisión entre 15° y 165°, y si al pasarla por la cinemática directa devuelve el punto pedido.

La celda siguiente define el modelo y las demás lo verifican.

<!-- celda -->

```python
# @title Modelo cinemático definitivo

# CINEMÁTICA DEFINITIVA — Robot "Arturito R2D2" (balancín de entrada de 90 mm)

import numpy as np
import matplotlib.pyplot as plt

h1  = 150.00    # altura del hombro
l2  = 350.22    # barra principal (verde)
l3  = 329.51    # antebrazo: articulación B -> muñeca P3 (azul)
l4  = 338.00    # acoplador (amarilla)
l30 = 90.00     # balancín de entrada (rojo), movido por J3 (40 mm en la Entrega 4, 60 mm en la Entrega 7)
l31 = 40.00     # balancín de salida (tramo corto del antebrazo)

Q1_LIM = (45.0, 225.0)     # J1: 90° = hacia la izquierda del robot (lado del árbol)
Q2_LIM = (-25.0, 135.0)    # J2
Q3_LIM = (-50.0, 50.0)     # J3 (balancín rojo)
G4_LIM = (-180.0, 0.0)     # rama física: la barra roja no cruza la verde
MU_MIN = 15.0              # ángulo de transmisión mínimo [°]
TOL = 1e-4                 # tolerancia de verificación [mm]


def _norm(a):
    return np.arctan2(np.sin(a), np.cos(a))


def _en(a_rad, lim):
    return lim[0] - 1e-9 <= np.degrees(a_rad) <= lim[1] + 1e-9


def _q1_en_rango(q1):
    """q1 se mide en [0°, 360°) para poder usar el rango 45°–225°."""
    return _en(np.mod(q1, 2*np.pi), Q1_LIM)


def cuatro_barras_directo(g4):
    """gamma4 -> (q3O, mu). Devuelve None si el mecanismo no cierra."""
    L = np.sqrt(l2**2 + l30**2 - 2*l2*l30*np.cos(g4))
    c = (L**2 + l31**2 - l4**2) / (2*l31*L)
    if abs(c) > 1:
        return None
    alfa = np.arctan2(l30*np.sin(g4), l2 - l30*np.cos(g4))
    mu = np.arccos(np.clip((l31**2 + l4**2 - L**2) / (2*l31*l4), -1, 1))
    return alfa - np.arccos(c), mu


def cuatro_barras_inverso(q3O):
    """q3O -> candidatos de gamma4 = -(delta ± epsilon)."""
    psi = -q3O
    e = np.sqrt(l2**2 + l31**2 - 2*l2*l31*np.cos(psi))
    c = (e**2 + l30**2 - l4**2) / (2*l30*e)
    if abs(c) > 1:
        return []
    delta = np.arctan2(l31*np.sin(psi), l2 - l31*np.cos(psi))
    eps = np.arccos(c)
    return [-(delta + eps), -(delta - eps)]


def cinematica_directa(q1, q2, q3):
    """(q1, q2, q3) [rad] -> (P3 [mm], q3O, mu). None si no cierra."""
    r4 = cuatro_barras_directo(q2 + q3 - np.pi/2)
    if r4 is None:
        return None
    q3O, mu = r4
    th = q2 + q3O
    r = l2*np.cos(q2) + l3*np.cos(th)
    P = np.array([r*np.cos(q1), r*np.sin(q1), h1 + l2*np.sin(q2) + l3*np.sin(th)])
    return P, q3O, mu


def config_valida(q1, q2, q3):
    fk = cinematica_directa(q1, q2, q3)
    if fk is None:
        return False
    g4 = _norm(q2 + q3 - np.pi/2)
    mu = np.degrees(fk[2])
    return (_q1_en_rango(q1) and _en(q2, Q2_LIM) and _en(q3, Q3_LIM)
            and _en(g4, G4_LIM) and MU_MIN <= mu <= 180 - MU_MIN)

def cinematica_inversa(x, y, z):
    """P3 deseado [mm] -> (lista de soluciones válidas, motivos de rechazo)."""
    sols, motivos = [], []
    r, zp = np.hypot(x, y), z - h1
    q1 = np.arctan2(y, x) if r > 1e-9 else np.pi/2
    if not _q1_en_rango(q1):
        motivos.append(f"q1 = {np.degrees(np.mod(q1, 2*np.pi)):.1f}° fuera de {Q1_LIM}")
    c3O = (r**2 + zp**2 - l2**2 - l3**2) / (2*l2*l3)
    if abs(c3O) > 1 + 1e-9:
        return [], ["fuera de alcance (demasiado lejos o demasiado cerca del hombro)"]
    a = np.arccos(np.clip(c3O, -1, 1))
    for q3O in (-a, a):
        q2 = _norm(np.arctan2(zp, r) - np.arctan2(l3*np.sin(q3O), l2 + l3*np.cos(q3O)))
        if not _en(q2, Q2_LIM):
            motivos.append(f"rama q3O={np.degrees(q3O):+.1f}°: q2 = {np.degrees(q2):.1f}° fuera de límites")
            continue
        g4s = cuatro_barras_inverso(q3O)
        if not g4s:
            motivos.append(f"rama q3O={np.degrees(q3O):+.1f}°: el cuatro barras no cierra")
        for g4 in g4s:
            q3 = _norm(g4 - q2 + np.pi/2)
            fk = cinematica_directa(q1, q2, q3)
            if fk is None or np.linalg.norm(fk[0] - [x, y, z]) > TOL:
                continue                      # otra rama de ensamble
            if config_valida(q1, q2, q3):
                sols.append(dict(q1=q1, q2=q2, q3=q3, q3O=fk[1], mu=fk[2],
                                 err=float(np.linalg.norm(fk[0] - [x, y, z]))))
            else:
                motivos.append(f"rama q3O={np.degrees(q3O):+.1f}°: q3 = {np.degrees(q3):.1f}°, "
                               f"γ4 = {np.degrees(_norm(g4)):.1f}° o μ = {np.degrees(fk[2]):.1f}° fuera de límites")
    sols.sort(key=lambda s: abs(s["q3"]))
    return sols, (motivos or ["sin solución con los límites actuales"])


def espacio_trabajo(n=40000, semilla=1):
    rng = np.random.default_rng(semilla)
    Q = np.radians(np.column_stack([rng.uniform(*Q1_LIM, n), rng.uniform(*Q2_LIM, n),
                                    rng.uniform(*Q3_LIM, n)]))
    pts, qs = [], []
    for q1, q2, q3 in Q:
        if config_valida(q1, q2, q3):
            pts.append(cinematica_directa(q1, q2, q3)[0]); qs.append((q1, q2, q3))
    return np.array(pts), np.array(qs)
```

<!-- celda -->

```python
# @title Verificación: Grashof, ida y vuelta directa → inversa y ejemplo
d, R = np.degrees, np.radians

barras = sorted([l2, l4, l30, l31])
print(f"Grashof: s + l = {barras[0] + barras[3]:.2f} mm  <=  p + q = {barras[1] + barras[2]:.2f} mm  ->",
      "CUMPLE" if barras[0] + barras[3] <= barras[1] + barras[2] else "no cumple")

# Recorrido del codo: q3O sobre toda la rama física, con ángulo de transmisión entre 15° y 165°
_g4 = np.radians(np.linspace(-179.9, -0.1, 20000))
_cb = [cuatro_barras_directo(g) for g in _g4]
_ok = [(g, r[0]) for g, r in zip(_g4, _cb) if r is not None and MU_MIN <= np.degrees(r[1]) <= 180 - MU_MIN]
print(f"El cuatro barras se arma con γ4 entre {d(_ok[0][0]):.1f}° y {d(_ok[-1][0]):.1f}°; "
      f"recorrido del codo (q3O): {d(max(q for _, q in _ok) - min(q for _, q in _ok)):.1f}°")

W, Qw = espacio_trabajo()
print(f"Espacio de trabajo: {len(W)} configuraciones válidas de 40 000 sorteadas")

# Ida y vuelta: (q1,q2,q3) -> P3 -> IK -> se tiene que recuperar (q1,q2,q3)
err_ang, err_pos, fallas = [], [], 0
for q in Qw[:3000]:
    P = cinematica_directa(*q)[0]
    sols, _ = cinematica_inversa(*P)
    if not sols:
        fallas += 1; continue
    err_ang.append(min(np.abs(np.arctan2(np.sin(np.array([s["q1"], s["q2"], s["q3"]]) - q),
                                         np.cos(np.array([s["q1"], s["q2"], s["q3"]]) - q))).max() for s in sols))
    err_pos.append(min(s["err"] for s in sols))
print(f"Ida y vuelta sobre 3000 configuraciones: {fallas} sin solución, "
      f"error angular máx. = {d(max(err_ang)):.1e}°, error de posición máx. = {max(err_pos):.1e} mm")

print("\nPoses de referencia:")
for nombre, q in [("Reposo (dentro de la zona útil)", (90, 80, -50)), ("Brazo hacia el árbol", (90, 45, -30)),
                  ("Borde de la zona útil (γ4 = -90°)", (90, 30, -30)),
                  ("Reposo provisorio de la Entrega 7", (75, 94, -50))]:
    fk = cinematica_directa(*R(q))
    if fk is None:
        print(f"  {nombre:38s} q = {q}  ->  el cuatro barras no se arma con l30 = {l30:.0f} mm")
        continue
    P, q3O, mu = fk
    print(f"  {nombre:38s} q = {q}  ->  P3 = ({P[0]:7.1f}, {P[1]:7.1f}, {P[2]:6.1f}) mm,"
          f"  q3O = {d(q3O):7.2f}°,  mu = {d(mu):5.1f}°")

objetivo = (0.0, 450.0, 250.0)   # un limón a la izquierda del robot [mm]
sols, motivos = cinematica_inversa(*objetivo)
print(f"\nIK para P3 = {objetivo} mm:")
for s in sols:
    print(f"  q1 = {d(s['q1']):.2f}°, q2 = {d(s['q2']):.2f}°, q3 = {d(s['q3']):.2f}°  "
          f"(q3O = {d(s['q3O']):.2f}°, mu = {d(s['mu']):.1f}°, error = {s['err']:.1e} mm)")
if not sols:
    print("  no alcanzable:", motivos)
print("IK para (900, 0, 150) mm:", cinematica_inversa(900, 0, 150)[1][0])
```

<!-- celda -->

```python
# @title Espacio de trabajo del punto muñeca P3
r_w = np.hypot(W[:, 0], W[:, 1])
fig, ax = plt.subplots(1, 2, figsize=(12, 5), dpi=80)
ax[0].scatter(W[:, 1], W[:, 0], s=1, c=W[:, 2], cmap="viridis", alpha=0.5, rasterized=True)
ax[0].plot(0, 0, "ks", ms=8); ax[0].invert_xaxis()
ax[0].set(xlabel="Y [mm] (+Y = izquierda del robot)", ylabel="X [mm] (+X = adelante)",
          title="Vista superior (color = altura Z)", aspect="equal")
ax[1].scatter(r_w, W[:, 2], s=1, alpha=0.4, color="royalblue")
ax[1].axhline(0, color="saddlebrown", lw=1, ls="--", label="Base del brazo (z = 0)")
ax[1].set(xlabel="Distancia horizontal al eje de J1, r [mm]", ylabel="Z [mm]",
          title="Vista lateral, plano r–Z", aspect="equal")
ax[1].legend(loc="lower left")
for a in ax: a.grid(alpha=0.3)
plt.tight_layout(); plt.show()
print(f"Alcance radial: {r_w.min():.0f} a {r_w.max():.0f} mm;  altura de P3: {W[:, 2].min():.0f} a {W[:, 2].max():.0f} mm")
print("En el robot real, la zona útil es más chica: la recorta la franja medida con el joystick (prueba 17)\n"
      "y la tapa de la base, que impide bajar P3 por debajo de ella.")
```

<!-- celda -->

#### Torque del codo

Con balancines de distinto largo, el codo gira entre 2,2 y 8 veces más que el balancín ($k = \partial q_{3O}/\partial q_3$), así que el motor de J3 tiene que hacer $k$ veces el torque que pide el codo. Se usa la cota conservadora de la Entrega 6 (pinza de 246 g, limón de 200 g, masas en el extremo):

$$
\tau_{balancín}=k\cdot g\,\left|\cos(q_2+q_{3O})\right|\left[m_2\,l_3+(m_p+m_f)(l_3+L_p)\right]
$$

El torque disponible es $22\ \text{kgf·cm}\times5\approx10{,}8$ N·m.

<!-- celda -->

```python
# @title Torque del motor de J3 en todo el espacio de trabajo
g, m2, mp, mf, Lp = 9.81, 0.36264, 0.246, 0.200, 0.190       # SI
L3 = l3 / 1000
T_DISP = 22 * 0.0980665 * 5                                   # 22 kgf·cm × 5  [N·m]
G4_UTIL = (-90.0, -55.0)                                      # zona útil de γ4 [°]

def torque_j3(q2, q3, h=1e-6):
    g4 = q2 + q3 - np.pi/2
    k = abs(cuatro_barras_directo(g4 + h)[0] - cuatro_barras_directo(g4 - h)[0]) / (2*h)
    q3O = cinematica_directa(0, q2, q3)[1]
    t_codo = g * abs(np.cos(q2 + q3O)) * (m2*L3 + (mp + mf)*(L3 + Lp))
    return t_codo, k, k * t_codo

T = np.array([torque_j3(q[1], q[2]) for q in Qw])
G4 = np.degrees(Qw[:, 1] + Qw[:, 2] - np.pi/2)
util = (G4 >= G4_UTIL[0]) & (G4 <= G4_UTIL[1])
i = T[:, 2].argmax()
print(f"Relación k = dq3O/dq3 en el espacio de trabajo: {T[:, 1].min():.2f} a {T[:, 1].max():.2f}")
print(f"Torque disponible en el balancín: {T_DISP:.1f} N·m")
for nombre, (q2, q3) in [("Pose intermedia (q2=60°, q3=-35°)", (60, -35)),
                         ("Brazo hacia el árbol (q2=45°, q3=-30°)", (45, -30)),
                         ("Borde de la zona útil (q2=30°, q3=-30°, γ4=-90°)", (30, -30))]:
    tc, k, tb = torque_j3(*np.radians([q2, q3]))
    print(f"  {nombre:50s} codo {tc:4.2f} N·m × k {k:4.2f} = {tb:5.2f} N·m  -> margen {T_DISP/tb:4.2f}")
print(f"  {'Peor caso del espacio de trabajo':50s} q2 = {np.degrees(Qw[i,1]):.1f}°, q3 = {np.degrees(Qw[i,2]):.1f}°"
      f" (γ4 = {G4[i]:.1f}°)  -> {T[i,2]:.2f} N·m (margen {T_DISP/T[i,2]:.2f})")
print(f"Configuraciones que superan el torque disponible: {100*np.mean(T[:, 2] > T_DISP):.1f} %")
print(f"Zona útil {G4_UTIL[0]:.0f}° <= γ4 <= {G4_UTIL[1]:.0f}°: {100*util.mean():.0f} % del espacio de trabajo, "
      f"torque máximo {T[util, 2].max():.2f} N·m (margen {T_DISP/T[util, 2].max():.2f})")

fig, ax = plt.subplots(figsize=(7, 4.5), dpi=80)
sc = ax.scatter(np.degrees(Qw[:, 1]), np.degrees(Qw[:, 2]), c=T[:, 2], s=3, cmap="magma_r", vmin=0, vmax=27)
ax.scatter(*np.degrees(Qw[T[:, 2] > T_DISP][:, 1:3]).T, s=6, facecolor="none", edgecolor="cyan",
           label="supera 10,8 N·m")
q2l = np.linspace(-25, 135, 2)
for g4l in G4_UTIL:
    ax.plot(q2l, g4l + 90 - q2l, "k--", lw=1)
ax.plot([], [], "k--", lw=1, label="límites de la zona útil (γ4)")
plt.colorbar(sc, label="Torque requerido en el balancín [N·m]")
ax.set(xlabel="q2 [°]", ylabel="q3 [°]", title="Torque de J3 con limón de 200 g (cota conservadora)",
       xlim=(-27, 95), ylim=(-52, 52))
ax.legend(loc="upper right"); ax.grid(alpha=0.3); plt.tight_layout(); plt.show()
```

<!-- celda -->

Resultado (balancín de 90 mm):
- En el espacio de trabajo, k va de 2,2 a 8: crece mucho en los dos extremos del cuatro barras.
- Peor caso: ≈ 26,9 N·m ($q_2\approx24°$, $q_3\approx-35°$, $\gamma_4\approx-100°$), en el extremo inferior del mecanismo.
- ≈ 9,6 % de las configuraciones supera los 10,8 N·m, todas en los extremos del cuatro barras ($\gamma_4<-90°$ o $\gamma_4>-55°$).
- En el robot, J2 y J3 se limitan a la franja medida con el joystick (prueba 17), que el firmware usa como límite de seguridad. El análisis muestra que conviene que esa franja quede dentro de la zona útil $-90°\le\gamma_4\le-55°$: conserva el 72 % del espacio de trabajo y en ella el torque máximo es 10,6 N·m. En las poses de cosecha el margen es mayor: 4,3 N·m con el brazo hacia el árbol (margen 2,5).
- Hombro: 8,0 N·m contra 10,8 N·m disponibles (margen 1,35).
- En la práctica, el brazo cosechó con el limón en la pinza sin perder la posición.

<!-- celda -->

```python
# @title Simulación interactiva: mover el objetivo (x, y, z) y ver la solución
import ipywidgets as widgets

def dibujar(x=0.0, y=450.0, z=250.0):
    sols, motivos = cinematica_inversa(x, y, z)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
    ax[0].scatter(np.hypot(W[:, 0], W[:, 1]), W[:, 2], s=1, alpha=0.08, color="royalblue")
    ax[1].scatter(W[:, 1], W[:, 0], s=1, alpha=0.08, color="royalblue")
    r_obj = np.hypot(x, y)
    if sols:
        s = sols[0]; q2, q3, q3O = s["q2"], s["q3"], s["q3O"]
        A = np.array([0, h1]); B = A + l2*np.array([np.cos(q2), np.sin(q2)])
        C = A + l30*np.array([np.cos(np.pi/2 - q3), np.sin(np.pi/2 - q3)])
        th = q2 + q3O
        D = B - l31*np.array([np.cos(th), np.sin(th)]); P = B + l3*np.array([np.cos(th), np.sin(th)])
        for (a, b, c) in [((0, 0), A, "gray"), (A, B, "#2ecc71"), (A, C, "#e74c3c"),
                          (C, D, "#f1c40f"), (D, P, "#3f51b5")]:
            ax[0].plot([a[0], b[0]], [a[1], b[1]], color=c, lw=4)
        ax[1].plot([0, y], [0, x], color="#3f51b5", lw=4)
        txt = (f"q1 = {np.degrees(np.mod(s['q1'], 2*np.pi)):.1f}°   q2 = {np.degrees(q2):.1f}°   "
               f"q3 = {np.degrees(q3):.1f}°   (q3O = {np.degrees(q3O):.1f}°, μ = {np.degrees(s['mu']):.0f}°)")
        col = "green"
    else:
        txt, col = "NO alcanzable: " + motivos[0], "red"
    ax[0].plot(r_obj, z, "x" if not sols else "o", color=col, ms=10, mew=3)
    ax[1].plot(y, x, "x" if not sols else "o", color=col, ms=10, mew=3)
    ax[0].set(xlabel="r [mm]", ylabel="Z [mm]", title="Plano del brazo", aspect="equal")
    ax[1].set(xlabel="Y [mm]", ylabel="X [mm]", title="Vista superior", aspect="equal"); ax[1].invert_xaxis()
    for a in ax: a.grid(alpha=0.3)
    fig.suptitle(txt, color=col); plt.tight_layout(); plt.show()

sl = lambda v, a, b, n: widgets.FloatSlider(value=v, min=a, max=b, step=5, description=n, continuous_update=False)
widgets.interact(dibujar, x=sl(0, -700, 700, "x [mm]"), y=sl(450, -500, 700, "y [mm]"), z=sl(250, -350, 400, "z [mm]"));
```

<!-- celda -->

---
## **5. Hardware**

<!-- celda -->

El robot tiene una computadora principal, la Raspberry Pi 5, y dos microcontroladores: un ESP32-S3 para la base y un ESP32-WROOM-32D para el brazo, conectados por ROS 2 (micro-ROS por USB).

<p align="center">
<img src="https://drive.google.com/uc?export=view&id=1ispwPl2vsUkrCF3LvlRKFz_b7IFxCvLY" width="800">
  <br>
  <b>Fig. 6.</b> Diagrama de conexión de las partes del robot.
</p>


#### Actuadores

| | J1 (base) | J2 y J3 (hombro y codo) | Muñeca y pinza |
| :--- | :---: | :---: | :---: |
| Motor | 36GP-555, 160 rpm, 50:1 | 36-555, 58 rpm, 139:1 | 2 × servo RDS3218 |
| Transmisión | Correa GT2 18 → 84 (4,67:1) | Helicoidales dobles 15 → 75 (5:1) | — |
| Driver | IBT-2 (BTS7960) | IBT-2 (BTS7960) | PWM directo del ESP32 (50 Hz) |
| Tensión | 12 V | 12 V | 6 V |

Cambio de motores en J2 y J3. El 5840-31ZY con tornillo sin fin, elegido en la Entrega 6, no levantaba el brazo montado; con un resorte de compensación subía, pero oscilaba. El motor de J1 sí lo levantó puesto en el hombro, así que se pasó a los 36-555 de 58 rpm (22 kgf·cm). Estos motores no se autobloquean: sin corriente, el brazo baja hasta un tope mecánico.

Drivers y alimentación. Los tres motores del brazo usan el IBT-2, que no tiene la caída de ≈ 2,4 V del L298N. Sus habilitaciones están unidas en un pin con resistencia a masa, para que los motores queden apagados mientras el ESP32 arranca. La potencia sale de una LiPo 3S con fusible de 20 A y seta de emergencia.

#### Sensores

| Sensor | Para qué |
| :--- | :--- |
| 3 encoders Hall (brazo) y 2 encoders de rueda | Posición y velocidad de las articulaciones; odometría de la base |
| 3 finales de carrera | Homing del brazo al encender |
| IMU MPU-6500 | Giro de la base y detección de vuelco (no tiene brújula) |
| 3 ultrasonidos HC-SR04 y 3 paragolpes | Frenar antes de chocar o al tocar algo |
| 2 cámaras Pi Camera Module 3 NoIR (separadas 100,3 mm, sincronizadas) | Detectar y localizar limones; ver las marcas ArUco |
| Lidar TFmini-S (lateral izquierdo, 14 cm del suelo) | Medir la distancia a la maceta para ubicarse junto al árbol |
| GPS UP501 | Solo registra el recorrido (σ ≈ 21 m) |

Avisos sonoros. Un buzzer en la Raspberry Pi suena cuando algo cambia: seta, vuelco o paragolpes, obstáculo a menos de 20 cm, enlace perdido con un ESP32, homing terminado y batería baja.

<!-- celda -->

---
## **6. Control de las articulaciones**

<!-- celda -->

Cada motor se modeló en lazo abierto como un sistema de primer orden (E5): el 36GP-555 tiene $K\approx1{,}6$ rpm/% y $\tau\approx65$ ms, con una zona muerta de 11 a 17 %. Con ese modelo se diseñó el control en cascada de la Entrega 6: un lazo de posición P (cada 20 ms) pide una velocidad y un lazo de velocidad PI (cada 10 ms) calcula el PWM.

$$
\omega_{ref}=K_{pp}\,(\theta_{ref}-\theta),\qquad
u[k]=u_{ff}+K_p\,e[k]+K_i\,T_s\sum_{j=0}^{k}e[j]
$$

- $u_{ff}$ compensa la zona muerta; la integral tiene anti-windup.
- La velocidad y la aceleración se limitan para no golpear la mecánica ni el árbol; las tres articulaciones arrancan y terminan juntas.
- Protecciones: límites de ángulo, rechazo de órdenes fuera de la franja del cuatro barras, corte por atasco o encoder sin señal, y homing con finales de carrera al encender.

<p align="center">
<img src="https://drive.google.com/uc?export=view&id=1Pmtg32OTgUQuJpdQtyYaLDIy7fxduBeP" width="800">
  <br>
  <b>Fig. 7.</b> J1 en el brazo montado: ángulo pedido (punteado, ±20°) y medido (rojo). Fuente: datos de la prueba 12.
</p>



| Ensayo | Resultado |
| :--- | :--- |
| J1, escalones de ±20° | Llega en 1,71–1,77 s, sin sobrepico, error final de 0,27–0,30° |
| J1 con un limón en la pinza | Misma respuesta: con la reducción total, la carga casi no se nota |
| J1 frenada a mano | El PI recupera la velocidad en ≈ 0,8 s |
| J2 + J3 dentro de la franja | Se mueven juntas; las órdenes peligrosas se rechazan |
| Repetibilidad del brazo | 0,06° a 0,2° |
| Posición de la punta del brazo | ≈ 1 cm de error medio (recalibrado con video, 11/11) |

<!-- celda -->

---
## **7. Visión artificial**

<!-- celda -->

El sistema de visión está documentado en la Entrega 8. En resumen: YOLO26n detecta los limones en la imagen izquierda y la visión estéreo (disparidad SGBM) da su distancia; todo corre en la Raspberry Pi 5. El detector supera el requisito B4 en el conjunto de prueba: P = 0,894 y R = 0,832. En el robot detectó los 3 limones en 20 de 20 imágenes, sin falsos positivos.

Después de la Entrega 8, el detector se reentrenó con limones amarillos y 50 fotos propias: sobre 20 fotos propias da P = 0,929 y R = 0,922. Las dos cámaras quedaron sincronizadas por software (el desfase entre la imagen izquierda y la derecha bajó de 41 ms a 0,03 ms) y la profundidad útil se amplió a 0,40–1,15 m.

Calibración cámara–brazo (12/11). Para llevar la posición del limón del sistema de la cámara al del brazo, se llevó un limón en la pinza a varios puntos conocidos y se comparó lo que medía la cámara con lo que daba la cinemática. Con eso, el 13/11 el brazo hizo su primer agarre guiado por la visión. Un primer ajuste fino redujo el error lateral de ±2,4 cm a ±1,6 cm.

Ajuste fino del agarre (03/12). Cada vez que el brazo o el soporte de las cámaras cambia, el ajuste se rehace: el operador centra la pinza sobre un limón real con el joystick de la app, y se guardan los ángulos del brazo y lo que mide la visión de ese limón. Con 9 puntos (45 a 62 cm de J1 y 38 a 50 cm del piso), la corrección quedó constante: 2,1 cm hacia atrás, 2,0 cm a la izquierda y 4,1 cm hacia arriba, con un error típico de ±2,4 cm en profundidad, ±0,7 cm lateral y ±0,9 cm en altura. Todo cumple el requisito B5 (≤ 35 mm) y entra en la pinza, que abre 7 cm.

| Ajuste fino | Puntos | Error típico lateral | Error típico en altura | Error típico en profundidad |
| :---: | :---: | :---: | :---: | :---: |
| 19/11 | — | ±1,6 cm | — | — |
| 03/12 | 9 | ±0,7 cm | ±0,9 cm | ±2,4 cm |

Marcas ArUco. La misma cámara reconoce el banderín ArUco y mide su distancia y su ángulo con ≈ 3 cm de error a 1–2 m. Se usa en la simulación para encontrar el árbol sin brújula ni GPS. En el robot real se usó también para medir la pose de la pinza: una marca pegada a su costado se vio en 24 poses del brazo y confirmó que la pinza queda horizontal (±2°) y que la altura del modelo es correcta (4 mm).

<p align="center">
  <img src="https://drive.google.com/uc?export=view&id=1qDTOLa_P09dWMLSnZ-TmSqhGulJkbPZJ" width="400">
  <br>
  <b>Fig. 8.</b> El limonero de prueba con una marca ArUco en la maceta.
</p>


<!-- celda -->

---
## **8. Base móvil y navegación**

<!-- celda -->

La base es de tracción diferencial, controlada por el ESP32-S3, y se puede manejar desde el celular con la app Arturito, que envía las órdenes por ROS 2 a través de un puente en la Raspberry Pi. Las protecciones corren en el propio ESP32, así que actúan aunque falle el programa de navegación.
<p align="center">
  <img src="https://drive.google.com/uc?export=view&id=1grnCX4Pqna2VqXrWccmtP1bFaSvsvnk8" width="800">
  <br>
  <b>Fig. 9.</b> Sensores de seguridad de la base, vista de arriba.
</p>


| Ensayo de seguridad (prueba 25) | Resultado |
| :--- | :--- |
| Frenado contra una caja a 0,10 y 0,20 m/s | Frena a 20 cm |
| Paragolpes, seta e inclinación mayor a 25° | Detienen el robot |
| Batería debajo de 10,5 V durante 3 s, o debajo de 9,9 V | El puente corta la tarea |
| Datos viejos de un ESP32 (enlace USB caído) | El puente corta la tarea; a los 3 s el buzzer avisa |

<p align="center">
  <img src="https://drive.google.com/uc?export=view&id=1I9qQGgpSJLXmh024ahhvEfNzde3BczV3" width="400">
  <br>
  <b>Fig. 10.</b>  El robot frenó solo frente a la caja (vista de arriba).
</p>


<!-- celda -->

#### Dónde estacionar

Una simulación con las medidas reales del brazo, la cámara y el arbolito (prueba 26) mostró que conviene parar con el árbol a 70 cm a la izquierda del brazo. El porcentaje de limones al alcance crece con el número de paradas: 31 % con una, 61 % con dos, 92 % con tres y 100 % con cuatro. Un error de 5 cm al estacionar casi no cambia el resultado, y la marca ArUco se ubica con ≈ 3 cm de error, dentro de esa tolerancia.
<p align="center">
  <img src="https://drive.google.com/uc?export=view&id=1i2a_uou7aqVyjswqAIlzQ8HxMURra68u" width="400">
  <br>
  <b>Fig. 11.</b> Porcentaje de limones al alcance según el número de paradas. Fuente: simulación de la prueba 26
</p>


En el robot, la parada se define por el limón: la base se reubica hasta dejar cada limón a 55 cm de J1 (zona de 53 a 58 cm), que es donde se hizo el ajuste fino del agarre.

#### Ubicarse junto al árbol con el lidar

El lidar TFmini-S va en el costado izquierdo de la base, a 14 cm del suelo, mirando la maceta. Su lectura es la distancia a la maceta, ≈ 27,3 cm menos que la distancia de J1 al eje del árbol.

- Las tres tareas de cosecha arrancan solo si el lidar lee entre 20 y 60 cm: con más, lo que ve puede no ser la maceta; con menos, la esquina delantera la puede rozar al girar.
- Antes de escanear, la base se corre sola hasta dejar la lectura entre 32 y 34 cm (hasta 2 reintentos). Si no lo logra, escanea igual.

Con esto el robot no necesita buscar el árbol: el operador lo deja al lado de la primera maceta y el lidar corrige la distancia en cada parada.

#### Navegación con banderín (simulación)

El plan con el banderín ArUco está programado y probado en la simulación de Gazebo, con la cinemática inversa del paquete `brazo_ik`:

1. El robot gira en el lugar hasta ver el banderín ArUco.
2. Calcula dónde está el árbol a partir de la posición conocida del árbol respecto del banderín.
3. Va a la parada 1 y cosecha.
4. Rodea el árbol en sentido antihorario (paradas 2, 3 y 4) por odometría y cosecha en cada una.

En el robot real se reemplazó por el lidar, que da la distancia a la maceta en cada parada sin depender de que la cámara vea el banderín.

<p align="center">
  <img src="https://drive.google.com/uc?export=view&id=1Kd1Hg5tvnSEhBi5UYfzy8KyNGw1BiWoW" width="800">
  <br>
  <b>Fig. 12.</b> Plan con un solo banderín, vista de arriba (simulación).
</p>


<!-- celda -->

---
## **9. Integración y misión**

<!-- celda -->

La Raspberry Pi 5 corre la visión y la misión en ROS 2 Jazzy y envía las órdenes a las dos ESP32 por micro-ROS. Desde el 20/11, la cosecha se maneja con la app Arturito en el celular, que se conecta a un puente (un servidor FastAPI en la Pi). El puente corre las tareas de cosecha y habla con los ESP32 por ROS 2; la app solo elige la tarea, muestra la cámara y el estado, y mantiene el mando vivo: si la app deja de responder 3 s, el puente frena el robot. Por eso el celular va en la misma red Wi-Fi que la Pi (por Internet, la demora cortaba el mando).

| Modo de la app | Para qué |
| :--- | :--- |
| Manual | Base, brazo y pinza con joysticks; homing del brazo; "Brazo al reposo" para destrabarlo |
| Recolector estático | Cosechar desde una parada junto al árbol |
| Rodear árbol | Cosechar en 4 paradas alrededor del árbol |
| Hilera | Cosechar una hilera de 1, 2 o 3 árboles |

Antes de cualquier tarea: homing del brazo, base armada, visión con profundidad y el robot con el lidar mirando la maceta (sección 8).

#### Tarea 1: Recolector estático

Es la tarea básica: el robot cosecha todo lo que ve desde el costado del árbol donde lo dejó el operador.

1. Se corre con el lidar hasta quedar a 32–34 cm de la maceta.
2. Escanea con la base quieta durante al menos 8 s (≈ 20 imágenes). Se queda con los limones que tienen profundidad en el 60 % de las imágenes y guarda sus posiciones en el marco de la odometría, para que sigan valiendo después de mover la base.
3. Para cada limón, primero los que ya están en la zona de agarre y después el más cercano:
   - Se reubica, si hace falta, para dejar el punto de agarre a 55 cm de J1 (con giros y tramos rectos cortos; la marcha atrás es corta y lenta porque atrás no hay sensores).
   - Lo mide otra vez desde ahí. Si no lo ve (se cayó o quedó tapado), lo saltea. Si quedó fuera de la zona, se reubica hasta 2 veces más.
   - Lo agarra y lo deja en la canasta (ver "Cosecha de un limón" más abajo).
   - Verifica: si el limón sigue en el árbol, lo intenta una vez más y después sigue con otro.
4. Al terminar, lleva el brazo al reposo y vuelve al punto de partida.

#### Tarea 2: Rodear árbol

Según la simulación de alcance (prueba 26), desde un solo lado se alcanza ≈ 31 % del arbolito y con 4 paradas cada 90° alrededor, el 100 %. En la app se eligen de 1 a 4 paradas; en esta tarea el robot va de una parada a la siguiente en arco alrededor del árbol (radio constante, menos giros en el lugar) y en cada parada:

1. Corrige la distancia a la maceta con el lidar.
2. Escanea 8 s.
3. Cosecha como el Recolector, pero solo los limones que están en la zona segura: entre 45 y 62 cm de J1, entre 8° y 51° hacia adelante de J1 y entre 32,6 y 56,2 cm del piso, que es la zona donde se hizo el ajuste fino. Saltea los que están a más de 85 cm de J1 y los que quedan del otro lado del tronco (la pinza no lo puede atravesar).
4. Si encuentra un obstáculo a menos de 35 cm al frente, espera 5 s; si sigue, lo esquiva.

Después de la cuarta parada vuelve al punto de partida.

#### Tarea 3: Hilera

Es la tarea más parecida al trabajo en un huerto: el robot recorre una hilera de 1, 2 o 3 limoneros con los troncos separados 80 cm, con los árboles a su izquierda. Arranca con el lidar frente al medio de la primera maceta y en cada árbol:

1. Corrige la distancia con el lidar y escanea dos veces: la segunda, 20 cm más adelante, porque desde un solo punto las hojas tapaban limones. Un mismo limón visto en los dos escaneos (a menos de 6 cm) cuenta una vez.
2. Cosecha como en Rodear árbol, con la misma zona segura, y solo los limones que están a menos de 30 cm del tronco a lo largo de la hilera (los demás son del árbol vecino).
3. Va al árbol siguiente por la línea de la hilera, que fija con la posición del primer árbol medida con el lidar. Para 20 cm antes, avanza de a 5 cm hasta que el lidar ve la maceta y se pone frente a su centro. Si la pierde al corregir, retrocede 15 cm y la busca otra vez.

Al terminar el último árbol vuelve al inicio por la derecha de la hilera (necesita ≈ 1,4 m libres de ese lado).

| | Recolector estático | Rodear árbol | Hilera |
| :--- | :---: | :---: | :---: |
| Árboles | 1 | 1 | 1 a 3 |
| Paradas por árbol | 1 (con reubicaciones) | 1 a 4, cada 90° | 1, con dos escaneos |
| Lidar | Al empezar | En cada parada | En cada árbol, con búsqueda de la maceta |
| Limones que cosecha | Todos los detectados de forma estable | Los de la zona segura | Los de la zona segura y de su árbol |
| Vuelta al inicio | Desandando el camino | Desde la última parada | Por la derecha de la hilera |
| Probado en el robot | 3 de 3 (23/11) | 3 de 3 (1/12) | 2 de 2 en el árbol 1 (2/12) |

#### Máquina de estados de la simulación

En la simulación de Gazebo, la misión con el banderín (sección 8) es una máquina de estados del paquete de ROS 2 `mision`:

| Estado | Qué hace | Pasa a |
| :--- | :--- | :--- |
| `HOMING` | El brazo busca sus finales de carrera y fija el cero | `BUSCAR` |
| `BUSCAR` | La base gira en el lugar hasta ver el banderín | `IR_A_PARADA` |
| `IR_A_PARADA` | Calcula la parada y va hasta ella | `DETECTAR` |
| `DETECTAR` | YOLO + estéreo: limones al alcance | `COSECHAR`, o `RODEAR` si no hay |
| `COSECHAR` | Agarra, desprende y deposita un limón | `DETECTAR` |
| `RODEAR` | Va a la parada siguiente (90° alrededor del árbol) | `DETECTAR`, o `FIN` tras la parada 4 |
| `PARADA_EMERGENCIA` | Seta, paragolpes, obstáculo o vuelco | — |

Las tres tareas del robot real siguen los mismos pasos (escanear, agarrar, depositar, pasar a la parada siguiente), pero están programadas en el puente y usan el modelo de la punta recalibrado en el robot. La máquina de estados de la simulación no está integrada con el puente ni con el brazo real.

#### Cosecha de un limón

La cámara mide dónde está el limón → J1 gira y el brazo va frente al limón, con la pinza abierta y horizontal → entra de frente en pasos de 2,5 cm → espera a que las tres articulaciones estén firmes y cierra la pinza → tira 2 cm y la muñeca gira → J1 arrastra la rama y el brazo sale → se pliega y gira hasta la canasta → suelta el limón.

El 18/11 un ciclo tardaba ≈ 34 s; con el brazo reimpreso y los movimientos a media velocidad (para no golpear el árbol con el limón en la pinza) tardó 49 s el 30/11 y ≈ 58 s el 1/12. Entre el 1/12 y el 2/12 se probó entrar desde abajo (la pinza sube vertical hasta el limón para esquivar las ramas de arriba), pero con limones a menos de 55 cm de J1 no había lugar para hacerlo y se volvió a la entrada de frente.

Para que la tarea no se corte:
- Un movimiento que el firmware corta porque el encoder no avanza ("sin cuentas") se repite desde donde quedó, hasta 3 veces.
- Si falla un agarre, el brazo vuelve solo a la canasta (si tiene algo) o al reposo.
- El puente corta el brazo si J1 aprieta su final de carrera con el encoder a más de 6°, fuera del homing y del joystick (señal de que la correa saltó).
- Criterio: es mejor saltear un limón que intentar un agarre dudoso.

<p align="center">
  <img src="https://drive.google.com/uc?export=view&id=1WjBSgnkV7vlQwe2r6V6z-dsZfu6cfvUB" width="800">
  <br>
  <b>Fig. 13.</b> Pasos de la cosecha de un limón.
</p>

<!-- celda -->

---
## **10. Resultados**

<!-- celda -->

#### Ensayos de integración

| Fecha | Ensayo | Resultado |
| :---: | :--- | :--- |
| 13/11 | Primer agarre automático guiado por la visión | Logrado |
| 13/11 | Primera recolección autónoma completa con marcas en la maceta | Logrado, en 95 s |
| 18/11 | Primera cosecha de varios limones, con canasta | 2 de 3 limones, ≈ 34 s cada uno; el tercero estaba en el borde de la imagen y el brazo se recuperó solo. Soltar en la canasta y volver tarda menos de 30 s |
| 19/11 | Ajuste fino del centrado | Error lateral de ±2,4 cm → ±1,6 cm |
| 23/11 | Recolector estático que se reubica | 3 de 3; además, 4 tareas de 1 limón seguidas, todas en la canasta |
| 25/11 | Recolector estático con 3 limones | 2 de 3: J1 se trabó en la canasta con la batería a 10,8 V |
| 26/11 | Recolector estático con el lidar | 2 de 4, los dos al segundo intento; 2 no se vieron al medir. Ese día la pinza se enganchó en ramas y saltó la correa de J1; más tarde el brazo se rompió |
| 30/11 | Rodear árbol con el brazo reimpreso | 4 paradas, 2 limones en la canasta y vuelta al inicio; salteó 2 limones bajos, fuera de alcance |
| 01/12 | Rodear árbol | 3 de 3 en 4 paradas, sin cortes del brazo (2 al segundo intento: una rama frenó la pinza y un limón se cayó) |
| 01/12 | Recolector estático completo | Funcionó con todo lo nuevo |
| 02/12 | Recolector estático con el ajuste fino nuevo | 1 de 1 |
| 02/12 | Hilera | 2 de 2 en el árbol 1 (con los dos escaneos por árbol) |
| 03/12 | Hilera y Recolector estático con el ajuste fino de 9 puntos | Funcionaron (sin contar intentos) |

Los limones del centro de la imagen se cosechan mejor que los del borde: en el borde izquierdo está la zona ciega del estéreo y el error de calibración crece lejos del centro. Por eso el robot se reubica hasta dejar cada limón a 55 cm de J1, en la zona donde se hizo el ajuste fino.

Las fallas que quedan son del agarre (limones empujados o que se caen, ramas que frenan la pinza), de la visión (hojas delante del limón que le ganan a la profundidad), de la mecánica (la correa de J1) y del software y la electrónica (cortes de la sesión micro-ROS de la base, cuelgues del puente y de la visión en la Pi).



<!-- celda -->

```python
# @title Registro de intentos de cosecha y métricas
import pandas as pd
from IPython.display import display, HTML

# Una fila por limón intentado. Para sumar ensayos nuevos, agregar filas a la lista.
#   exito: True si el limón terminó en la canasta
#   tiempo_s: duración del ciclo de cosecha (None si no se midió; ≈ 34 s según la prueba 20)
#   parada: número de parada, o "—" si el registro no la guarda
#   No se cargan las corridas del 30/11 (2 en la canasta, sin el total de intentos) ni las del 3/12 (sin contar)
#   falla: causa si no se logró
intentos = [
    dict(fecha="18/11", ensayo="Cosecha de 3 limones", parada=1, limon=1, exito=True,  tiempo_s=34,   falla=""),
    dict(fecha="18/11", ensayo="Cosecha de 3 limones", parada=1, limon=2, exito=True,  tiempo_s=34,   falla=""),
    dict(fecha="18/11", ensayo="Cosecha de 3 limones", parada=1, limon=3, exito=False, tiempo_s=None, falla="Limón en el borde de la imagen (el brazo se recuperó solo)"),
    dict(fecha="23/11", ensayo="Recolector estático", parada=1, limon=1, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="23/11", ensayo="Recolector estático", parada=1, limon=2, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="23/11", ensayo="Recolector estático", parada=1, limon=3, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="25/11", ensayo="Recolector estático", parada=1, limon=1, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="25/11", ensayo="Recolector estático", parada=1, limon=2, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="25/11", ensayo="Recolector estático", parada=1, limon=3, exito=False, tiempo_s=None, falla="J1 trabada en la canasta (batería a 10,8 V)"),
    dict(fecha="26/11", ensayo="Recolector con lidar", parada=1, limon=1, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="26/11", ensayo="Recolector con lidar", parada=1, limon=2, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="26/11", ensayo="Recolector con lidar", parada=1, limon=3, exito=False, tiempo_s=None, falla="No se vio al medir"),
    dict(fecha="26/11", ensayo="Recolector con lidar", parada=1, limon=4, exito=False, tiempo_s=None, falla="No se vio al medir"),
    dict(fecha="01/12", ensayo="Rodear árbol", parada="—", limon=1, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="01/12", ensayo="Rodear árbol", parada="—", limon=2, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="01/12", ensayo="Rodear árbol", parada="—", limon=3, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="02/12", ensayo="Recolector estático", parada=1, limon=1, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="02/12", ensayo="Hilera (árbol 1)", parada=1, limon=1, exito=True,  tiempo_s=None, falla=""),
    dict(fecha="02/12", ensayo="Hilera (árbol 1)", parada=1, limon=2, exito=True,  tiempo_s=None, falla=""),
]
df = pd.DataFrame(intentos)

ESTILO = [
    {"selector": "th", "props": "background-color:#f2f2f2; color:#222; font-weight:600; text-align:center;"
                                "padding:6px 12px; border-bottom:1px solid #999;"},
    {"selector": "td", "props": "text-align:center; padding:6px 12px; border-bottom:1px solid #e0e0e0;"},
    {"selector": "caption", "props": "caption-side:top; font-weight:600; padding-bottom:6px; text-align:left;"},
    {"selector": "", "props": "border-collapse:collapse; margin-bottom:14px;"},
]

# Tabla 1: detalle de cada intento
detalle = pd.DataFrame({
    "Fecha": df["fecha"],
    "Ensayo": df["ensayo"],
    "Parada": df["parada"],
    "Limón": df["limon"],
    "Cosechado": df["exito"].map({True: "Sí", False: "No"}),
    "Tiempo [s]": df["tiempo_s"].map(lambda t: "—" if pd.isna(t) else f"{t:.0f}"),
    "Causa de la falla": df["falla"].replace("", "—"),
})
display(detalle.style.hide(axis="index").set_caption("Detalle de los intentos de cosecha").set_table_styles(ESTILO))

# Tabla 2: resumen por ensayo
res = (df.groupby(["fecha", "ensayo"], sort=False)
         .agg(intentos=("exito", "size"), cosechados=("exito", "sum"), tiempo=("tiempo_s", "mean"))
         .reset_index())
resumen = pd.DataFrame({
    "Fecha": res["fecha"],
    "Ensayo": res["ensayo"],
    "Intentos": res["intentos"],
    "Cosechados": res["cosechados"],
    "Tasa de éxito": (100 * res["cosechados"] / res["intentos"]).map(lambda p: f"{p:.0f} %"),
    "Tiempo medio por limón [s]": res["tiempo"].map(lambda t: "—" if pd.isna(t) else f"{t:.0f}"),
})
display(resumen.style.hide(axis="index").set_caption("Resumen por ensayo").set_table_styles(ESTILO))

tm = df["tiempo_s"].mean()
display(HTML(
    f"<p>Total: {int(df['exito'].sum())} de {len(df)} limones cosechados "
    f"({100 * df['exito'].mean():.0f} %); tiempo medio por limón: {'—' if pd.isna(tm) else f'{tm:.0f} s'}.</p>"))
```

<!-- celda -->

---
## **11. Cumplimiento de objetivos**

<!-- celda -->

| Requisito | Criterio | Logrado | ¿Cumple? |
| :--- | :--- | :--- | :---: |
| B4 · Detección | P y R ≥ 0,80 | P = 0,894, R = 0,832 | Sí |
| B5 · Localización | Error ≤ 35 mm | Máximo de 17 mm en 6 puntos medidos en el laboratorio; con el ajuste de 9 puntos, error típico de ±7 mm lateral, ±9 mm en altura y ±24 mm en profundidad | Sí |
| Zona de trabajo | Esfera de Ø 300 mm al alcance (E2) | Alcance de hasta 660 mm; 100 % de los limones con 4 paradas (simulado) | Sí |
| Control de posición | Sin sobrepico, t ≤ 2 s, error ≤ 0,5° (Entrega 6) | J1: 0 %, 1,7 s, 0,3° | Sí |
| Seguridad de la base | Detenerse ante obstáculos | Frena a 20 cm; paragolpes, seta y vuelco | Sí |
| Cosecha autónoma | Detectar, agarrar, desprender y depositar | 3 de 3 en Recolector estático (23/11) y en Rodear árbol (1/12); 2 de 2 en Hilera (2/12) | Sí |
| Navegación | Encontrar el árbol y rodearlo | Rodea el árbol en 4 paradas corrigiendo con el lidar; en la Hilera, probado en el primer árbol (la hilera completa queda por probar). El operador lo deja junto al primer árbol. Con banderín, solo en simulación | Parcial |
| Clasificación por tamaño | Separar por tamaño | No implementada | No |

<!-- celda -->

---
## **12. Limitaciones encontradas**

<!-- celda -->

#### Problemas principales

| Problema | Solución |
| :--- | :--- |
| El cuatro barras con balancín de 40 mm se trababa (no era Grashof) | Balancín alargado a 60 mm (Entrega 7) y a 90 mm (diseño final) |
| El 5840 con sinfín no levantaba el brazo; con resorte oscilaba | Motores 36-555 con engranajes 5:1 |
| El L298N pierde ≈ 2,4 V | IBT-2 en todos los motores |
| La polea de J1 tenía 84 dientes y no 90 (error del 7 %) | Corrección de la cuenta de grados |
| Se rompió el eje de J1 y había juego en los engranajes | Eje nuevo en J1 y engranajes helicoidales dobles en J2 y J3 (10/11) |
| El servo MG996R de la pinza vibraba y no sostenía el limón al tirar de la rama | Servo RDS3218, más fuerte (18/11) |
| La pinza se enganchaba en las ramas al ir a la canasta y la correa de J1 saltaba | El brazo se pliega antes de girar a la canasta; el puente corta el brazo si J1 aprieta su final de carrera fuera del homing |
| El brazo se rompió (26/11) | Biela reimpresa; franja, modelo de la punta y ajuste fino medidos de nuevo (30/11) |
| La entrada desde abajo pasaba de largo y no servía cerca de J1 | Vuelta a la entrada de frente, en pasos de 2,5 cm (02/12) |
| El soporte de las cámaras se corrió y la pinza llegaba corrida | Soporte fijado y ajuste fino rehecho con 9 puntos (03/12) |
| Desde una parada, las hojas tapaban limones | Dos escaneos por árbol en la Hilera |
| La sesión micro-ROS de la base se corta cuando se mueve el brazo; el puente y la visión se cuelgan a veces | Un vigilante en la Pi relanza los agentes micro-ROS caídos y anota los cortes; causa sin resolver |

#### Lecciones

- Probar cada pieza sola antes de juntarla: cuando algo fallaba al integrar, se sabía dónde buscar.
- Cambiar un solo elemento por vez al buscar una falla.
- Que funcione en vacío no garantiza que funcione con carga: el 5840 se veía bien en el banco y no sirvió en el brazo.
- Las protecciones van en el microcontrolador, para que actúen aunque falle el programa de alto nivel.
- Cualquier cambio en la mecánica (una pieza reimpresa, el soporte de las cámaras) obliga a rehacer la calibración del agarre: conviene que rehacerla sea rápido (con la app, 9 puntos en una mañana).
- Es mejor saltear un limón dudoso que arriesgar el brazo o cortar la tarea.

#### Limitaciones

| Limitación | Efecto |
| :--- | :--- |
| Cámaras NoIR sin filtro infrarrojo | Al sol los colores se corren y el detector podría fallar (todavía sin probar afuera) |
| Escaneo con la base quieta | 8 s por parada, más el tiempo de reubicarse |
| Limones en el borde de la imagen | Se cosechan peor; por eso el robot se reubica |
| Una hoja delante del limón | La profundidad mide la hoja y el agarre queda corto |
| Alcance angosto (45 a 62 cm de J1) | La base se reubica seguido; limones fuera de la zona segura se saltean |
| Moverse entre paradas por odometría | El error se acumula; el lidar lo corrige en cada parada, pero solo en distancia a la maceta |
| El robot no busca el primer árbol | El operador lo deja junto a la primera maceta |
| Una sola clase (`limon`) | No distingue maduro de verde |
| Sin sensor de fuerza en la pinza | La fuerza de cierre se fija por posición del servo |
| J2 sin modelo identificado con carga | Las ganancias se ajustaron probando |
| El brazo no se autobloquea | Sin corriente, baja hasta su tope |
| GPS solo como registro | No se usa para navegar |

<!-- celda -->

---
## **13. Videos**

<!-- celda -->


Cosecha autónoma con la app (Recolector estático, Rodear árbol e Hilera), lista de reproducción:

[![Cosecha autónoma](https://img.youtube.com/vi/VIDEO_ID/hqdefault.jpg)](https://www.youtube.com/playlist?list=LISTA_ID)

Sistema de visión (Entrega 8):

[![Visión](https://img.youtube.com/vi/bvTBD7E0DD0/hqdefault.jpg)](https://youtu.be/bvTBD7E0DD0)

Simulación en Gazebo (Entrega 7): el robot completo en una hilera virtual de limoneros, con la misma cinemática inversa y la misma lógica de misión que el robot real.

[![Gazebo](https://img.youtube.com/vi/1bYreQDusFI/hqdefault.jpg)](https://youtu.be/1bYreQDusFI)

Otros videos del proyecto, en orden de entrega:

| Entrega | Video |
| :---: | :--- |
| 5 | [Rampa sin carga, motor base](https://youtu.be/OZjjWf5ewQA) |
| 5 | [Rampa con carga, motor base](https://youtu.be/ROGtw1KI-i8) |
| 5 | [Resultados de la prueba en lazo abierto](https://youtu.be/p8SSlHjaULA) |
| 6 | [Lazo cerrado de J1 (base)](https://youtu.be/VCHOl4hgZ3g) |
| 6 | [Lazo cerrado de J3 (codo, motor anterior)](https://youtu.be/rtzFyMSvHHg) |
| 7 | [Lista de reproducción de lazo abierto](https://www.youtube.com/playlist?list=PLWtzqMv9awVo) |
| 7 | [Lista de reproducción de lazo cerrado](https://www.youtube.com/playlist?list=PLQCLakFxinI0) |
| 7 | [Simulación en Gazebo](https://youtu.be/1bYreQDusFI) |
| 8 | [Demo del sistema de visión](https://youtu.be/bvTBD7E0DD0) |
| 9 | [Lista de reproducción de la cosecha autónoma](https://www.youtube.com/playlist?list=LISTA_ID) |


<!-- celda -->

---
## **14. Referencias**

<!-- celda -->

[1] D. Font, T. Pallejà, M. Tresanchez, D. Runcan, J. Moreno, D. Martínez, M. Teixidó y J. Palacín, "A Proposal for Automatic Fruit Harvesting by Combining a Low Cost Stereovision Camera and a Robotic Arm", *Sensors*, vol. 14, n.º 7, pp. 11557–11579, 2014. DOI: [10.3390/s140711557](https://doi.org/10.3390/s140711557).

[2] C. Han, J. Lv, C. Dong, J. Li, Y. Luo, W. Wu y M. A. Abdeen, "Classification, Advanced Technologies, and Typical Applications of End-Effector for Fruit and Vegetable Picking Robots", *Agriculture*, vol. 14, art. 1310, 2024. DOI: [10.3390/agriculture14081310](https://doi.org/10.3390/agriculture14081310).

[3] M. Ghonimy y N. F. Abdel-Baky, "Robotic Fruit Harvesting Systems: Integration of Perception, Manipulation, and Detachment for Autonomous Harvesting", *Agronomy*, vol. 16, art. 1127, 2026. DOI: [10.3390/agronomy16121127](https://doi.org/10.3390/agronomy16121127).

[4] T. Nguyen, H. Nguyen, T. Ngo *et al.*, "Design and implementation of a field robot using a parallelogram mechanism", *Science Progress*, vol. 107, n.º 4, 2024. DOI: [10.1177/00368504241291124](https://doi.org/10.1177/00368504241291124).

[5] D. Schütz y J. H. Hepworth, "uArm Swift simulation and control", *MATEC Web of Conferences*, vol. 406, art. 04014, 2024. DOI: [10.1051/matecconf/202440604014](https://doi.org/10.1051/matecconf/202440604014).

[6] Y. Tao, F. Chen y H. Xiong, "Kinematics and Workspace of a 4-DOF Hybrid Palletizing Robot", *Advances in Mechanical Engineering*, vol. 6, art. 125973, 2014. DOI: [10.1155/2014/125973](https://doi.org/10.1155/2014/125973).

[7] A. Wang, X. Tang, Y. Zeng, L. Zou, F. Bai y C. Chen, "Carbon Fiber-Reinforced PLA Composite for Fused Deposition Modeling 3D Printing", *Polymers*, vol. 16, n.º 15, art. 2135, 2024. DOI: [10.3390/polym16152135](https://doi.org/10.3390/polym16152135).

[8] D. Lee y G.-Y. Wu, "Parameters Affecting the Mechanical Properties of Three-Dimensional (3D) Printed Carbon Fiber-Reinforced Polylactide Composites", *Polymers*, vol. 12, n.º 11, art. 2456, 2020. DOI: [10.3390/polym12112456](https://doi.org/10.3390/polym12112456).

[9] Y. Tang, M. Chen, C. Wang, L. Luo, J. Li, G. Lian y X. Zou, "Recognition and Localization Methods for Vision-Based Fruit Picking Robots: A Review", *Frontiers in Plant Science*, vol. 11, art. 510, 2020. DOI: [10.3389/fpls.2020.00510](https://doi.org/10.3389/fpls.2020.00510).

[10] G. Li, X. Huang, J. Ai, Z. Yi y W. Xie, "Lemon-YOLO: An efficient object detection method for lemons in the natural environment", *IET Image Processing*, vol. 15, n.º 9, pp. 1998–2009, 2021. DOI: [10.1049/ipr2.12171](https://doi.org/10.1049/ipr2.12171).

[11] L. Zhang, Q. Hao, Y. Mao, J. Su y J. Cao, "Beyond Trade-Off: An Optimized Binocular Stereo Vision Based Depth Estimation Algorithm for Designing Harvesting Robot in Orchards", *Agriculture*, vol. 13, n.º 6, art. 1117, 2023. DOI: [10.3390/agriculture13061117](https://doi.org/10.3390/agriculture13061117).

[12] A. Barrientos, L. F. Peñín, C. Balaguer y R. Aracil, *Fundamentos de Robótica*, 2.ª ed. Madrid: McGraw-Hill, 2007.

[13] Ultralytics, "Ultralytics YOLO Docs", documentación en línea. Disponible en: [docs.ultralytics.com](https://docs.ultralytics.com).

[14] Infineon Technologies, *BTS7960 High Current PN Half Bridge NovalithIC™*, hoja de datos.

[15] KUKA, "KR 40 PA", ficha técnica del robot de paletizado (4 ejes, carga de 40 kg, alcance de 2091 mm). Disponible en: [kuka.com/kr-40-pa](https://www.kuka.com/en-de/products/robot-systems/industrial-robots/kr-40-pa).

<!-- celda -->

---
### **Carpeta del proyecto**

Toda la documentación del trabajo está en la carpeta del grupo: [TPF R1 Grupo 2](https://drive.google.com/drive/folders/1d2jONLnkB8FMkP2iqF4ia4UeQ2jRpffz). Los cuadernos de cada entrega están enlazados en la sección 2. Además:

| Material | Dónde |
| :--- | :--- |
| Inventario de componentes (R1 brazo, R2 base) | [Componentes para R1 y R2.xlsx](https://docs.google.com/spreadsheets/d/1tvuoa5PfbBU8Nq6WMI5WTMSUcbylCu4B) |
| Modelos CAD del brazo y la pinza | [Entrega 7 / Archivos CAD](https://drive.google.com/drive/folders/1TvuOZCCDWd-Vr7tZ5ERcUHZHdwFS0uEV) |
| Fotos y masas de las piezas impresas | [Entrega 7 / Partes_del_brazo](https://drive.google.com/drive/folders/1S2MCoIUFEIwuljW_yfgIROcmnD8PGRj5) |
| Diagramas (draw.io) | [Entrega 7 / Diagramas](https://drive.google.com/drive/folders/1b5KBncw1IVON0fuuQUKkF9hGZ209MBhq), [Entrega 8 / Diagramas](https://drive.google.com/drive/folders/1rZXSnH9D1TjVFLmku2nJ-R1DjohYaTB1) |
| Evidencias de los ensayos | [Entrega 6 / Evidencias](https://drive.google.com/drive/folders/1xnEYfcM9OzB4QMwncIMo6MDy7kslp1yV), [Entrega 8 / Evidencias](https://drive.google.com/drive/folders/1d_06ZqwxX5tJd5W0p7k9LIcBL1lm7uLg) |
| Fotos de la estación y del trabajo grupal | [Fotos_estacion](https://drive.google.com/drive/folders/1BkFTJVSdi3Jaza0RqodHocV-pUFHl70t), [Fotos_evidencia_trabajo_grupal](https://drive.google.com/drive/folders/1otBZy0NZzsguFPUHSrg9mzYtPLj2VNxX) |
| Detector YOLO entrenado (modelo v2) | [Entrega 8 / arturito_v2](https://drive.google.com/drive/folders/1QHR6vunquuwVmMGPuykyISp97GSuSqBQ) |
| Artículos de referencia | [Entrega 2](https://drive.google.com/drive/folders/1CemW6M9uVlnush-NW-aNxqBAtxLmh8na), [Entrega 3](https://drive.google.com/drive/folders/1OfcjOq33trw2ycm-_GVst6A8BMZkcm4x), [Entrega 4](https://drive.google.com/drive/folders/1ApLka2aV1XTqaK12yKeoFQCKeKmQmdCd) |
| Imágenes de este informe | [Entrega 9 / Imagenes](https://drive.google.com/drive/folders/1g7FdWtfB4WeCGZGDOytXp-PL3Jb_E2Xl) |

