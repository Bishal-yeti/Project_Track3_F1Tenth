#!/usr/bin/env python3
"""
Dedicated GUI Telemetry Dashboard window for AutoDRIVE F1TENTH (NEW_Track_3).
Shows Lap progress, Speed, Throttle, Steering, Current/Best Lap Time,
Min Lidar Clearance, Collisions, and a live Lap Times table.
"""
import csv
import math
import threading
import time
import tkinter as tk
from tkinter import ttk
from pathlib import Path

import numpy as np
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float32


class TelemetryNode(Node):
    def __init__(self):
        super().__init__("new_track3_telemetry_gui")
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
        self.connected = False

        # AutoDRIVE Simulator topics
        self.create_subscription(Point, "/autodrive/f1tenth_1/ips", self.ips_cb, 20)
        self.create_subscription(Float32, "/autodrive/f1tenth_1/speed", self.speed_cb, 20)
        self.create_subscription(LaserScan, "/autodrive/f1tenth_1/lidar", self.scan_cb, 20)
        self.create_subscription(
            Float32,
            "/autodrive/f1tenth_1/throttle_command",
            lambda m: setattr(self, "thr", float(m.data)),
            10,
        )
        self.create_subscription(
            Float32,
            "/autodrive/f1tenth_1/steering_command",
            lambda m: setattr(self, "steer", float(m.data)),
            10,
        )
        # Fallback for gym_bridge
        self.create_subscription(Odometry, "/ego_racecar/odom", self.odom_cb, 20)
        self.create_subscription(LaserScan, "/scan", self.scan_cb, 20)

    def speed_cb(self, msg: Float32):
        self.speed = abs(float(msg.data))
        self.connected = True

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
        else:
            self.in_col = False

    def _update_pos(self, x: float, y: float):
        self.connected = True
        now = time.monotonic()
        if self.sx is None:
            self.sx, self.sy = x, y
            self.lap_start = now
            return
        dist = math.hypot(x - self.sx, y - self.sy)
        if not self.left_zone and dist > 2.5:
            self.left_zone = True
        if self.left_zone and dist < 0.90 and (now - self.lap_start) > 5.0:
            dt = now - self.lap_start
            self.lap_count += 1
            self.lap_times.append(dt)
            self.lap_start = now
            self.left_zone = False
            if self.lap_count >= 10:
                best = min(self.lap_times)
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

    def ips_cb(self, msg: Point):
        self._update_pos(msg.x, msg.y)

    def odom_cb(self, msg: Odometry):
        self.speed = math.hypot(msg.twist.twist.linear.x, msg.twist.twist.linear.y)
        self._update_pos(msg.pose.pose.position.x, msg.pose.pose.position.y)


def run_gui(node: TelemetryNode):
    root = tk.Tk()
    root.title("AutoDRIVE F1TENTH — NEW_Track_3 Live Telemetry")
    root.geometry("560x540")
    root.configure(bg="#111827")

    header = tk.Label(
        root,
        text="NEW_Track_3 — Live Telemetry",
        font=("DejaVu Sans", 16, "bold"),
        fg="#38bdf8",
        bg="#111827",
        pady=10,
    )
    header.pack()

    status_var = tk.StringVar(value="Waiting for AutoDRIVE Simulator...")
    status_lbl = tk.Label(
        root, textvariable=status_var, font=("DejaVu Sans", 10), fg="#fbbf24", bg="#111827"
    )
    status_lbl.pack(pady=(0, 8))

    grid = tk.Frame(root, bg="#111827")
    grid.pack(padx=16, pady=6, fill="x")

    metrics = {}
    cards = [
        ("Lap", "0 / 10"),
        ("Speed", "0.00 m/s"),
        ("Current Lap", "0.00 s"),
        ("Best Lap", "--"),
        ("Throttle", "0.00"),
        ("Steering", "+0.00 rad"),
        ("Min Clearance", "--"),
        ("Collisions", "0"),
    ]
    for idx, (label, init_val) in enumerate(cards):
        r, c = divmod(idx, 2)
        card = tk.Frame(grid, bg="#1f2937", padx=12, pady=8, highlightthickness=1, highlightbackground="#374151")
        card.grid(row=r, column=c, padx=6, pady=5, sticky="nsew")
        grid.columnconfigure(c, weight=1)
        tk.Label(card, text=label, font=("DejaVu Sans", 9), fg="#9ca3af", bg="#1f2937").pack(anchor="w")
        var = tk.StringVar(value=init_val)
        tk.Label(card, textvariable=var, font=("DejaVu Sans", 14, "bold"), fg="#f9fafb", bg="#1f2937").pack(anchor="w")
        metrics[label] = var

    tk.Label(
        root,
        text="Completed Lap Times",
        font=("DejaVu Sans", 11, "bold"),
        fg="#e5e7eb",
        bg="#111827",
        pady=6,
    ).pack()

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", background="#1f2937", foreground="#f9fafb", fieldbackground="#1f2937", rowheight=22)
    style.configure("Treeview.Heading", background="#374151", foreground="#f9fafb", font=("DejaVu Sans", 9, "bold"))

    tree = ttk.Treeview(root, columns=("lap", "time", "delta"), show="headings", height=7)
    tree.heading("lap", text="Lap")
    tree.heading("time", text="Lap Time (s)")
    tree.heading("delta", text="Delta vs Best (s)")
    tree.column("lap", width=80, anchor="center")
    tree.column("time", width=180, anchor="center")
    tree.column("delta", width=180, anchor="center")
    tree.pack(padx=16, pady=(0, 12), fill="both", expand=True)

    rendered_laps = [0]

    def refresh():
        if node.connected:
            status_var.set("Connected to AutoDRIVE Simulator")
            status_lbl.config(fg="#34d399")
        cur_t = (time.monotonic() - node.lap_start) if node.lap_start else 0.0
        best = min(node.lap_times) if node.lap_times else None
        clr = f"{node.min_clear:.2f} m" if node.min_clear < 90.0 else "--"

        metrics["Lap"].set(f"{node.lap_count} / 10")
        metrics["Speed"].set(f"{node.speed:.2f} m/s")
        metrics["Current Lap"].set(f"{cur_t:.2f} s")
        metrics["Best Lap"].set(f"{best:.3f} s" if best is not None else "--")
        metrics["Throttle"].set(f"{node.thr:.2f}")
        metrics["Steering"].set(f"{node.steer:+.2f} rad")
        metrics["Min Clearance"].set(clr)
        metrics["Collisions"].set(str(node.collisions))

        if len(node.lap_times) > rendered_laps[0]:
            for item in tree.get_children():
                tree.delete(item)
            for i, t in enumerate(node.lap_times, 1):
                delta = t - best
                delta_str = "BEST" if abs(delta) < 1e-6 else f"+{delta:.3f} s"
                tree.insert("", "end", values=(f"Lap {i}", f"{t:.3f} s", delta_str))
            rendered_laps[0] = len(node.lap_times)

        root.after(150, refresh)

    root.after(150, refresh)
    root.mainloop()


def main():
    rclpy.init()
    node = TelemetryNode()
    spin_thread = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    spin_thread.start()
    try:
        run_gui(node)
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
