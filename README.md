# LightWatch

Bare-minimum pipeline: poll a USB (RS485/Modbus RTU) light sensor, and when its
value crosses a threshold, grab a still frame from a PoE CCTV camera over RTSP.

## How it fits together

```
Light sensor --(RS485/Modbus RTU over USB adapter)--> this PC
CCTV camera --(PoE -> LAN)--> this PC, pulled over RTSP
```

## Setup

1. Install Python 3.10+ and the dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Edit `config.yaml`:
   - `sensor.port`: the COM port the RS485-USB adapter shows up as (Device Manager
     > Ports (COM & LPT)). You already confirmed `COM4` / 9600-8-N-1 in QModMaster.
   - `sensor.register_address` / `register_count` / `combine` / `scale`: these
     depend on your specific sensor's register map. Use the raw-register dump
     below to work them out if the defaults don't give sane lux values.
   - `camera.rtsp_url`: your camera's RTSP URL, e.g.
     `rtsp://user:pass@192.168.1.100:554/stream1`. Check the camera's manual or
     its web UI for the exact path - this varies by brand.
   - `threshold.value` / `direction` / `cooldown_seconds`: when to trigger a
     capture, and how often it's allowed to re-trigger while still past threshold.

3. Figure out the sensor's register mapping (one-time):
   ```
   python src/dump_registers.py
   ```
   This prints the raw register values so you can see how they change as the
   light level changes, and derive the right `scale` / `combine` / `byte_order`.

4. Run it:
   ```
   python src/main.py
   ```
   Snapshots land in `snapshots/` as timestamped JPEGs, and activity is logged
   to the console.

## Notes / what's intentionally left out for now

- No retry/reconnect loop for the RTSP stream beyond a single connect attempt
  per trigger - add it once you've confirmed the basic path works end to end.
- No persistence/DB of events - snapshots on disk are the record for now.
- No video clip recording - still JPEG only, per the current requirement.
- Single sensor, single camera. Multi-device support isn't scaffolded yet.
