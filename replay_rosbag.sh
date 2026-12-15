#!/usr/bin/env bash
set -e
PROJ="/mnt/e/MyFiles/Downloads/leon/Project_Track3_F1Tenth"
BAG="${1:-$PROJ/rosbags/autodrive_10laps_live}"
RATE="${2:-2.0}"

pkill -f "map_server" 2>/dev/null || true
pkill -f "static_transform_publisher" 2>/dev/null || true
sleep 1

source /opt/ros/humble/setup.bash

echo "[1/4] Starting map_server (Track3_AutoDRIVE_IPS.yaml)..."
ros2 run nav2_map_server map_server --ros-args -p yaml_filename:="$PROJ/maps/Track3_AutoDRIVE_IPS.yaml" &
MS_PID=$!

# Permanent fix: wait until /map_server is actually ready instead of fixed sleep 2
echo "Waiting for /map_server node..."
until ros2 node list 2>/dev/null | grep -q "/map_server"; do
  sleep 0.5
done
sleep 0.5
ros2 lifecycle set /map_server configure
ros2 lifecycle set /map_server activate

echo "[2/4] Publishing static TF f1tenth_1 -> lidar..."
ros2 run tf2_ros static_transform_publisher 0 0 0.1 0 0 0 f1tenth_1 lidar &
TF_PID=$!

echo "[3/4] Launching RViz2..."
rviz2 -d "$PROJ/code/config/ctrl_new_track3.rviz" &
RVIZ_PID=$!
sleep 4

echo "[4/4] Replaying bag: $BAG (rate=${RATE}x)"
ros2 bag info "$BAG"
ros2 bag play "$BAG" --rate "$RATE" --read-ahead-queue-size 5000

trap "kill $MS_PID $TF_PID $RVIZ_PID 2>/dev/null || true" EXIT INT TERM
wait $RVIZ_PID 2>/dev/null || true
