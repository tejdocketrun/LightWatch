"""LightWatch: poll a Modbus RTU light sensor, and when it crosses a threshold,
grab a snapshot from an RTSP camera.
"""

import logging
import time
from pathlib import Path

import yaml

from capture import capture_snapshot
from sensor import LightSensor

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"


def load_config() -> dict:
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)


def crossed_threshold(value: float, threshold: float, direction: str) -> bool:
    if direction == "below":
        return value < threshold
    if direction == "above":
        return value > threshold
    raise ValueError(f"Unknown threshold direction: {direction}")


def main():
    cfg = load_config()
    logging.basicConfig(
        level=getattr(logging, cfg["logging"]["level"].upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    log = logging.getLogger("lightwatch")

    sensor = LightSensor(cfg["sensor"])
    threshold_cfg = cfg["threshold"]
    camera_cfg = cfg["camera"]

    was_past_threshold = False
    last_capture_time = 0.0

    log.info("LightWatch started. Polling sensor on %s every %.1fs.",
             cfg["sensor"]["port"], cfg["sensor"]["poll_interval_seconds"])

    while True:
        try:
            value = sensor.read_value()
            past_threshold = crossed_threshold(value, threshold_cfg["value"], threshold_cfg["direction"])
            log.debug("Light value: %s (past_threshold=%s)", value, past_threshold)

            now = time.time()
            just_crossed = past_threshold and not was_past_threshold
            cooldown_elapsed = (now - last_capture_time) >= threshold_cfg["cooldown_seconds"]

            if past_threshold and (just_crossed or cooldown_elapsed):
                log.info("Threshold crossed (value=%s). Capturing snapshot...", value)
                path = capture_snapshot(
                    camera_cfg["rtsp_url"],
                    camera_cfg["snapshot_dir"],
                    camera_cfg["connect_timeout_seconds"],
                )
                if path:
                    log.info("Snapshot saved: %s", path)
                    last_capture_time = now
                else:
                    log.error("Failed to capture snapshot from RTSP stream.")

            was_past_threshold = past_threshold

        except Exception as exc:
            log.error("Error during poll cycle: %s", exc)

        time.sleep(cfg["sensor"]["poll_interval_seconds"])


if __name__ == "__main__":
    main()
