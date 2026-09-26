#!/usr/bin/env python3
"""Convierte /disparity (stereo_msgs/DisparityImage) directamente a nube XYZ."""

import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CameraInfo, PointCloud2
from sensor_msgs_py import point_cloud2 as pc2
from std_msgs.msg import Header
from stereo_msgs.msg import DisparityImage

STEP = 2  # decimacion


class DisparityToCloud(Node):
    def __init__(self):
        super().__init__("disparity_to_cloud")
        self.camera_info = None
        self.create_subscription(CameraInfo, "/right/camera_info", self.info_cb, 10)
        self.create_subscription(DisparityImage, "/disparity", self.disp_cb, 10)
        self.pub = self.create_publisher(PointCloud2, "/points2", 10)
        self.get_logger().info("disparity_to_cloud listo, esperando /disparity y /right/camera_info")

    def info_cb(self, msg):
        self.camera_info = msg

    def disp_cb(self, msg):
        if self.camera_info is None:
            return

        img = msg.image
        width, height = img.width, img.height
        disp = np.frombuffer(img.data, dtype=np.float32).reshape(height, width)

        f = msg.f
        T = msg.t
        min_disp = msg.min_disparity

        P = np.array(self.camera_info.p).reshape(3, 4)
        cx, cy, fx = P[0, 2], P[1, 2], P[0, 0]

        points = []
        for v in range(0, height, STEP):
            for u in range(0, width, STEP):
                d = disp[v, u]
                if not np.isfinite(d) or d <= min_disp or d <= 0:
                    continue
                Z = (f * T) / d
                X = (u - cx) * Z / fx
                Y = (v - cy) * Z / fx
                points.append((float(X), float(Y), float(Z)))

        header = Header()
        header.stamp = self.get_clock().now().to_msg()
        header.frame_id = "camera"
        cloud = pc2.create_cloud_xyz32(header, points)
        self.pub.publish(cloud)


def main():
    rclpy.init()
    node = DisparityToCloud()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
