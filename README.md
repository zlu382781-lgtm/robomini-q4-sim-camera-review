# ROBOMINI 第 4 项准备 · 仿真相机取图验证

[观看 52 秒第四问补充视频](demo/camera_integration_review.mp4) · [虚拟机复测图像](arena_recheck/frame_01.png) · [本次 ROS 采样报告](arena_recheck/frames.json) · [离线采样报告](example/frames.json)

![独立固定相机实时采集到的 RoboMini 场地](arena_recheck/frame_01.png)

本仓库用来检查图像能否从视频文件或 ROS 2 图像话题传到本地 PNG。采样结果记录输入来源、帧序号或消息时间和图像大小。

补充视频先展示从 Windows 内的 VirtualBox Ubuntu 实测保存的三张原图和 ROS 时间戳，再展示离线取帧，最后逐页说明四份历史裁判快照的来源和分数。12 月 13 日的两段新录屏另有可核对的四阶段计分和转段记录，见[四阶段录屏索引](stage_evidence.md#12-月-13-日分阶段录屏索引)。取图实现见 [Python 采样代码](frame_check.py) 和 [Gazebo 环境脚本](run_arena_camera_check.sh)。

| 验证项目 | 状态 |
| --- | --- |
| Windows 离线回放 | 已从虚拟棋盘演示取出 3 帧，分别对应 0、5 和 10 秒 |
| Ubuntu 上的 Gazebo → ROS 2 相机取图 | 已在 Ubuntu 24.04、Gazebo Harmonic 8.15.0 和 ROS 2 Jazzy 上取到 3/3 张 640×480 图像 |
| 四阶段历史仿真 | 有四个阶段的分开试验快照，见[分阶段证据核对](stage_evidence.md) |
| 第 4 项分阶段验收 | 12 月 13 日已有四阶段计分与转段录屏证据。对应完整日志和代码版本待核，考核得分由评审认定 |

实时测试使用官方仓库里的静态 `robomini_field` 场地模型和单独配置的固定相机。该场景仅用于实时图像验证。离线视频是此前渲染的虚拟棋盘对照。两类结果分开保存。

12 月 9 日通过 Windows 连接 VirtualBox 中的 Ubuntu 24.04.5 复测，保存了 3/3 张 640×480 图像，ROS 消息时间戳依次为 0.100、1.000、1.200 秒。三张 PNG 的内容相同，与固定相机拍摄静态场景相符。该结果验证了消息到达和存盘，动态画面表现尚待验证。[先前的 ROS 采样报告](arena_check/frames.json)

## 四阶段历史仿真记录

按《2027 年机甲杯-机器人对抗赛中期考核标准》第 3 页，第 4 项在组委会提供的仿真环境内按阶段计分，每完成一阶段计 10 分，合计 40 分。算法考核提交材料包括展示视频、技术文档和相关 Git 代码，并附仓库地址。

以下分数来自 2026 年 11 月 19 日项目的历史结果快照。固定靶和随机固定靶属于一次裁判进程记录。小能量和大能量属于裁判进程重启后的另一组记录。

| 阶段 | 阶段新增分数 | 当时裁判累计分数 |
| --- | ---: | ---: |
| 固定靶 | 150 | 150 |
| 随机固定靶 | 200 | 350 |
| 小能量 | 250 | 250 |
| 大能量 | 300 | 550 |

两组累计分数应分别解读，表中分数是仿真裁判记录。考核分数由评审按阶段认定。第 3 页未规定必须把各阶段录在同一场，也未规定复测轮数。当前仓库可复现的是下文的取图验证。

[分阶段证据核对](stage_evidence.md)列出了每份源记录、激活数量及录像核验状态，同时保留了小能量的较早一次试验。

固定靶与随机固定靶已分别整理为[第一阶段结果图](stage_receipts/fixed_result_summary.png)和[第二阶段结果图](stage_receipts/random_fixed_result_summary.png)。两张图均来自 11 月 19 日的裁判记录，12 月 13 日的原片时间另见录屏索引。

## 正式展示材料怎么录和核对

1. 先确认评审是否接受有阶段信息的裁判截图或日志，以及是否认可修补版记录。已有认可的原片时，保留原始文件以便核对。
2. 有可录的实际阶段画面时，在 Windows 录屏软件里框住仿真窗口和裁判结果区域。开录前确认阶段名称和结果文字清晰可读。
3. 从显示阶段名称时开始录制，保留运行画面和最终状态或裁判结果。结果显示后留几秒，再结束录制。
4. 回放确认画面能对上阶段和完成结果。保留原片，按“日期－阶段”命名，记录仿真版本和对应裁判材料。
5. 第四问最终提交一份展示视频，可将得到认可的阶段片段依次标注后放在同一份视频里。原始文件按阶段留存，历史快照与现场录屏在字幕中注明来源。

## 复现实测场地取图

在已安装 Gazebo Harmonic、ROS 2 Jazzy、`ros_gz_bridge`、`cv_bridge`、OpenCV 和 Xvfb 的 Ubuntu 上运行。将第一个参数替换为已有 ROBOMINI 仿真目录，第二个参数使用新的输出目录。

```bash
bash run_arena_camera_check.sh ~/robomini_sim arena_run
```

脚本启动独立场景，通过单向 `ros_gz_bridge` 把固定相机图像送到 `/camera/image_raw`，保存三张 PNG、`frames.json` 和运行日志。虚拟机的 EGL 方式未能完成渲染，实测使用 `xvfb-run` 软件渲染。[Gazebo 与 ROS 2 图像桥](https://github.com/gazebosim/ros_gz/tree/ros2/ros_gz_bridge)

## 复现离线示例

在仓库目录内使用装有 OpenCV 的 Python，输入使用[虚拟棋盘视频](demo/virtual_board_replay.mp4)。为避免覆盖上次采集结果，每次使用新输出目录。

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
