#!/usr/bin/env python3
"""
Bridges f1tenth_gym_ros topics (/scan, /ego_racecar/odom, /drive)
with AutoDRIVE F1TENTH topics (/autodrive/f1tenth_1/lidar,
/autodrive/f1tenth_1/throttle_command, /autodrive/f1tenth_1/steering_command)
and broadcasts TF odom -> f1tenth_1.
"""
import csv
import math
import os
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry, Path
from std_msgs.msg import Float32
from ackermann_msgs.msg import AckermannDriveStamped
from geometry_msgs.msg import TransformStamped, PoseStamped
from tf2_ros import TransformBroadcaster


class AutoDriveGymBridge(Node):
    def __init__(self):
        super().__init__('autodrive_gym_bridge')
        self.declare_parameter('max_speed_mps', 5.0)
        self.declare_parameter('max_steer_rad', 0.5236)
        self.declare_parameter('smoothed_csv', '/mnt/e/MyFiles/Downloads/leon/Project_Track3_F1Tenth/waypoints/smoothed_path.csv')
        self.max_speed = float(self.get_parameter('max_speed_mps').value)
        self.max_steer = float(self.get_parameter('max_steer_rad').value)

        self.lidar_pub = self.create_publisher(LaserScan, '/autodrive/f1tenth_1/lidar', 10)
        self.drive_pub = self.create_publisher(AckermannDriveStamped, '/drive', 10)
        self.tf_br = TransformBroadcaster(self)

        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.path_pub = self.create_publisher(Path, '/smoothed_path', latched)
        self._publish_csv_path(self.get_parameter('smoothed_csv').value)

        self.throttle_cmd = 0.0
        self.steer_cmd = 0.0

        self.create_subscription(LaserScan, '/scan', self.scan_cb, 10)
        self.create_subscription(Odometry, '/ego_racecar/odom', self.odom_cb, 10)
        self.create_subscription(Float32, '/autodrive/f1tenth_1/throttle_command', self.throttle_cb, 10)
        self.create_subscription(Float32, '/autodrive/f1tenth_1/steering_command', self.steer_cb, 10)

        self.create_timer(0.02, self.publish_drive)

    def _publish_csv_path(self, csv_path: str):
        if not csv_path or not os.path.exists(csv_path):
            return
        p = Path()
        p.header.frame_id = 'map'
        p.header.stamp = self.get_clock().now().to_msg()
        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ps = PoseStamped()
                ps.header.frame_id = 'map'
                ps.pose.position.x = float(row['x'])
                ps.pose.position.y = float(row['y'])
                ps.pose.orientation.w = 1.0
                p.poses.append(ps)
        self.path_pub.publish(p)

    def scan_cb(self, msg: LaserScan):
        msg.header.frame_id = 'f1tenth_1'
        if len(msg.ranges) > 1:
            msg.angle_increment = (msg.angle_max - msg.angle_min) / float(len(msg.ranges) - 1)
        self.lidar_pub.publish(msg)

    def odom_cb(self, msg: Odometry):
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'map'
        t.child_frame_id = 'f1tenth_1'
        t.transform.translation.x = msg.pose.pose.position.x
        t.transform.translation.y = msg.pose.pose.position.y
        t.transform.translation.z = msg.pose.pose.position.z
        t.transform.rotation = msg.pose.pose.orientation
        self.tf_br.sendTransform(t)

    def throttle_cb(self, msg: Float32):
        self.throttle_cmd = max(-1.0, min(1.0, float(msg.data)))

    def steer_cb(self, msg: Float32):
        self.steer_cmd = max(-1.0, min(1.0, float(msg.data)))

    def publish_drive(self):
        d = AckermannDriveStamped()
        d.header.stamp = self.get_clock().now().to_msg()
        d.header.frame_id = 'f1tenth_1'
        d.drive.speed = self.throttle_cmd * self.max_speed
        d.drive.steering_angle = self.steer_cmd * self.max_steer
        self.drive_pub.publish(d)


def main():
    rclpy.init()
    node = AutoDriveGymBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
