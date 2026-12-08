#!/usr/bin/env python3
"""
Monitors /ego_racecar/odom and /scan on Track3_F1Tenth to count laps,
record exact lap times & best lap, verify 0 collisions, and exit cleanly
after target_laps.
"""
import csv
import math
import sys
import time
from pathlib import Path
import numpy as np
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan


class LapMonitor(Node):
    def __init__(self, target_laps: int, out_csv: Path, start_x: float = -7.65, start_y: float = -0.75):
        super().__init__('track3_lap_monitor')
        self.target_laps = target_laps
        self.out_csv = out_csv
        self.sx = start_x
        self.sy = start_y

        self.in_zone = True
        self.left_zone = False
        self.lap_count = 0
        self.lap_start = None
        self.lap_times = []
        self.collisions = 0
        self.min_clearance = 99.0
        self.in_collision = False

        self.create_subscription(Odometry, '/ego_racecar/odom', self.odom_cb, 20)
        self.create_subscription(LaserScan, '/scan', self.scan_cb, 20)
        self.get_logger().info(f'LapMonitor started: target={target_laps} laps, start=({start_x}, {start_y})')

    def scan_cb(self, msg: LaserScan):
        r = np.array(msg.ranges, dtype=np.float32)
        valid = r[np.isfinite(r) & (r > 0.01)]
        if valid.size == 0:
            return
        m = float(valid.min())
        if m < self.min_clearance:
            self.min_clearance = m
        if m < 0.14:
            if not self.in_collision:
                self.collisions += 1
                self.in_collision = True
                self.get_logger().warn(f'COLLISION detected! min_clearance={m:.3f} m')
        else:
            self.in_collision = False

    def odom_cb(self, msg: Odometry):
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        now = time.monotonic()
        if self.lap_start is None:
            self.lap_start = now
            return

        dist = math.hypot(x - self.sx, y - self.sy)
        if not self.left_zone and dist > 2.5:
            self.left_zone = True

        if self.left_zone and dist < 0.90 and (now - self.lap_start) > 5.0:
            dt = now - self.lap_start
            self.lap_count += 1
            self.lap_times.append(dt)
            best = min(self.lap_times)
            self.get_logger().info(
                f'LAP {self.lap_count}/{self.target_laps} | Time: {dt:.3f} s | '
                f'Best: {best:.3f} s | Collisions: {self.collisions} | MinClearance: {self.min_clearance:.3f} m'
            )
            self.lap_start = now
            self.left_zone = False

            if self.lap_count >= self.target_laps:
                self.save_csv()
                self.get_logger().info(
                    f'=== COMPLETED {self.target_laps} LAPS | BEST LAP: {best:.3f} s | COLLISIONS: {self.collisions} ==='
                )
                raise SystemExit(0)

    def save_csv(self):
        self.out_csv.parent.mkdir(parents=True, exist_ok=True)
        with self.out_csv.open('w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['lap', 'lap_time_s', 'best_lap_s', 'collisions', 'min_clearance_m'])
            best = min(self.lap_times)
            for idx, t in enumerate(self.lap_times, 1):
                w.writerow([idx, f'{t:.3f}', f'{best:.3f}', self.collisions, f'{self.min_clearance:.3f}'])


def main():
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    out_csv = Path(sys.argv[2])
    rclpy.init()
    node = LapMonitor(target, out_csv)
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        if node.lap_times:
            node.save_csv()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
