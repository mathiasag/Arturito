# Inventario de componentes (resumen de "Componentes para R1 y R2.xlsx")

Fuente: planilla del grupo (misma en `TPF R1/` y `TPF R2/`). **27/11/2026: la planilla se reescribió con todos los
componentes del proyecto** (columnas Uso y Estado; 49 filas). La tabla de abajo es la lista de compras original.

| Tipo | Artículo | Descripción | Precio | Cant. |
|---|---|---|---|---|
| Motor | Motor de reducción planetaria DC 895 de 42 mm con codificador | motor 53 rpm , 12 v , d8 25 mm para las ruedas del robot movil | US $46.40 | x2 |
| Otros | Soporte de Reductor de Engranajes | 5840 bracket | US $7.93 | x3 |
| Otros | 10 piezas de rodamientos de bolas con brida | 4x13x5 mm, 10PCS, Metal Shield (ZZ) | US $ 41.55 | x2 |
| Motor | Motor de reducción planetaria DC 895 de 42 mm con codificador | motor 2700 rpm , 12 v , d8 25 mm motor para la base del brazo | US $35.81 | x1 |

| Otros | Polea de distribución | 18Teeth, Belt Width 6mm, Bore 8mm | US $3.45 | x2 |
| Driver | XRY doble BTS7960 43A H-bridge módulo controlador de Motor | Driver para las ruedas y para la base giratoria del brazo | US $5.29 | x3 |
| Controlador | Raspberry pi 5 |  |  | x1 |
| Sensores | camara | para la vision estereoscopica y la deteccion de la fruta |  | x1 |
| Motor |  | Motores para 2 articulaciones del brazo |  | x2 |
| Otros | Rodamientos ABEC-9 | China Mainland, 51105, 2 PCS | US $7.16 | x1 |


> **Confirmado (28/09/2026):** los 2 motores de tracción son los DC 895 planetarios de 53 rpm de la fila 1: modelo 42GM-895H, reductora 189:1,
> encoder Hall de 11 PPR (5-24 V, salida con pull-up de 10 kΩ a Vcc). Capturas de la hoja en `docs/fotos/motor_traccion/`.

> **Corrección (27/09/2026):** el motor DC 895 de 2700 rpm se compró por error. El motor que se usa en la base del brazo es el **36GP-555 de 160 rpm** (el caracterizado en la R1 E5).

> **Agregado (29/09/2026):** batería YONGZHI 10S2P (18650) 36 V 4400 mAh 158 Wh, XT60 (`docs/fotos/bateria 1/`), y 2 ruedas
> inflables de 150 mm × 45 mm, 650 g, acople de 8 mm (`docs/fotos/rueda/`).

> **Agregado (05/10/2026):** LiPo Zeee 3S1P 11,1 V 8000 mAh 88,8 Wh 100C, Deans (T) (09/10: cambiado por XT60), balanceo JST-XH, 138 × 47 × 36 mm,
> 493 g, para la lógica (`docs/fotos/bateria 2/`); voltímetro LED de 2 hilos 4,5-30 V (`docs/fotos/Medidor de Voltaje/`);
> microinterruptores V-152-1C25 con rodillo, SPDT (1 NA + 1 NC), para bumpers y finales de carrera (`docs/fotos/bumpers/`);
> 2 motores 36-555 de 58 rpm (139:1) para J2 y J3 (`docs/fotos/motor_j2/`).

> **Agregado (08/10/2026):** power bank Xiaomi PB2020MI 20000 mAh, 22,5 W, 5 V 3 A, cable USB-C incorporado, para la Pi 5
> (`docs/fotos/bateria 3/`); térmica CHINT NXB-63 C10 (`docs/fotos/llaves/llave.jpeg`; 10/10: sale, la reemplaza el selector WEG con 2 bloques NA BC10).
> **Agregado (10/10/2026):** selector WEG con 2 bloques BC10 NA 3-4 (`docs/fotos/llaves/selector.jpeg`) y seta AdvanCon con
> 2 bloques NC SIB2-BE102 (`docs/fotos/llaves/hongo.jpeg`); fusible de auto de 20 A.

> **Agregado (18/12/2026):** luz piloto LED ámbar 12 V tipo ojo de buey (Ø 19 mm, aro 30 mm), en el panel trasero junto al
> selector (`docs/fotos/luz piloto/`); limones pequeños impresos en 3D, 42,6 × 52,2 mm (`docs/fotos/limones_pequenhos/`);
> los grandes de siempre miden 50,9 × 70,9 mm (`docs/fotos/limones_grandes/`).

> **Agregado (25/11/2026):** Benewake TFmini-S UART, sensor de distancia de un punto, fotos en
> `docs/fotos/TFmini-S lidar/`. Cableado confirmado: TX verde → WROOM GPIO 13, rojo → 5 V, negro → GND;
> RX blanco aislado. Montaje lateral izquierdo sobre el bumper; posición exacta MEDIR. Firmware y app preparados,
> carga y medición real pendientes.
