# ROBOMINI 第 4 项准备 · 仿真相机取图验证

[离线输入视频](demo/virtual_board_replay.mp4) · [取出的示例帧](example/frame_03.png) · [采样结果](example/frames.json)

本仓库用来检查图像能否从视频文件或 ROS 2 图像话题传到本地 PNG。采样结果记录输入来源、帧序号或消息时间和图像大小。

| 验证项目 | 状态 |
| --- | --- |
| Windows 离线回放 | 已从虚拟棋盘演示取出 3 帧，分别对应 0、5 和 10 秒 |
| 官方仿真的原始图像话题 | 已准备只读采集脚本，待在 Ubuntu 24.04 的 ROS 2 Jazzy 仿真环境实测 |
| 官方仿真命中 | 不在当前验证范围，未记录任何阶段命中结果 |

虚拟棋盘视频是单独渲染的离线样例，三个画面取自不同视角。这个仓库展示图像采集准备，不能作为第四项四阶段考核已完成的证明。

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
