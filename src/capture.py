"""Grabs a single still frame from the RTSP camera stream and saves it as JPEG."""

import os
from datetime import datetime

import cv2


def capture_snapshot(rtsp_url: str, snapshot_dir: str, connect_timeout_seconds: int = 5) -> str | None:
    os.makedirs(snapshot_dir, exist_ok=True)

    cap = cv2.VideoCapture(rtsp_url)
    cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, connect_timeout_seconds * 1000)

    if not cap.isOpened():
        cap.release()
        return None

    ok, frame = cap.read()
    cap.release()

    if not ok or frame is None:
        return None

    filename = datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".jpg"
    path = os.path.join(snapshot_dir, filename)
    cv2.imwrite(path, frame)
    return path
