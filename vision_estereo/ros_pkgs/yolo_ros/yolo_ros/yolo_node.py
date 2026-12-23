import time

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile,
    QoSHistoryPolicy,
    QoSReliabilityPolicy,
)
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from ultralytics import YOLO


class YoloNode(Node):

    def __init__(self):
        super().__init__("yolo_node")

        self.bridge = CvBridge()
        self.declare_parameter("modelo", "/home/r2d2/yolo26n.pt")
        self.model = YOLO(self.get_parameter("modelo").value)

        qos = QoSProfile(
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=1,
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
        )

        self.subscription = self.create_subscription(
            Image,
            "/left/camera/image_raw",
            self.image_callback,
            qos,
        )

        self.publisher = self.create_publisher(
            Image,
            "/yolo/left/image_annotated",
            10,
        )

        self.frames = 0
        self.start_time = time.perf_counter()

        self.get_logger().info(
            "YOLO iniciado. Esperando imágenes en /left/camera/image_raw"
        )

    def image_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(
                msg,
                desired_encoding="bgr8",
            )

            result = self.model.predict(
                source=frame,
                imgsz=480,
                conf=0.40,
                device="cpu",
                verbose=False,
            )[0]

            annotated_frame = result.plot()

            output_msg = self.bridge.cv2_to_imgmsg(
                annotated_frame,
                encoding="bgr8",
            )
            output_msg.header = msg.header
            self.publisher.publish(output_msg)

            self.frames += 1
            elapsed = time.perf_counter() - self.start_time

            if elapsed >= 5.0:
                fps = self.frames / elapsed
                detections = (
                    len(result.boxes)
                    if result.boxes is not None
                    else 0
                )

                self.get_logger().info(
                    f"Rendimiento: {fps:.2f} FPS | "
                    f"Detecciones: {detections}"
                )

                self.frames = 0
                self.start_time = time.perf_counter()

        except Exception as error:
            self.get_logger().error(
                f"Error procesando la imagen: {error}"
            )


def main(args=None):
    rclpy.init(args=args)
    node = YoloNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
