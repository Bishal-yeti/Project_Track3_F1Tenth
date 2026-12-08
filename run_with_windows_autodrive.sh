#!/usr/bin/env bash
set -e
OUT="/mnt/e/MyFiles/Downloads/leon/Project_Track3_F1Tenth"
MODE="${1:-test1}" # test1 (10 laps) or test2 (fastest lap)

source /opt/ros/humble/setup.bash
export PYTHONPATH="$HOME/autodrive_ws/venv/lib/python3.10/site-packages:$PYTHONPATH"
source ~/autodrive_ws/install/setup.bash
source ~/track3_ws/install/setup.bash

echo "=== Starting AutoDRIVE ROS 2 Bridge (listening on port 4567) ==="
ros2 launch autodrive_f1tenth simulator_bringup_rviz.launch.py &
BRIDGE_PID=$!
sleep 3

if [ "$MODE" = "test2" ]; then
    PARAM_FILE="$OUT/code/config/pid_test2.yaml"
else
    PARAM_FILE="$OUT/code/config/pid_test1.yaml"
fi

echo "=== Starting f1tenth_pid_controller ($MODE) ==="
echo "Now launch E:\\AutoDRIVE_Track3_Windows\\AutoDRIVE Simulator.exe on Windows!"
ros2 run f1tenth_pid_controller pid_controller_node --ros-args --params-file "$PARAM_FILE"

kill $BRIDGE_PID 2>/dev/null || true
