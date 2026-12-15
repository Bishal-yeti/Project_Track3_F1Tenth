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

> **Note on GitHub Video Playback:** GitHub blocks embedded YouTube `<iframe>` players inside `README.md`. Click the YouTube thumbnail below to watch the full HD AutoDRIVE simulation in your browser, and view the auto-playing ROS 2 bag replay GIF inline.

### AutoDRIVE Simulator — 10-Lap Autonomous Run (Main Simulation)
[![AutoDRIVE 10-Lap Autonomous Run — Click to Watch on YouTube](https://img.youtube.com/vi/r8CzXtPbWVw/hqdefault.jpg)](https://youtu.be/r8CzXtPbWVw)

- **Watch Full HD on YouTube:** [https://youtu.be/r8CzXtPbWVw](https://youtu.be/r8CzXtPbWVw)

### ROS 2 Bag Replay (`autodrive_10laps_live`)
[![ROS 2 Bag Replay Preview — Click to Watch Full HD on YouTube](videos/rosbag_replay_preview.gif)](https://youtu.be/Ivq-ppUmyFk)

- **Watch Full HD on YouTube:** [https://youtu.be/Ivq-ppUmyFk](https://youtu.be/Ivq-ppUmyFk)
- **Download Local MP4 (Git LFS):** [videos/rosbag_replay_new_track3.mp4](videos/rosbag_replay_new_track3.mp4)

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

### 5.5 Controller Deep Dive — Location, ROS 2 I/O, Execution Flow & Parameters

- **Controller File:** [code/autodrive_pid_controller.py](code/autodrive_pid_controller.py) (ROS 2 node: `autodrive_pid_controller`, class `AutoDrivePIDController`, control loop at **`25 Hz`** / `40 ms`).
- **Waypoints Input:** [waypoints_new_track3/smoothed_path.csv](waypoints_new_track3/smoothed_path.csv) (`450` periodic cubic B-spline points in AutoDRIVE IPS coordinates).
- **Lap Output File:** [data/autodrive_10laps_times.csv](data/autodrive_10laps_times.csv) (auto-written on Lap 10 completion).

#### ROS 2 Topic Interface (`KEEP_LAST, depth=1` Zero-Lag QoS)
| Direction | Topic | Message Type | Role in Controller |
| :---: | :--- | :--- | :--- |
| **Sub** | `/autodrive/f1tenth_1/ips` | `geometry_msgs/msg/Point` | Vehicle ground-truth $(x, y)$ position, real speed estimation $\hat{v} = \Delta s/\Delta t$, lap crossing & Reset detection. |
| **Sub** | `/autodrive/f1tenth_1/imu` | `sensor_msgs/msg/Imu` | Vehicle heading $\psi$ (from quaternion) and yaw rate $\dot{\psi} = \Delta\psi/\Delta t$. |
| **Sub** | `/autodrive/f1tenth_1/lidar` | `sensor_msgs/msg/LaserScan` | Front obstacle slowdown (`±18°`), side quadratic wall-guard (`±20°..80°`), and collision detection (`< 0.14 m`). |
| **Pub** | `/autodrive/f1tenth_1/steering_command` | `std_msgs/msg/Float32` | Normalized steering in `[-0.88, +0.88]` (`+` = LEFT / CCW, `-` = RIGHT / CW through AutoDRIVE bridge). |
| **Pub** | `/autodrive/f1tenth_1/throttle_command` | `std_msgs/msg/Float32` | Normalized forward throttle in `[0.026, 0.062]` (or `0.0` when latched stopped). |

#### Step-by-Step Control Pipeline (Every `40 ms` Tick)
1. **Check Safety Latch:** If `stopped == True` (collision or 10/10 laps done), publish `0.0` throttle & steering and return.
2. **Lead-Predict Pose:** Project $(x, y, \psi)$ forward by `dt_lag = 0.14 s` using $(\hat{v}, \dot{\psi})$ to cancel Windows ↔ WSL2 WebSocket latency.
3. **Locate Target Waypoint:** Find the nearest waypoint index $i$ to $(\hat{x}, \hat{y})$, then walk forward along the closed loop by $L_d = \operatorname{clip}(0.95 + 0.25\hat{v},\, 0.95,\, 1.45)\text{ m}$ to pick lookahead target $(x_t, y_t)$.
4. **Compute Steering:** Transform $(x_t, y_t)$ into the vehicle frame, compute Pure Pursuit angle $\delta_{\text{PP}}$, add quadratic LiDAR wall-guard $b_{\text{LiDAR}}$, subtract yaw-rate-error damping $0.06\,e_{\dot{\psi}}$, normalize by $\delta_{\max}$, and apply a light low-pass filter (`0.65·new + 0.35·prev`).
5. **Compute Throttle:** Look ahead 24 waypoints for max upcoming curvature $\kappa_{\max}$, compute curvature-scaled target speed $v_{\text{target}}$, run feedforward + PI speed control on $(v_{\text{target}} - \hat{v})$, rate-limit (`±0.012/tick`), and publish.

#### Complete Tuned Parameter Reference
| Parameter | Value | Meaning / Tuning Effect |
| :--- | :---: | :--- |
| `dt_lag` | `0.14 s` | Forward prediction horizon; cancels WebSocket/bridge phase lag to stop straight-line S-weaving. |
| `wheelbase` | `0.33 m` | F1TENTH physical wheelbase used in Pure Pursuit and kinematic desired yaw rate. |
| `lookahead` | `0.95 + 0.25·v` (`[0.95, 1.45] m`) | Shorter = sharper corner tracking; longer = smoother straights. |
| `pp_gain` | `0.92` | Proportional scaling on Pure Pursuit steering angle. |
| `kd_yaw` | `0.06` | Damping gain on yaw-rate error $e_{\dot{\psi}}$; prevents oversteer without fighting turns. |
| `max_steer` | `0.5236 rad` (`30°`) | Maximum physical steering angle for normalization. |
| `steer_clamp` | `±0.88` | Caps peak steering command to prevent tire breakaway on slippery surfaces. |
| `lidar_thresh` / `gain` | `0.38 m` / `2.2` | Distance where quadratic side wall-repulsion activates (inactive in lane center). |
| `v_target` range | `0.85 – 1.25 m/s` | Minimum hairpin speed and maximum straight speed. |
| `k_ff` / `kp` / `ki` | `0.039` / `0.024` / `0.008` | Feedforward + Proportional + Integral gains for IPS speed PID. |
| `throttle` clamp | `[0.026, 0.062]` | Steady throttle window preventing spinouts (`>0.10`) and stop-and-go coasting (`0.0`). |
| `collision_thresh` | `0.14 m` | Minimum LiDAR range that triggers immediate collision auto-stop. |
| `target_laps` | `10` | Automatically stops the car and exports CSV upon completing Lap 10. |

### 5.6 Vehicle Speed Profile & How to Change Speed

#### Measured Speeds (from `rosbags/autodrive_10laps_live`, 10/10 Clean Laps)
| Metric | Measured Value |
| :--- | :---: |
| **Track Length** | `~33.1 m / lap` (`331.3 m` total over 10 laps) |
| **Average Lap Speed** | `0.77 m/s` (`2.8 km/h`) |
| **Straightaway Speed (95th percentile)** | `1.01 m/s` (`3.6 km/h`) |
| **Peak Instantaneous Speed** | `2.31 m/s` (`8.3 km/h`) |
| **Hairpin / Cornering Speed (10th percentile)** | `0.58 m/s` (`2.1 km/h`) |
| **Active Throttle Band** | `0.026 – 0.062` (normalized `[0, 1]`) |

#### How to Change the Vehicle Speed
Open [code/autodrive_pid_controller.py](code/autodrive_pid_controller.py) inside `control_loop()` (section `# 4. Steady, non-slipping curvature-aware speed PID`) and adjust these 4 lines:

```python
# Target speed formula (m/s): increase 1.25 for faster straights, 0.85 for faster corners
v_target = 1.25 / (1.0 + 1.5 * look_k + 0.45 * abs(steer_cmd))
v_target = float(np.clip(v_target, 0.85, 1.25))
if self.min_front < 0.90:
    v_target = min(v_target, 0.72)  # slowdown when approaching a wall head-on

# Throttle PID & safety clamp: raise 0.062 slightly when raising v_target
thr_cmd = 0.039 * v_target + 0.024 * v_err + 0.008 * self.speed_int
thr_cmd = float(np.clip(thr_cmd, 0.026, 0.062))
```

#### Recommended Speed Presets
| Preset | `v_target` (`min..max`) | `thr_cmd` clamp | `lookahead` (`min..max`) | Expected Lap Time | Best Use |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Safe / 10-Lap Default** *(current)* | `0.85 – 1.25 m/s` | `0.026 – 0.062` | `0.95 – 1.45 m` | `~40 – 43 s` | Guaranteed 10/10 zero-collision stability |
| **Balanced Race** | `1.00 – 1.60 m/s` | `0.030 – 0.075` | `1.10 – 1.70 m` | `~30 – 34 s` | Faster pace with mild tire slip |
| **Fastest Lap (Qualifying)** | `1.15 – 2.00 m/s` | `0.035 – 0.095` | `1.25 – 1.95 m` | `~24 – 28 s` | Single-lap speed runs (increase `kd_yaw` to `0.10`) |

> **Tuning Tip:** On AutoDRIVE Simulator's tires, pushing `thr_cmd > 0.11` can accelerate the car above `3.5 m/s` and cause rear-end oversteer spinouts in the narrow `0.9 m` straight. Whenever you raise `v_target`, also increase `lookahead` slightly (`+0.15 m`) and check `min_clearance_m` in the Live Telemetry GUI to keep it above `0.18 m`.

---

## 6. Verified 10-Lap Performance & ROS 2 Bag Summary

### AutoDRIVE Simulator — 10-Lap Run ([data/autodrive_10laps_times.csv](data/autodrive_10laps_times.csv))
Extracted directly from the recorded live ROS 2 bag (`rosbags/autodrive_10laps_live`):
- **Laps Completed:** `10 / 10` (auto-stopped cleanly after Lap 10)
- **Collisions:** **`0`**
- **Minimum LiDAR Clearance:** **`0.212 m`**
- **Fastest Lap:** **`40.384 s`** (Lap 5)

| Lap | Lap Time (s) | Delta vs. Best (s) | Collisions | Min Clearance (m) |
| :---: | :---: | :---: | :---: | :---: |
| 1 | 43.689 | +3.305 | 0 | 0.212 |
| 2 | 43.120 | +2.736 | 0 | 0.212 |
| 3 | 42.444 | +2.060 | 0 | 0.212 |
| 4 | 40.833 | +0.449 | 0 | 0.212 |
| **5 (Best)** | **40.384** | **BEST** | **0** | **0.212** |
| 6 | 41.624 | +1.240 | 0 | 0.212 |
| 7 | 40.570 | +0.186 | 0 | 0.212 |
| 8 | 41.176 | +0.792 | 0 | 0.212 |
| 9 | 40.478 | +0.094 | 0 | 0.212 |
| 10 | 40.737 | +0.353 | 0 | 0.212 |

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

## 7. Step-by-Step Run, Record & Replay Commands (With Explanations)

### A. Run the 10-Lap Autonomous Race on AutoDRIVE Simulator
Open **3 WSL terminals** + **Windows PowerShell** and run each step in order:

#### 1. WSL Terminal 1 — AutoDRIVE Bridge + TF Broadcaster
```bash
source /opt/ros/humble/setup.bash
export PYTHONPATH="$HOME/autodrive_ws/venv/lib/python3.10/site-packages:$PYTHONPATH"
source ~/autodrive_ws/install/setup.bash
source ~/track3_ws/install/setup.bash
fuser -k 4567/tcp 2>/dev/null || true
ros2 launch autodrive_f1tenth simulator_bringup_headless.launch.py &
ros2 run f1tenth_global_planner sim_tf_broadcaster_node
```
**What each command does:**
- `source /opt/ros/humble/setup.bash` — Loads ROS 2 Humble CLI tools (`ros2`) and core libraries into the shell.
- `export PYTHONPATH=...` — Gives the AutoDRIVE bridge access to its Python virtualenv (`python-socketio`, `gevent`, `flask`).
- `source ~/autodrive_ws/install/setup.bash` & `~/track3_ws/install/setup.bash` — Registers the `autodrive_f1tenth` and `f1tenth_global_planner` ROS 2 packages.
- `fuser -k 4567/tcp` — Frees TCP port `4567` if an old bridge instance is still running (prevents `Address already in use`).
- `ros2 launch autodrive_f1tenth simulator_bringup_headless.launch.py &` — Starts the bidirectional Socket.IO ↔ ROS 2 bridge on port `4567` (headless, without opening RViz).
- `ros2 run f1tenth_global_planner sim_tf_broadcaster_node` — Reads `/autodrive/f1tenth_1/ips` and `/imu` and broadcasts the `map -> f1tenth_1` TF transform at 20 Hz.

#### 2. WSL Terminal 2 — AutoDRIVE PID Controller
```bash
source /opt/ros/humble/setup.bash
python3 code/autodrive_pid_controller.py
```
**What this does:** Launches `AutoDrivePIDController` (`v7`), loads the 450 smoothed waypoints from `waypoints_new_track3/smoothed_path.csv`, computes steering & throttle at 25 Hz, stops immediately on any collision, and automatically stops + saves `data/autodrive_10laps_times.csv` after 10 laps.

#### 3. WSL Terminal 3 — Separate Live Telemetry GUI Window
```bash
source /opt/ros/humble/setup.bash
python3 code/live_telemetry_gui.py
```
**What this does:** Opens a dedicated standalone Tkinter dashboard window showing live **Lap Counter (X/10)**, **Speed (m/s)**, **Current/Best Lap Time**, **Throttle**, **Steering**, **Min LiDAR Clearance**, **Collisions**, and a **Completed Lap Times** table.

#### 4. Windows PowerShell — Launch AutoDRIVE Simulator
```powershell
& "E:\AutoDRIVE_Track3_Windows\AutoDRIVE Simulator.exe" -force-d3d11 -screen-fullscreen 0 -screen-width 1280 -screen-height 720
```
**What each flag does:**
- `-force-d3d11` — Forces Direct3D 11 rendering (prevents Direct3D 12 crashes on older NVIDIA GPUs such as GT 730).
- `-screen-fullscreen 0 -screen-width 1280 -screen-height 720` — Launches in a clean `1280×720` window so you can place it side-by-side with the Telemetry GUI without overlapping.
- In the AutoDRIVE UI: switch camera to **Trackcam**, click **Connect** (`127.0.0.1:4567`), switch to **Autonomous**, and click **Reset**.

---

### B. Record a ROS 2 Bag (Optional WSL Terminal 4)
```bash
source /opt/ros/humble/setup.bash
ros2 bag record -o rosbags/autodrive_10laps_live \
  /autodrive/f1tenth_1/lidar /autodrive/f1tenth_1/ips /autodrive/f1tenth_1/imu \
  /autodrive/f1tenth_1/speed /autodrive/f1tenth_1/throttle_command \
  /autodrive/f1tenth_1/steering_command /tf
```
**What this does:** Records all sensor streams (`lidar`, `ips`, `imu`, `speed`), controller outputs (`throttle_command`, `steering_command`), and transforms (`/tf`) into an SQLite3 ROS 2 bag folder (`rosbags/autodrive_10laps_live`). Press `Ctrl + C` when Lap 10 finishes to flush and close the `.db3` database cleanly.

---

### C. Replay a ROS 2 Bag in RViz2
#### WSL Terminal 1 — Map Server + Static Lidar TF + RViz2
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
**What each command does:**
- `nav2_map_server map_server` — Loads the Track 3 occupancy grid (`Track3_AutoDRIVE_IPS.yaml`) onto `/map`.
- `until ros2 node list ...` — Waits until `/map_server` is fully registered before sending lifecycle commands (prevents `Node not found`).
- `ros2 lifecycle set /map_server configure && activate` — Transitions `map_server` to Active so it publishes the map with `Transient Local` QoS to RViz2.
- `static_transform_publisher 0 0 0.1 0 0 0 f1tenth_1 lidar` — Attaches the `lidar` sensor frame `0.1 m` above `f1tenth_1` so replayed LiDAR points render in RViz2 without TF errors.
- `rviz2 -d ...` — Opens RViz2 pre-configured with Map, Grid, LiDAR, TF, and Smoothed Trajectory displays.

#### WSL Terminal 2 — Inspect & Replay the Bag
```bash
source /opt/ros/humble/setup.bash
ros2 bag info rosbags/autodrive_10laps_live
ros2 bag play rosbags/autodrive_10laps_live --rate 2.0 --read-ahead-queue-size 5000
```
**What each command does:**
- `ros2 bag info` — Prints bag duration, file size, message counts, and topic types.
- `ros2 bag play --rate 2.0 --read-ahead-queue-size 5000` — Replays all recorded topics at 2× speed with a large read-ahead buffer to prevent queue starvation warnings.


---

## Speed

### Controller & Config File Locations
- **PID Controller Node:** `/home/ad/f1tenth_pid_controller/src/f1tenth_pid_controller/f1tenth_pid_controller/pid_controller_node.py` (symlinked at `/home/ad/autodrive_ws/src/f1tenth_pid_controller`)
- **Parameters File:** `/home/ad/f1tenth_pid_controller/src/f1tenth_pid_controller/config/pid_params.yaml`
- **Gap-Follow Controller:** `/home/ad/autodrive_ws/src/f1tenth-gap-follow-autodrive/gap_follow`

### Current Velocity Settings (`pid_params.yaml`)
- `base_speed`: `1.5` m/s (target speed on straights)
- `min_speed`: `0.9` m/s (minimum target speed in curves, scaled by `curvature_gain: 1.2`)
- `max_throttle`: `0.12` (safety throttle ceiling; `0.14` reached `3.58 m/s` on this simulator)
- `throttle_feedforward_per_mps`: `0.06`
- `kp_speed` / `ki_speed` / `kd_speed`: `0.06` / `0.015` / `0.0`

### Procedure to Change the Speed
1. Open the parameters file:
   ```bash
   nano /home/ad/f1tenth_pid_controller/src/f1tenth_pid_controller/config/pid_params.yaml
   ```
2. Update `base_speed` (and `min_speed` if you want faster cornering).
3. If you increase `base_speed` significantly, also raise `max_throttle` (e.g., from `0.12` to `0.14`–`0.20`) so the throttle ceiling does not cap the car's speed.
4. Rebuild (if not using `--symlink-install`) and relaunch the controller:
   ```bash
   cd /home/ad/autodrive_ws
   colcon build --packages-select f1tenth_pid_controller --symlink-install
   ```
   Then restart the controller launch file.
