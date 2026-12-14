#!/usr/bin/env bash
set -e
PROJ="/mnt/e/MyFiles/Downloads/leon/Project_Track3_F1Tenth"

fuser -k 4567/tcp 2>/dev/null || true
pkill -9 -f autodrive_incoming_bridge 2>/dev/null || true
pkill -9 -f autodrive_outgoing_bridge 2>/dev/null || true
pkill -9 -f sim_tf_broadcaster_node 2>/dev/null || true
pkill -9 -f pid_controller_node 2>/dev/null || true
pkill -9 -f live_telemetry_gui 2>/dev/null || true
sleep 1

source /opt/ros/humble/setup.bash
export PYTHONPATH="$HOME/autodrive_ws/venv/lib/python3.10/site-packages:$PYTHONPATH"
source ~/autodrive_ws/install/setup.bash
source ~/track3_ws/install/setup.bash

echo "[1/4] Starting AutoDRIVE ROS 2 Bridge (port 4567)..."
ros2 launch autodrive_f1tenth simulator_bringup_headless.launch.py > /tmp/ad_bridge.log 2>&1 &
P1=$!
sleep 3

echo "[2/4] Starting sim_tf_broadcaster_node (map -> f1tenth_1)..."
ros2 run f1tenth_global_planner sim_tf_broadcaster_node > /tmp/ad_tf.log 2>&1 &
P2=$!
sleep 1

echo "[3/4] Starting AutoDRIVE PID Controller (v6: zero-collision 10-lap auto-stop)..."
python3 "$PROJ/code/autodrive_pid_controller.py" > /tmp/ad_ctrl.log 2>&1 &
P3=$!
sleep 1

echo "[4/4] Starting Live Telemetry GUI Window..."
python3 "$PROJ/code/live_telemetry_gui.py" > /tmp/ad_gui.log 2>&1 &
P4=$!

echo "=== All ROS 2 nodes started! Press Ctrl+C to stop. ==="
trap "kill $P1 $P2 $P3 $P4 2>/dev/null || true" EXIT INT TERM
wait
