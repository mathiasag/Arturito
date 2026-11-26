"""
Junta las detecciones de YOLO con la disparidad estéreo y publica dónde está el limón.

Entra: /yolo/detecciones (sobre /left/image_rect), /disparity y /left/camera_info.
Sale: /limon/posicion (geometry_msgs/PointStamped, metros, marco óptico de la cámara izquierda
rectificada: x a la derecha, y hacia abajo, z hacia adelante), el de mayor confianza entre los
que se pudieron localizar. El punto es la superficie del limón que ve la cámara, no su centro.
También /limon/todos (geometry_msgs/PoseArray, mismo marco y stamp): TODOS los que se pudieron
localizar en esa imagen, de mayor a menor confianza (solo position; orientation sin usar). Para
elegir entre varios limones (punta.py de pruebas-esp32, cosechar).
Ojo: es el marco RECTIFICADO, no el óptico físico de la cámara (difieren en la rotación R de
camera_info). Tenerlo en cuenta al armar la TF hacia el brazo.
"""

from geometry_msgs.msg import Point, PointStamped, Pose, PoseArray
from message_filters import Subscriber, TimeSynchronizer
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import CameraInfo
from stereo_msgs.msg import DisparityImage
from vision_msgs.msg import Detection2DArray

from yolo_ros.localizar import posicion


class LocalizadorNode(Node):
    """Publica /limon/posicion cuando hay una detección con disparidad válida."""

    def __init__(self):
        super().__init__('localizador_node')
        self.declare_parameter('clase', '')  # vacío = cualquier clase
        self.declare_parameter('z_min', 0.15)
        self.declare_parameter('z_max', 2.0)
        # 26/11: diámetro del limón [m] para descartar profundidades que no coinciden con su tamaño (0 = sin chequeo).
        # Apagado: con 5,26 cm (limón de utilería del 22/11) descartaba también limones bien medidos (MEDIR el de la demo)
        self.declare_parameter('diametro', 0.0)
        self.clase = self.get_parameter('clase').value
        self.z_min = float(self.get_parameter('z_min').value)
        self.z_max = float(self.get_parameter('z_max').value)
        self.diametro = float(self.get_parameter('diametro').value) or None

        self.info = None
        self.create_subscription(CameraInfo, '/left/camera_info', self.al_recibir_info, 10)
        # Detecciones y disparidad salen de la misma imagen izquierda: mismo stamp. Emparejar
        # solo stamps iguales (con tolerancia se podía mezclar una caja con la disparidad de
        # otra imagen)
        sync = TimeSynchronizer(
            [Subscriber(self, Detection2DArray, '/yolo/detecciones'),
             Subscriber(self, DisparityImage, '/disparity')],
            queue_size=20)
        sync.registerCallback(self.al_recibir)
        self.pub = self.create_publisher(PointStamped, '/limon/posicion', 10)
        self.pub_todos = self.create_publisher(PoseArray, '/limon/todos', 10)
        self.get_logger().info('Esperando /yolo/detecciones, /disparity y /left/camera_info')

    def al_recibir_info(self, msg):
        """Guarda la calibración (la matriz P es la de la imagen rectificada)."""
        self.info = msg

    def al_recibir(self, dets, disp_msg):
        """Localiza cada detección; publica la de mayor confianza y todas."""
        if self.info is None or not dets.detections:
            return
        img = disp_msg.image
        disp = np.frombuffer(img.data, dtype=np.float32).reshape(img.height, img.width)
        cx, cy = self.info.p[2], self.info.p[6]

        todos = []
        for d in dets.detections:
            if not d.results:
                continue
            hip = d.results[0].hypothesis
            if self.clase and hip.class_id != self.clase:
                continue
            caja = (d.bbox.center.position.x, d.bbox.center.position.y,
                    d.bbox.size_x, d.bbox.size_y)
            p = posicion(disp, caja, disp_msg.f, disp_msg.t, cx, cy, self.z_min, self.z_max,
                         disp_msg.min_disparity, self.diametro)
            if p is not None:
                todos.append((hip.score, hip.class_id, p))
        if not todos:
            return
        todos.sort(key=lambda t: t[0], reverse=True)

        arr = PoseArray()
        arr.header = disp_msg.header
        arr.poses = [Pose(position=Point(x=float(p[0]), y=float(p[1]), z=float(p[2]))) for _, _, p in todos]
        self.pub_todos.publish(arr)

        score, clase, (x, y, z, n) = todos[0]
        salida = PointStamped()
        salida.header = disp_msg.header
        salida.point.x, salida.point.y, salida.point.z = x, y, z
        self.pub.publish(salida)
        self.get_logger().info(
            f'{clase} ({score:.2f}): x={x:+.3f} y={y:+.3f} z={z:.3f} m ({n} px); {len(todos)} en total',
            throttle_duration_sec=1.0)


def main(args=None):
    rclpy.init(args=args)
    node = LocalizadorNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C o señal de apagado: salir sin traza
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
