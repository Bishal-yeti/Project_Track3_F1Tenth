# AutoDRIVE F1TENTH — Track 3 (`Track3_F1Tenth`) Autonomous Racing Project

Complete end-to-end autonomous racing pipeline for **Track 3 (`Track3_F1Tenth`, closed-middle-section)** on **AutoDRIVE Simulator** (Windows + WSL2 / Linux) with **ROS 2 Humble**:

1. **SLAM Mapping & Unity Track Customization** (closed middle-island gaps with flush curved barriers, chequered-flag spawn, full overhead `Trackcam`)
2. **Global Path Planning (Dijkstra)** & **Periodic Cubic B-Spline / PCHIP Path Smoothing**
3. **Zero-Lag AutoDRIVE Controller** (Lead-Compensated Pure Pursuit + Yaw-Rate-Error Damping + Quadratic LiDAR Wall-Guard + IPS Speed PID + Collision & 10-Lap Auto-Stop)
4. **Live Telemetry GUI, 10-Lap Videos, and ROS 2 Bag Recordings + Replay**

---

## Quick Download — Ready-to-Run AutoDRIVE Simulator (No Unity Required!)

You do **not** need to install Unity or rebuild the scene. Download the pre-built Windows simulator with **Track 3 (closed-gap curved barriers, chequered-flag spawn, full Trackcam)** already loaded on startup:

