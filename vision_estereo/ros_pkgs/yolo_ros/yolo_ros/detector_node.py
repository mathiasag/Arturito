"""
Detector YOLO que publica las detecciones (vision_msgs) además de la imagen anotada.

Nodo nuevo al lado de yolo_node.py, que queda como estaba. El modelo, la imagen y los umbrales
son parámetros, para cambiar de modelo (por ejemplo, al de limones) sin tocar el código.
Para localizar en 3D hay que darle la imagen rectificada (/left/image_rect), porque la
disparidad se calcula sobre esa.
"""

import time

from cv_bridge import CvBridge
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import QoSHistoryPolicy, QoSProfile, QoSReliabilityPolicy
from sensor_msgs.msg import Image
from ultralytics import YOLO
from vision_msgs.msg import Detection2D, Detection2DArray, ObjectHypothesisWithPose


class DetectorNode(Node):
    """Corre YOLO sobre cada imagen y publica /yolo/detecciones."""

    def __init__(self):
        super().__init__('detector_node')
        self.declare_parameter('modelo', '/home/r2d2/yolo26n.pt')
        self.declare_parameter('imagen', '/left/image_rect')
        self.declare_parameter('imgsz', 480)
        self.declare_parameter('conf', 0.40)
        self.declare_parameter('clases', [''])  # nombres a publicar; vacío = todas
        self.declare_parameter('anotada', True)

        modelo = self.get_parameter('modelo').value
        self.imgsz = int(self.get_parameter('imgsz').value)
        self.conf = float(self.get_parameter('conf').value)
        self.clases = {c for c in self.get_parameter('clases').value if c}
        self.anotada = bool(self.get_parameter('anotada').value)

        self.bridge = CvBridge()
        self.model = YOLO(modelo, task='detect')
        qos = QoSProfile(history=QoSHistoryPolicy.KEEP_LAST, depth=1,
                         reliability=QoSReliabilityPolicy.BEST_EFFORT)
        imagen = self.get_parameter('imagen').value
        self.create_subscription(Image, imagen, self.al_recibir, qos)
        self.pub_det = self.create_publisher(Detection2DArray, '/yolo/detecciones', 10)
        self.pub_img = self.create_publisher(Image, '/yolo/left/image_annotated', 10)
        self.frames = 0
        self.t0 = time.perf_counter()
        filtro = ', '.join(sorted(self.clases)) or 'todas'
        self.get_logger().info(f'Modelo {modelo} | imagen {imagen} | clases: {filtro}')

    def al_recibir(self, msg):
        """Detecta y publica, con el mismo header que la imagen (sirve para sincronizar)."""
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            r = self.model.predict(source=frame, imgsz=self.imgsz, conf=self.conf,
                                   device='cpu', verbose=False)[0]
        except Exception as error:  # noqa: B902 (una imagen mala no debe tirar el nodo)
            self.get_logger().error(f'Error procesando la imagen: {error}')
            return
        if not rclpy.ok():  # llegó el apagado durante la inferencia (~100 ms): no publicar
            return

        salida = Detection2DArray()
        salida.header = msg.header
        for caja, clase, score in zip(r.boxes.xywh.tolist(), r.boxes.cls.tolist(),
                                      r.boxes.conf.tolist()):
            nombre = r.names[int(clase)]
            if self.clases and nombre not in self.clases:
                continue
            d = Detection2D()
            d.header = msg.header
            d.bbox.center.position.x, d.bbox.center.position.y = caja[0], caja[1]
            d.bbox.size_x, d.bbox.size_y = caja[2], caja[3]
            h = ObjectHypothesisWithPose()
            h.hypothesis.class_id = nombre
            h.hypothesis.score = float(score)
            d.results.append(h)
            salida.detections.append(d)
        self.pub_det.publish(salida)

        if self.anotada:
            anotada = self.bridge.cv2_to_imgmsg(r.plot(), encoding='bgr8')
            anotada.header = msg.header
            self.pub_img.publish(anotada)

        self.frames += 1
        dt = time.perf_counter() - self.t0
        if dt >= 5.0:
            self.get_logger().info(
                f'{self.frames / dt:.2f} FPS | detecciones: {len(salida.detections)}')
            self.frames = 0
            self.t0 = time.perf_counter()


def main(args=None):
    rclpy.init(args=args)
    node = DetectorNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C o señal de apagado: salir sin traza
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
