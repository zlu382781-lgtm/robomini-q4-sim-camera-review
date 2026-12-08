"""Save image samples and metadata from a local video or a ROS 2 image topic."""

import argparse
import json
import math
import time
from pathlib import Path

import cv2


def read_video(path, stride, limit, save):
    capture = cv2.VideoCapture(str(path))
    try:
        if not capture.isOpened():
            raise ValueError(f"Cannot open video {path}")
        fps = capture.get(cv2.CAP_PROP_FPS)
        index = 0
        recorded = 0
        while recorded < limit:
            ok, frame = capture.read()
            if not ok:
                break
            if index % stride == 0:
                save(frame, {"video_frame_index": index,
                             "source_time_s": round(index / fps, 6) if fps > 0 else None})
                recorded += 1
            index += 1
    finally:
        capture.release()


def read_ros(topic, interval, limit, timeout, save):
    try:
        import rclpy
        from cv_bridge import CvBridge, CvBridgeError
        from rclpy.qos import qos_profile_sensor_data
        from sensor_msgs.msg import Image
    except ImportError as error:
        raise ValueError("ROS mode needs a sourced ROS 2 environment and cv_bridge") from error

    rclpy.init(args=[])
    node = None
    try:
        node = rclpy.create_node("sim_camera_frame_review")
        bridge = CvBridge()
        recorded = 0
        started = time.monotonic()
        next_sample = started

        def on_image(message):
            nonlocal recorded, next_sample
            now = time.monotonic()
            if recorded >= limit or now < next_sample:
                return
            try:
                frame = bridge.imgmsg_to_cv2(message, desired_encoding="bgr8")
            except CvBridgeError as error:
                node.get_logger().warning(f"Could not convert image: {error}")
                return
            timestamp = message.header.stamp
            save(frame, {"ros_stamp_s": timestamp.sec, "ros_stamp_ns": timestamp.nanosec,
                         "elapsed_s": round(now - started, 6)})
            recorded += 1
            next_sample = now + interval

        node.create_subscription(Image, topic, on_image, qos_profile_sensor_data)
        while recorded < limit and rclpy.ok() and time.monotonic() < started + timeout:
            rclpy.spin_once(node, timeout_sec=0.1)
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--video", type=Path)
    source.add_argument("--ros-topic")
    parser.add_argument("--output", type=Path, required=True, help="new or empty output directory")
    parser.add_argument("--count", type=int, default=3)
    parser.add_argument("--stride", type=int, default=1, help="save every Nth video frame")
    parser.add_argument("--interval", type=float, default=0.5, help="seconds between ROS samples")
    parser.add_argument("--timeout", type=float, default=15, help="maximum seconds for ROS sampling")
    args = parser.parse_args()
    if args.count < 1 or args.stride < 1:
        parser.error("count and stride must be positive")
    if not (math.isfinite(args.interval) and args.interval >= 0 and math.isfinite(args.timeout) and args.timeout > 0):
        parser.error("interval must be finite and nonnegative, timeout finite and positive")
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        parser.error(f"Choose an empty output directory: {args.output}")

    frames = []

    def save(frame, metadata):
        name = f"frame_{len(frames) + 1:02d}.png"
        ok, data = cv2.imencode(".png", frame)
        if not ok:
            raise ValueError(f"Cannot encode {name}")
        (args.output / name).write_bytes(data.tobytes())
        height, width = frame.shape[:2]
        frames.append({"file": name, "width": width, "height": height, **metadata})

    try:
        if args.video is not None:
            read_video(args.video, args.stride, args.count, save)
        else:
            read_ros(args.ros_topic, args.interval, args.count, args.timeout, save)
    except ValueError as error:
        parser.error(str(error))

    summary = {"mode": "video" if args.video is not None else "ros",
               "source": str(args.video) if args.video is not None else args.ros_topic,
               "requested_frames": args.count, "captured_frames": len(frames), "frames": frames}
    (args.output / "frames.json").write_text(json.dumps(summary, indent=2) + "\n",
                                             encoding="utf-8", newline="\n")
    print(f"Saved {len(frames)}/{args.count} frames to {args.output}")
    return 0 if len(frames) == args.count else 1


if __name__ == "__main__":
    raise SystemExit(main())
