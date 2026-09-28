"""
Junta las detecciones de YOLO con la disparidad estéreo y publica dónde está el limón.

Entra: /yolo/detecciones (sobre /left/image_rect), /disparity y /left/camera_info.
Sale: /limon/posicion (geometry_msgs/PointStamped, metros, marco óptico de la cámara izquierda
rectificada: x a la derecha, y hacia abajo, z hacia adelante), el de mayor confianza entre los
que se pudieron localizar. El punto es la superficie del limón que ve la cámara, no su centro.
Ojo: es el marco RECTIFICADO, no el óptico físico de la cámara (difieren en la rotación R de
camera_info). Tenerlo en cuenta al armar la TF hacia el brazo.
"""

from geometry_msgs.msg import PointStamped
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
        self.clase = self.get_parameter('clase').value
        self.z_min = float(self.get_parameter('z_min').value)
        self.z_max = float(self.get_parameter('z_max').value)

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
        self.get_logger().info('Esperando /yolo/detecciones, /disparity y /left/camera_info')

    def al_recibir_info(self, msg):
        """Guarda la calibración (la matriz P es la de la imagen rectificada)."""
        self.info = msg

    def al_recibir(self, dets, disp_msg):
        """Localiza cada detección y publica la de mayor confianza."""
        if self.info is None or not dets.detections:
            return
        img = disp_msg.image
        disp = np.frombuffer(img.data, dtype=np.float32).reshape(img.height, img.width)
        cx, cy = self.info.p[2], self.info.p[6]

        mejor = None
        for d in dets.detections:
            if not d.results:
                continue
            hip = d.results[0].hypothesis
            if self.clase and hip.class_id != self.clase:
                continue
            caja = (d.bbox.center.position.x, d.bbox.center.position.y,
                    d.bbox.size_x, d.bbox.size_y)
            p = posicion(disp, caja, disp_msg.f, disp_msg.t, cx, cy, self.z_min, self.z_max,
                         disp_msg.min_disparity)
            if p is not None and (mejor is None or hip.score > mejor[0]):
                mejor = (hip.score, hip.class_id, p)
        if mejor is None:
            return

        score, clase, (x, y, z, n) = mejor
        salida = PointStamped()
        salida.header = disp_msg.header
        salida.point.x, salida.point.y, salida.point.z = x, y, z
        self.pub.publish(salida)
        self.get_logger().info(
            f'{clase} ({score:.2f}): x={x:+.3f} y={y:+.3f} z={z:.3f} m ({n} px)',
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
