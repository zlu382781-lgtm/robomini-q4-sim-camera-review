# ROBOMINI 第 4 项准备 · 仿真相机取图验证

[Gazebo 场地取图](arena_check/frame_01.png) · [ROS 采样报告](arena_check/frames.json) · [离线回放输入](demo/virtual_board_replay.mp4)

![独立固定相机实时采集到的 RoboMini 场地](arena_check/frame_01.png)

本仓库用来检查图像能否从视频文件或 ROS 2 图像话题传到本地 PNG。采样结果记录输入来源、帧序号或消息时间和图像大小。

| 验证项目 | 状态 |
| --- | --- |
| Windows 离线回放 | 已从虚拟棋盘演示取出 3 帧，分别对应 0、5 和 10 秒 |
| Ubuntu 上的 Gazebo → ROS 2 相机取图 | 已在 Ubuntu 24.04、Gazebo Harmonic 8.15.0 和 ROS 2 Jazzy 上取到 3/3 张 640×480 图像 |
| 完整比赛世界的相机和命中 | 尚未在完整比赛世界验收。没有四阶段命中记录 |

实时测试使用官方仓库里的静态 `robomini_field` 场地模型和单独配置的固定相机。该场景仅用于实时图像验证。离线视频是此前渲染的虚拟棋盘对照。两类结果分开保存。

## 复现实测场地取图

在已安装 Gazebo Harmonic、ROS 2 Jazzy、`ros_gz_bridge`、`cv_bridge`、OpenCV 和 Xvfb 的 Ubuntu 上运行。将第一个参数替换为已有 ROBOMINI 仿真目录，第二个参数使用新的输出目录。

```bash
bash run_arena_camera_check.sh ~/robomini_sim arena_run
```

脚本启动独立场景，通过单向 `ros_gz_bridge` 把固定相机图像送到 `/camera/image_raw`，保存三张 PNG、`frames.json` 和运行日志。虚拟机的 EGL 方式未能完成渲染，实测使用 `xvfb-run` 软件渲染。[Gazebo 与 ROS 2 图像桥](https://github.com/gazebosim/ros_gz/tree/ros2/ros_gz_bridge)

## 复现离线示例

在仓库目录内使用装有 OpenCV 的 Python。为避免覆盖上次采集结果，每次使用新输出目录。

```text
python -m pip install -r requirements.txt
python frame_check.py --video demo/virtual_board_replay.mp4 --stride 75 --count 3 --output reproduced
```

## 在已运行的官方仿真中检查原图

使用 Ubuntu 24.04、ROS 2 Jazzy 和系统 Python。需要已有 `cv_bridge` 和 OpenCV。官方仿真的图像源见 [ROBOMINI 仿真仓库](https://github.com/tianze-dev/robomini_sim)。

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic list
/usr/bin/python3 frame_check.py --ros-topic /camera/image_raw --count 3 --output live_check
```

在 `ros2 topic list` 中找到 `/camera/image_raw` 后进行取帧。若缺少 Python 依赖，已配置 ROS 2 Jazzy 软件源的系统可以安装 `ros-jazzy-cv-bridge` 和 `python3-opencv`。运行后检查 `live_check/frames.json` 和三张 PNG。该命令只订阅图像话题。
