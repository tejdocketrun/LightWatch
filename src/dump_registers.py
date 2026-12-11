"""One-off helper: continuously print raw Modbus register values from the
light sensor, so you can work out which register(s) hold the light value,
and what scale/combine settings to put in config.yaml.

Run this while shining/blocking light at the sensor and watch the numbers
change.
"""

import time
from pathlib import Path

import yaml

from sensor import LightSensor

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"


def main():
    with open(CONFIG_PATH, "r") as f:
        cfg = yaml.safe_load(f)

    sensor = LightSensor(cfg["sensor"])

    print("Reading raw registers. Ctrl+C to stop.")
    while True:
        try:
            regs = sensor.read_raw_registers()
            print(f"raw registers: {regs}")
        except Exception as exc:
            print(f"read error: {exc}")
        time.sleep(1)


if __name__ == "__main__":
    main()
