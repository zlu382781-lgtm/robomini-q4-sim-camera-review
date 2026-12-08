#!/usr/bin/env bash
set -eo pipefail

if [[ $# != 2 ]]; then
    echo 'Usage: bash run_arena_camera_check.sh ROBOMINI_SIM_DIR NEW_OUTPUT_DIR' >&2
    exit 2
fi

project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
sim_dir=$(cd -- "$1" && pwd)
output_dir=$2
test -f "$sim_dir/assets/models/robomini_field/model.sdf"
mkdir -- "$output_dir"

source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=68
export GZ_PARTITION="arena_camera_review_${USER}_$$"
export GZ_SIM_RESOURCE_PATH="$sim_dir/assets/models"
export LIBGL_ALWAYS_SOFTWARE=1

bridge_bin="$(ros2 pkg prefix ros_gz_bridge)/lib/ros_gz_bridge/parameter_bridge"
gz_pid=
bridge_pid=
cleanup() {
    if [[ -n $bridge_pid ]]; then kill -- "-$bridge_pid" 2>/dev/null || true; fi
    if [[ -n $gz_pid ]]; then kill -- "-$gz_pid" 2>/dev/null || true; fi
    wait 2>/dev/null || true
}
trap cleanup EXIT

setsid xvfb-run -a -s '-screen 0 1280x720x24' gz sim -s -r "$project_dir/arena_camera_check.sdf" > "$output_dir/gazebo.log" 2>&1 &
gz_pid=$!
setsid "$bridge_bin" '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image' > "$output_dir/bridge.log" 2>&1 &
bridge_pid=$!

/usr/bin/python3 "$project_dir/frame_check.py" --ros-topic /camera/image_raw --count 3 --timeout 40 --output "$output_dir/frames"
