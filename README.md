# AutoDRIVE F1TENTH — Track 3 (`Track3_F1Tenth`) Autonomous Racing

Complete, reproducible autonomous racing pipeline for **Track 3 (`Track3_F1Tenth`, closed-middle-section)** running on **AutoDRIVE Simulator** (Windows + WSL2 / Linux) with **ROS 2 Humble**.

---

## Table of Contents
1. [Video Demonstrations (Watch in Browser)](#1-video-demonstrations-watch-in-browser)
2. [Quick Download — Pre-Built AutoDRIVE Simulator (No Unity Needed)](#2-quick-download--pre-built-autodrive-simulator-no-unity-needed)
3. [Repository Organization](#3-repository-organization)
4. [First-Time Setup Guide (Step-by-Step)](#4-first-time-setup-guide-step-by-step)
5. [Mathematical Foundations & Control Algorithms](#5-mathematical-foundations--control-algorithms)
6. [Verified 10-Lap Performance & ROS 2 Bag Summary](#6-verified-10-lap-performance--ros-2-bag-summary)
7. [Step-by-Step Run, Record & Replay Commands](#7-step-by-step-run-record--replay-commands)

---

## 1. Video Demonstrations (Watch in Browser)

### ROS 2 Bag Replay (`autodrive_10laps_live`)
Click the thumbnail below to watch the ROS 2 bag replay directly in your browser:

[![ROS 2 Bag Replay — Track 3 F1TENTH](https://img.youtube.com/vi/am23-VrFQ6E/maxresdefault.jpg)](https://youtu.be/am23-VrFQ6E)

> Direct Link: https://youtu.be/am23-VrFQ6E

### AutoDRIVE Simulator — 10-Lap Autonomous Run *(Video Slot Ready)*
> **Coming Soon / Placeholder:** Replace `VIDEO_ID` below once uploaded to YouTube:
> ```markdown
> [![AutoDRIVE 10-Lap Run — Track 3 F1TENTH](https://img.youtube.com/vi/VIDEO_ID/maxresdefault.jpg)](https://youtu.be/VIDEO_ID)
> ```

---

## 2. Quick Download — Pre-Built AutoDRIVE Simulator (No Unity Needed)

You do **not** need to install Unity or edit any scenes. Download the pre-built Windows simulator with **Track 3 (closed middle-island curved barriers, chequered-flag spawn, full overhead `Trackcam`, and tuned physics)** already loaded on startup:

- **Download:** [AutoDRIVE_Track3_Windows.zip (336.3 MB — Release `v1.0-track3-simulator`)](https://github.com/Bishal-yeti/Project_Track3_F1Tenth/releases/download/v1.0-track3-simulator/AutoDRIVE_Track3_Windows.zip)
- **Launch (Windows PowerShell):**
  ```powershell
  & ".\AutoDRIVE_Track3_Windows\AutoDRIVE Simulator.exe" -force-d3d11 -screen-fullscreen 0 -screen-width 1280 -screen-height 720
  ```

---

## 3. Repository Organization

```text
Project_Track3_F1Tenth/
├── README.md                                   # Complete guide, math formulas, results & commands
├── start_autodrive_windows.ps1                 # Windows launcher for AutoDRIVE Simulator (D3D11)
├── start_autodrive_new_track3.sh               # WSL / Linux one-command ROS 2 stack launcher
├── replay_rosbag.sh                            # One-command ROS 2 bag + RViz2 replay launcher
│
├── code/
│   ├── autodrive_pid_controller.py             # Main AutoDRIVE controller (v7, 10/10 clean laps)
│   ├── live_telemetry_gui.py                   # Dedicated Tkinter Live Telemetry Dashboard window
│   ├── live_telemetry_new_track3.py            # Terminal live telemetry monitor
│   └── config/
│       ├── pid_new_track3.yaml                 # f1tenth_pid_controller parameters
│       ├── ctrl_new_track3.rviz                # RViz2 display layout
│       └── track3_slam.yaml                    # slam_toolbox configuration
│
├── maps/
│   ├── Track3_AutoDRIVE_IPS.{pgm,yaml}         # Exact AutoDRIVE IPS-aligned closed-gap map
│   ├── NEW_Track_3.{pgm,yaml,png}              # Scanned closed-gap occupancy grid map
│   └── Track3_F1Tenth.{pgm,yaml}               # Original Track 3 map
│
├── waypoints_new_track3/
│   ├── smoothed_path.csv                       # Periodic cubic B-spline waypoints (450 pts)
│   ├── raw_path.csv                            # Raw Dijkstra global planner waypoints
│   └── new_track3_waypoints.png                # Waypoints & smoothing visualization
│
├── data/
│   ├── autodrive_10laps_times.csv              # AutoDRIVE Simulator verified 10-lap results
│   └── new_track3_10laps_times.csv             # F1TENTH Gym verified 10-lap results
│
├── rosbags/
│   ├── autodrive_10laps_live/                  # Live AutoDRIVE 10-lap ROS 2 bag (17.3 MiB, Git LFS)
│   ├── new_track3_10laps/                      # Full 10-lap simulation bag (Git LFS)
│   └── autodrive_new_track3_run/               # Additional AutoDRIVE bag (Git LFS)
│
├── videos/
│   ├── new_track3_10_laps_pid.mp4              # 10-lap RViz2 + Telemetry recording (Git LFS)
│   ├── rosbag_replay_new_track3.mp4            # Side-by-side RViz2 + ros2 bag play video (Git LFS)
│   └── new_track3_planning_comparison.png      # Dijkstra vs. B-spline comparison image
│
└── unity_track3_scene/
    └── BuildTrack3Scene.cs                     # Unity Editor automation script (optional rebuild)
```

---

## 4. First-Time Setup Guide (Step-by-Step)

### Step 1 — Install WSL2 (Ubuntu 22.04) & ROS 2 Humble
On Windows PowerShell (Administrator):
```powershell
wsl --install -d Ubuntu-22.04
```
Inside Ubuntu 22.04 (WSL2 or native Linux), install **ROS 2 Humble** following the [official ROS 2 Humble apt guide](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debians.html), then install required packages:
```bash
sudo apt update && sudo apt install -y \
  git git-lfs python3-venv python3-tk python3-scipy python3-matplotlib python3-pil \
  ros-humble-nav2-map-server ros-humble-nav2-lifecycle-manager \
  ros-humble-slam-toolbox ros-humble-tf2-ros ros-humble-rviz2 ros-humble-rosbag2
```

### Step 2 — Clone This Repository (with Git LFS)
```bash
git lfs install
git clone https://github.com/Bishal-yeti/Project_Track3_F1Tenth.git
cd Project_Track3_F1Tenth
git lfs pull
```

### Step 3 — Build the AutoDRIVE ROS 2 Bridge (`~/autodrive_ws`)
```bash
mkdir -p ~/autodrive_ws/src && cd ~/autodrive_ws/src
git clone https://github.com/AutoDRIVE-Ecosystem/AutoDRIVE-F1TENTH-ROS2.git
cd ~/autodrive_ws
python3 -m venv venv && source venv/bin/activate
pip install python-socketio eventlet gevent gevent-websocket flask attrdict3 pillow
source /opt/ros/humble/setup.bash
colcon build --symlink-install
```

### Step 4 — Download the Pre-Built AutoDRIVE Simulator
Download and unzip [AutoDRIVE_Track3_Windows.zip](https://github.com/Bishal-yeti/Project_Track3_F1Tenth/releases/download/v1.0-track3-simulator/AutoDRIVE_Track3_Windows.zip) — no Unity installation needed.

---

## 5. Mathematical Foundations & Control Algorithms

### 5.1 Unity ↔ AutoDRIVE IPS / ROS 2 Coordinate Transform
AutoDRIVE Simulator runs in Unity's left-handed Y-up frame $(x_U, y_U, z_U)$ and publishes vehicle position on `/autodrive/f1tenth_1/ips` in ROS 2's right-handed Z-up frame $(x_R, y_R, z_R)$:

$$
\begin{bmatrix} x_R \\ y_R \\ z_R \end{bmatrix} = \begin{bmatrix} +z_U \\ -x_U \\ +y_U \end{bmatrix}
$$

Vehicle heading $\psi$ is extracted from the IMU quaternion $(q_x, q_y, q_z, q_w)$ on `/autodrive/f1tenth_1/imu`:

$$
\psi = \operatorname{atan2}\!\left(2(q_w q_z + q_x q_y),\; 1 - 2(q_y^2 + q_z^2)\right)
$$

### 5.2 Global Path Planning (Centering-Weighted Dijkstra)
Starting from the occupancy grid $M \in \{0, 1\}^{H \times W}$ at resolution $r = 0.05\text{ m/cell}$, walls are inflated by $R_{\text{robot}} = 0.30\text{ m}$ and each free cell $(i, j)$ receives a wall-clearance penalty using the Euclidean Distance Transform $d(i, j)$:

$$
c(i, j) = 1 + w_c \cdot \frac{1}{\max\!\left(d(i, j) - R_{\text{robot}},\; \epsilon\right)}, \qquad w_c = 5.0
$$

Dijkstra's algorithm minimizes $\sum c(i, j)$ around the closed-gap loop starting from the chequered-flag spawn $(2.55, 2.83)\text{ m}$.

### 5.3 Periodic Cubic B-Spline Smoothing & Curvature
Raw grid waypoints are resampled by arc length and fitted with a $C^2$-continuous periodic cubic B-spline $\mathbf{p}(u) = (x(u), y(u))$, $u \in [0, 1)$, evaluated at $N = 450$ points. The smoothing factor $s$ is selected automatically as the largest value satisfying $\min_k d(\mathbf{p}_k) \ge 0.24\text{ m}$ (achieved: **`0.250 m`**). Local path curvature $\kappa_k$ at waypoint $k$ is:

$$
\kappa_k = \frac{\left|x'_k y''_k - y'_k x''_k\right|}{\left((x'_k)^2 + (y'_k)^2\right)^{3/2}}
$$

![Track 3 Closed-Gap Smoothed Waypoints](waypoints_new_track3/new_track3_waypoints.png)

### 5.4 Lead-Compensated Pure Pursuit + Yaw-Rate-Error Damping + LiDAR Wall-Guard
Implemented in [code/autodrive_pid_controller.py](code/autodrive_pid_controller.py) at $25\text{ Hz}$ with `KEEP_LAST, depth=1` QoS:

1. **WebSocket Latency Lead-Prediction ($\Delta t_{\text{lag}} = 0.14\text{ s}$):**
   $$
   \hat{\psi} = \psi + \dot{\psi}\,\Delta t_{\text{lag}}, \qquad
   \hat{x} = x + \hat{v}\cos(\hat{\psi})\,\Delta t_{\text{lag}}, \qquad
   \hat{y} = y + \hat{v}\sin(\hat{\psi})\,\Delta t_{\text{lag}}
   $$
   where $\hat{v}$ is the exponential-moving-average speed from IPS ($\Delta s / \Delta t$) and $\dot{\psi}$ is the yaw rate from IMU.

2. **Speed-Scaled Pure Pursuit Steering Law ($L_{\text{wb}} = 0.33\text{ m}$):**
   With lookahead distance $L_d = \operatorname{clip}(0.95 + 0.25\,\hat{v},\; 0.95,\; 1.45)\text{ m}$ and target point $(x_t, y_t)$ transformed into the vehicle frame $(x_{\text{loc}}, y_{\text{loc}})$:
   $$
   \delta_{\text{PP}} = \arctan\!\left(\frac{2 L_{\text{wb}}\, y_{\text{loc}}}{x_{\text{loc}}^2 + y_{\text{loc}}^2}\right)
   $$

3. **Yaw-Rate-Error Damping:**
   To suppress straight-line S-weaving without fighting steady cornering in hairpins, damping acts only on the error relative to the kinematic desired yaw rate:
   $$
   \dot{\psi}_{\text{des}} = \frac{\hat{v}\tan(\delta_{\text{PP}})}{L_{\text{wb}}}, \qquad
   e_{\dot{\psi}} = \dot{\psi} - \dot{\psi}_{\text{des}}
   $$

4. **Quadratic LiDAR Wall-Guard ($d_{\text{th}} = 0.38\text{ m}$):**
   Using the 12th-percentile side ranges $d_L$ ($+20^\circ\text{ to }+80^\circ$) and $d_R$ ($-80^\circ\text{ to }-20^\circ$):
   $$
   b_{\text{LiDAR}} = \operatorname{clip}\!\left(2.2\frac{\max(0,\, d_{\text{th}} - d_R)^2}{d_{\text{th}}} - 2.2\frac{\max(0,\, d_{\text{th}} - d_L)^2}{d_{\text{th}}},\; -0.26,\; +0.26\right)
   $$

5. **Combined Normalized Steering Command:**
   $$
   u_{\text{steer}} = \operatorname{clip}\!\left(\frac{0.92\,\delta_{\text{PP}} + b_{\text{LiDAR}} - 0.06\,e_{\dot{\psi}}}{\delta_{\max}},\; -0.88,\; +0.88\right), \qquad \delta_{\max} = 0.5236\text{ rad}
   $$

6. **Curvature-Aware IPS Speed PID:**
   $$
   v_{\text{target}} = \operatorname{clip}\!\left(\frac{1.25}{1 + 1.5\,\kappa_{\max} + 0.45\,|u_{\text{steer}}|},\; 0.85,\; 1.25\right)\text{ m/s}
   $$
   $$
   u_{\text{thr}} = \operatorname{clip}\!\left(0.039\,v_{\text{target}} + 0.024\,(v_{\text{target}} - \hat{v}) + 0.008\int (v_{\text{target}} - \hat{v})\,dt,\; 0.026,\; 0.062\right)
   $$

7. **Safety Latches:** If $\min(\text{LiDAR}) < 0.14\text{ m}$ (collision) or $\text{laps} = 10$, the controller immediately latches $u_{\text{thr}} = 0, u_{\text{steer}} = 0$. Clicking **Reset** in AutoDRIVE Simulator automatically unlatches and restarts cleanly.

---

## 6. Verified 10-Lap Performance & ROS 2 Bag Summary

### AutoDRIVE Simulator — 10-Lap Run ([data/autodrive_10laps_times.csv](data/autodrive_10laps_times.csv))
- **Laps Completed:** `10 / 10` (auto-stopped cleanly at Lap 10)
- **Collisions:** **`0`**
- **Minimum LiDAR Clearance:** **`0.201 m`**
- **Fastest Lap:** **`55.522 s`** (Lap 10)

| Lap | Lap Time (s) | Collisions | Min Clearance (m) |
| :---: | :---: | :---: | :---: |
| 1 *(incl. connect wait)* | 383.757 | 0 | 0.27 |
| 2 | 62.764 | 0 | 0.22 |
| 3 | 59.560 | 0 | 0.20 |
| 4 | 62.880 | 0 | 0.20 |
| 5 | 61.924 | 0 | 0.20 |
| 6 | 58.852 | 0 | 0.20 |
| 7 | 60.264 | 0 | 0.20 |
| 8 | 60.697 | 0 | 0.20 |
| 9 | 60.344 | 0 | 0.20 |
| **10 (Best)** | **55.522** | **0** | **0.201** |

### Recorded Live AutoDRIVE ROS 2 Bag (`rosbags/autodrive_10laps_live`)
Verified via `ros2 bag info rosbags/autodrive_10laps_live`:
- **File:** `autodrive_10laps_live_0.db3` (`17.3 MiB`, SQLite3)
- **Duration:** `434.46 s` (`7m 14s`)
- **Total Messages:** `50,731`
  - `/autodrive/f1tenth_1/ips` (`geometry_msgs/msg/Point`): `1,454`
  - `/autodrive/f1tenth_1/imu` (`sensor_msgs/msg/Imu`): `1,453`
  - `/autodrive/f1tenth_1/lidar` (`sensor_msgs/msg/LaserScan`): `1,454`
  - `/tf` (`tf2_msgs/msg/TFMessage`): `24,682`
  - `/autodrive/f1tenth_1/steering_command` (`std_msgs/msg/Float32`): `10,844`
  - `/autodrive/f1tenth_1/throttle_command` (`std_msgs/msg/Float32`): `10,844`

---

## 7. Step-by-Step Run, Record & Replay Commands

### A. Run the 10-Lap Autonomous Race on AutoDRIVE Simulator
Open 3 WSL terminals + Windows PowerShell:

1. **WSL Terminal 1 — AutoDRIVE Bridge + TF Broadcaster:**
   ```bash
   source /opt/ros/humble/setup.bash
   export PYTHONPATH="$HOME/autodrive_ws/venv/lib/python3.10/site-packages:$PYTHONPATH"
   source ~/autodrive_ws/install/setup.bash
   source ~/track3_ws/install/setup.bash
   fuser -k 4567/tcp 2>/dev/null || true
   ros2 launch autodrive_f1tenth simulator_bringup_headless.launch.py &
   ros2 run f1tenth_global_planner sim_tf_broadcaster_node
   ```
2. **WSL Terminal 2 — AutoDRIVE PID Controller:**
   ```bash
   source /opt/ros/humble/setup.bash
   python3 code/autodrive_pid_controller.py
   ```
3. **WSL Terminal 3 — Live Telemetry GUI Window:**
   ```bash
   source /opt/ros/humble/setup.bash
   python3 code/live_telemetry_gui.py
   ```
4. **Windows PowerShell — Launch AutoDRIVE Simulator:**
   ```powershell
   & "E:\AutoDRIVE_Track3_Windows\AutoDRIVE Simulator.exe" -force-d3d11 -screen-fullscreen 0 -screen-width 1280 -screen-height 720
   ```
   In the AutoDRIVE UI: switch to **Trackcam**, click **Connect**, switch to **Autonomous**, and click **Reset**.

### B. Record a ROS 2 Bag (Optional WSL Terminal 4)
```bash
source /opt/ros/humble/setup.bash
ros2 bag record -o rosbags/autodrive_10laps_live \
  /autodrive/f1tenth_1/lidar /autodrive/f1tenth_1/ips /autodrive/f1tenth_1/imu \
  /autodrive/f1tenth_1/speed /autodrive/f1tenth_1/throttle_command \
  /autodrive/f1tenth_1/steering_command /tf
```

### C. Replay a ROS 2 Bag in RViz2
- **WSL Terminal 1 (Map Server + Static Lidar TF + RViz2):**
  ```bash
  source /opt/ros/humble/setup.bash
  PROJ="$(pwd)"
  ros2 run nav2_map_server map_server --ros-args -p yaml_filename:="$PROJ/maps/Track3_AutoDRIVE_IPS.yaml" &
  until ros2 node list 2>/dev/null | grep -q "/map_server"; do sleep 0.5; done
  sleep 0.5
  ros2 lifecycle set /map_server configure && ros2 lifecycle set /map_server activate
  ros2 run tf2_ros static_transform_publisher 0 0 0.1 0 0 0 f1tenth_1 lidar &
  rviz2 -d "$PROJ/code/config/ctrl_new_track3.rviz"
  ```
- **WSL Terminal 2 (Bag Info + Replay):**
  ```bash
  source /opt/ros/humble/setup.bash
  ros2 bag info rosbags/autodrive_10laps_live
  ros2 bag play rosbags/autodrive_10laps_live --rate 2.0 --read-ahead-queue-size 5000
  ```
