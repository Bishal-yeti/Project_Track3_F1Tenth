#!/usr/bin/env python3
import csv
import math
import time
from pathlib import Path
import numpy as np
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float32


class LiveTelemetryMonitor(Node):
    def __init__(self):
        super().__init__("new_track3_telemetry")
        self.sx = None
        self.sy = None
        self.left_zone = False
        self.lap_count = 0
        self.lap_start = None
        self.lap_times = []
        self.collisions = 0
        self.min_clear = 99.0
        self.in_col = False
        self.speed = 0.0
        self.thr = 0.0
        self.steer = 0.0

        # AutoDRIVE Simulator topics
        self.create_subscription(Point, "/autodrive/f1tenth_1/ips", self.ips_cb, 20)
        self.create_subscription(Float32, "/autodrive/f1tenth_1/speed", self.speed_cb, 20)
        self.create_subscription(LaserScan, "/autodrive/f1tenth_1/lidar", self.scan_cb, 20)
        self.create_subscription(
            Float32,
            "/autodrive/f1tenth_1/throttle_command",
            lambda m: setattr(self, "thr", m.data),
            10,
        )
        self.create_subscription(
            Float32,
            "/autodrive/f1tenth_1/steering_command",
            lambda m: setattr(self, "steer", m.data),
            10,
        )
        # Fallback for gym_bridge if used
        self.create_subscription(Odometry, "/ego_racecar/odom", self.odom_cb, 20)
        self.create_subscription(LaserScan, "/scan", self.scan_cb, 20)
        self.create_timer(1.0, self.print_status)

    def speed_cb(self, msg: Float32):
        self.speed = abs(float(msg.data))

    def scan_cb(self, msg: LaserScan):
        r = np.array(msg.ranges, dtype=np.float32)
        v = r[np.isfinite(r) & (r > 0.01)]
        if v.size == 0:
            return
        m = float(v.min())
        if m < self.min_clear:
            self.min_clear = m
        if m < 0.14:
            if not self.in_col:
                self.collisions += 1
                self.in_col = True
                print(f"[WARN] COLLISION! min_clearance={m:.3f} m", flush=True)
        else:
            self.in_col = False

    def print_status(self):
        cur_t = (time.monotonic() - self.lap_start) if self.lap_start else 0.0
        best = min(self.lap_times) if self.lap_times else 0.0
        clr = self.min_clear if self.min_clear < 90.0 else 0.0
        print(
            f"[TELEM] Lap {self.lap_count}/10 | t={cur_t:5.2f}s | v={self.speed:4.2f} m/s | "
            f"thr={self.thr:4.2f} | steer={self.steer:+5.2f} | min_clr={clr:4.2f}m | "
            f"col={self.collisions} | best={best:5.3f}s",
            flush=True,
        )

    def _update_pos(self, x: float, y: float):
        now = time.monotonic()
        if self.sx is None:
            self.sx, self.sy = x, y
            self.lap_start = now
            print(f"[INFO] Start line locked at ({x:.2f}, {y:.2f})", flush=True)
            return
        dist = math.hypot(x - self.sx, y - self.sy)
        if not self.left_zone and dist > 2.5:
            self.left_zone = True
        if self.left_zone and dist < 0.90 and (now - self.lap_start) > 5.0:
            dt = now - self.lap_start
            self.lap_count += 1
            self.lap_times.append(dt)
            best = min(self.lap_times)
            print(
                f"==> LAP {self.lap_count}/10 COMPLETED | Time: {dt:.3f} s | "
                f"Best: {best:.3f} s | Collisions: {self.collisions}",
                flush=True,
            )
            self.lap_start = now
            self.left_zone = False
            if self.lap_count >= 10:
                out_csv = Path(
                    "/mnt/e/MyFiles/Downloads/leon/Project_Track3_F1Tenth/data/new_track3_10laps_times.csv"
                )
                with out_csv.open("w", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(
                        ["lap", "lap_time_s", "best_lap_s", "collisions", "min_clearance_m"]
                    )
                    for i, t in enumerate(self.lap_times, 1):
                        w.writerow(
                            [i, f"{t:.3f}", f"{best:.3f}", self.collisions, f"{self.min_clear:.3f}"]
                        )
                print(
                    f"=== FINISHED 10/10 LAPS | BEST: {best:.3f} s | COLLISIONS: {self.collisions} ===",
                    flush=True,
                )
                raise SystemExit(0)

    def ips_cb(self, msg: Point):
        self._update_pos(msg.x, msg.y)

    def odom_cb(self, msg: Odometry):
        self.speed = math.hypot(msg.twist.twist.linear.x, msg.twist.twist.linear.y)
        self._update_pos(msg.pose.pose.position.x, msg.pose.pose.position.y)


def main():
    rclpy.init()
    node = LiveTelemetryMonitor()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