- **Download:** [AutoDRIVE_Track3_Windows.zip (336 MB — GitHub Release `v1.0-track3-simulator`)](https://github.com/Bishal-yeti/Project_Track3_F1Tenth/releases/download/v1.0-track3-simulator/AutoDRIVE_Track3_Windows.zip)
- **Run:** Unzip and launch:
  ```powershell
  & ".\AutoDRIVE_Track3_Windows\AutoDRIVE Simulator.exe" -force-d3d11 -screen-fullscreen 0 -screen-width 1280 -screen-height 720
  ```

---

## Repository Structure

```text
Project_Track3_F1Tenth/
├── README.md                                   # Full setup, architecture, results, and run guide
├── start_autodrive_windows.ps1                 # Windows launcher for AutoDRIVE Simulator (D3D11, windowed)
├── start_autodrive_new_track3.sh               # WSL / Linux one-command ROS 2 stack launcher
├── run_with_windows_autodrive.sh               # Legacy ROS 2 bridge + f1tenth_pid_controller launcher
├── Track3_F1Tenth.fbx                          # Official Track 3 3D model (Git LFS)
│
├── code/
│   ├── autodrive_pid_controller.py             # Main AutoDRIVE controller (v7, 10/10 collision-free laps)
│   ├── live_telemetry_gui.py                   # Dedicated Tkinter Live Telemetry Dashboard window
│   ├── live_telemetry_new_track3.py            # Terminal live telemetry monitor
│   ├── autodrive_gym_bridge.py                 # Bridge for F1TENTH Gym simulation
│   ├── lap_monitor.py                          # Automated lap & collision verifier
│   └── config/
│       ├── pid_new_track3.yaml                 # f1tenth_pid_controller parameters
│       ├── ctrl_new_track3.rviz                # RViz2 visualization layout
│       ├── new_track3_sim.yaml                 # F1TENTH Gym simulation config
│       └── track3_slam.yaml                    # slam_toolbox configuration
│
├── maps/
│   ├── Track3_AutoDRIVE_IPS.{pgm,yaml}         # Exact AutoDRIVE IPS-aligned closed-gap map
│   ├── NEW_Track_3.{pgm,yaml,png}              # Scanned closed-gap occupancy grid map
│   └── Track3_F1Tenth.{pgm,yaml}               # Original Track 3 map
│
├── waypoints_new_track3/
│   ├── smoothed_path.csv                       # Periodic cubic B-spline waypoints (450 pts, min_clr=0.25m)
│   ├── raw_path.csv                            # Raw Dijkstra global planner waypoints
│   └── new_track3_waypoints.png                # Visual plot of map, spawn, raw & smoothed waypoints
│
├── unity_track3_scene/
│   └── BuildTrack3Scene.cs                     # Unity Editor script (closed gaps, spawn, Trackcam, builds)
│
├── data/
│   ├── autodrive_10laps_times.csv              # AutoDRIVE Simulator verified 10/10 collision-free laps
│   └── new_track3_10laps_times.csv             # F1TENTH Gym verified 10/10 collision-free laps
│
├── videos/
│   ├── new_track3_10_laps_pid.mp4              # 10-lap run with side-by-side RViz2 & live telemetry (LFS)
│   ├── rosbag_replay_new_track3.mp4            # Side-by-side RViz2 + ros2 bag info/play replay (LFS)
│   ├── new_track3_planning_comparison.png      # Global planning & smoothing comparison plot
│   ├── 01_mapping_slam_track3.mp4              # Stage 1: SLAM mapping video (LFS)
│   ├── 02_path_planning_and_smoothing_track3.mp4 # Stage 2: Planning & smoothing video (LFS)
│   ├── 03_test1_10_laps_no_collision_track3.mp4  # Test 1: 10 laps stability video (LFS)
│   └── 04_test2_fastest_lap_track3.mp4         # Test 2: Fastest lap video (LFS)
│
└── rosbags/
    ├── new_track3_10laps/                      # 10-lap ROS 2 bag recording (Git LFS)
    ├── track3_test1_10laps/                    # Test 1 ROS 2 bag (Git LFS)
    └── track3_test2_fastest_lap/               # Test 2 ROS 2 bag (Git LFS)
```

---

## Full Installation Instructions

### Prerequisites
- **OS:** Windows 10/11 with **WSL2 (Ubuntu 22.04)**, or native **Ubuntu 22.04**
- **ROS 2:** Humble Hawksbill (`ros-humble-desktop`)
- **Git LFS:** Required to pull `.mp4`, `.db3`, and `.fbx` files

### 1. Clone the Repository (with Git LFS)
```bash
sudo apt update && sudo apt install -y git git-lfs python3-tk python3-scipy python3-matplotlib python3-pil
git lfs install
git clone https://github.com/Bishal-yeti/Project_Track3_F1Tenth.git
cd Project_Track3_F1Tenth
git lfs pull
```

### 2. Install ROS 2 Humble & Navigation / SLAM Dependencies
```bash
sudo apt install -y \
  ros-humble-nav2-map-server \
  ros-humble-nav2-lifecycle-manager \
  ros-humble-slam-toolbox \
  ros-humble-tf2-ros \
  ros-humble-rviz2 \
  ros-humble-rosbag2
```

### 3. Install AutoDRIVE ROS 2 Bridge (`autodrive_ws`)
```bash
mkdir -p ~/autodrive_ws/src && cd ~/autodrive_ws/src
git clone https://github.com/AutoDRIVE-Ecosystem/AutoDRIVE-F1TENTH-ROS2.git
cd ~/autodrive_ws
python3 -m venv venv
source venv/bin/activate
pip install python-socketio eventlet gevent gevent-websocket flask attrdict3 pillow
source /opt/ros/humble/setup.bash
colcon build --symlink-install
```

### 4. Build AutoDRIVE Simulator with Custom Track 3 (Unity `2022.3.52f1`)
1. Copy `unity_track3_scene/BuildTrack3Scene.cs` into `<UnityProject>/Assets/Editor/`.
2. Open the AutoDRIVE Unity project in **Unity `2022.3.52f1`**.
3. In the top menu bar, click:
   - **`AutoDRIVE → Fix Spawn (Chequered Flag), Close Gaps & Fix Trackcam`** (places flush yellow curved barriers across both inner-island openings with identical `Barreras_Collider` physics, moves `F1TENTH` onto `Linea_Meta`, and frames the full track in `Trackcam`).
   - **`AutoDRIVE → Reset Car Physics (Smooth & Planted)`** (sets stable `WheelCollider` friction).
   - **`AutoDRIVE → Build Current Scene (Windows)`** → builds `E:\AutoDRIVE_Track3_Windows\AutoDRIVE Simulator.exe`.
   - *(Optional, requires Linux Build Support (Mono) module in Unity)* **`AutoDRIVE → Build Current Scene (Linux)`** → builds `E:\AutoDRIVE_Track3_Linux\AutoDRIVE Simulator.x86_64`.

---

## Waypoints & Path Smoothing

Global waypoints are generated using **Dijkstra** (`robot_radius = 0.30 m`, `centering_weight = 5.0`) on the closed-gap AutoDRIVE IPS-aligned map, then smoothed with a **periodic cubic B-spline** (`450 pts`, `s = 0.2`) verified against the Euclidean distance transform to maintain **≥ 0.250 m** wall clearance at every point around the circuit.

![Track3 Closed-Gap Waypoints](waypoints_new_track3/new_track3_waypoints.png)

---

## Controller Architecture (`code/autodrive_pid_controller.py`)

The controller is specifically engineered for **AutoDRIVE Simulator** over the Windows ↔ WSL2 ROS 2 bridge:

| Component | Implementation | Purpose |
| :--- | :--- | :--- |
| **Zero-Lag QoS** | `KEEP_LAST, depth=1` on `/ips`, `/imu`, `/lidar` | Eliminates multi-second message backlogs so steering always uses the latest pose. |
| **Lead Prediction** | `0.14 s` forward kinematics `(x_p, y_p, yaw_p)` | Cancels WebSocket/bridge latency and prevents straight-line S-weaving. |
| **Pure Pursuit** | Speed-scaled lookahead `L = clip(0.95 + 0.25·v, 0.95, 1.45 m)` | Smooth, centered tracking through both wide straights and tight hairpins. |
| **Yaw-Rate-Error Damping** | `-0.06 · (yaw_rate - v·tan(δ)/L_wb)` | Damps oversteer slides on slippery tires without fighting steady cornering. |
| **Quadratic LiDAR Wall-Guard** | Side cones `[20°, 80°]`, threshold `0.38 m`, quadratic push | Smoothly keeps tires off barriers when close while staying inactive in the center lane. |
| **IPS Speed PID** | Real velocity `v_est = ds/dt` from `/ips`, curvature-aware `v_target ∈ [0.85, 1.25 m/s]` | Maintains steady throttle (`0.026–0.062`) with zero stop-and-go surging. |
| **Safety & Auto-Stop** | Collision latch (`min_clr < 0.14 m`) + 10-lap auto-stop | Immediately zeroes throttle/steering on collision (never pushes through) or after Lap 10/10, and auto-resumes on **Reset**. |

---

## Verified 10-Lap Results

### AutoDRIVE Simulator (Windows + WSL2 Bridge, `autodrive_pid_controller.py`)
Verified in [data/autodrive_10laps_times.csv](data/autodrive_10laps_times.csv): **10 / 10 laps completed**, **0 collisions**, **`min_clearance = 0.201 m`**, **Best Lap = `55.522 s`**, auto-stopped cleanly at Lap 10.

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

### F1TENTH Gym Verification (`NEW_Track_3` Closed-Gap)
Verified in [data/new_track3_10laps_times.csv](data/new_track3_10laps_times.csv) & [videos/new_track3_10_laps_pid.mp4](videos/new_track3_10_laps_pid.mp4): **10 / 10 laps**, **0 collisions**, **`min_clearance = 0.273 m`**, **Best Lap = `41.040 s`**.

---

## How to Run (Windows + WSL2 / Linux)

### 1. Start the ROS 2 Bridge, Controller, and Telemetry GUI (WSL / Linux)
```bash
bash start_autodrive_new_track3.sh
```
*(Or run each component in its own terminal:)*
- **Bridge + TF:**
  ```bash
  source /opt/ros/humble/setup.bash
  export PYTHONPATH="$HOME/autodrive_ws/venv/lib/python3.10/site-packages:$PYTHONPATH"
  source ~/autodrive_ws/install/setup.bash
  source ~/track3_ws/install/setup.bash
  ros2 launch autodrive_f1tenth simulator_bringup_headless.launch.py &
  ros2 run f1tenth_global_planner sim_tf_broadcaster_node
  ```
- **Controller:**
  ```bash
  source /opt/ros/humble/setup.bash
  python3 code/autodrive_pid_controller.py
  ```
- **Separate Live Telemetry GUI Window:**
  ```bash
  source /opt/ros/humble/setup.bash
  python3 code/live_telemetry_gui.py
  ```

### 2. Launch AutoDRIVE Simulator
- **Windows (PowerShell):**
  ```powershell
  .\start_autodrive_windows.ps1
  ```
- **Linux:**
  ```bash
  chmod +x "/path/to/AutoDRIVE Simulator.x86_64"
  "/path/to/AutoDRIVE Simulator.x86_64"
  ```
In the AutoDRIVE Simulator UI: click **Connect** (`127.0.0.1:4567`), switch to **Autonomous**, and click **Reset**.

### 3. Record & Replay a ROS 2 Bag
- **Record:**
  ```bash
  source /opt/ros/humble/setup.bash
  ros2 bag record -o rosbags/my_track3_run \
    /autodrive/f1tenth_1/lidar \
    /autodrive/f1tenth_1/ips \
    /autodrive/f1tenth_1/imu \
    /autodrive/f1tenth_1/speed \
    /autodrive/f1tenth_1/throttle_command \
    /autodrive/f1tenth_1/steering_command \
    /tf /smoothed_path
  ```
- **Replay with RViz2:**
  ```bash
  source /opt/ros/humble/setup.bash
  ros2 run nav2_map_server map_server --ros-args -p yaml_filename:="$(pwd)/maps/NEW_Track_3.yaml" &
  sleep 2
  ros2 lifecycle set /map_server configure && ros2 lifecycle set /map_server activate
  rviz2 -d code/config/ctrl_new_track3.rviz &
  ros2 bag play rosbags/new_track3_10laps
  ```
