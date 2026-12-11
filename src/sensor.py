"""Modbus RTU reader for the USB-connected light sensor."""

import minimalmodbus
import serial


class LightSensor:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.instrument = minimalmodbus.Instrument(cfg["port"], cfg["slave_id"])
        s = self.instrument.serial
        s.baudrate = cfg["baudrate"]
        s.bytesize = cfg["bytesize"]
        s.parity = {"N": serial.PARITY_NONE, "E": serial.PARITY_EVEN, "O": serial.PARITY_ODD}[cfg["parity"]]
        s.stopbits = cfg["stopbits"]
        s.timeout = 1
        self.instrument.mode = minimalmodbus.MODE_RTU

    def read_raw_registers(self):
        """Read the configured holding registers and return them as a list of ints."""
        return self.instrument.read_registers(
            registeraddress=self.cfg["register_address"],
            number_of_registers=self.cfg["register_count"],
            functioncode=3,
        )

    def read_value(self) -> float:
        """Read the sensor and return the light value, already scaled."""
        regs = self.read_raw_registers()

        if self.cfg.get("combine") and len(regs) >= 2:
            high, low = (regs[0], regs[1]) if self.cfg.get("byte_order", "big") == "big" else (regs[1], regs[0])
            raw = (high << 16) | low
        else:
            raw = regs[0]

        return raw / self.cfg.get("scale", 1.0)
