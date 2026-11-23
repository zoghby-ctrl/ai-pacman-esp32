"""Bounded USB serial parsing and reconnect handling for protocol v1."""

from dataclasses import dataclass

from serial import Serial, SerialException, SerialTimeoutException

BAUD = 115200
MAX_LINE = 64
COUNTER_MASK = (1 << 32) - 1
PULSE_MS = {"PELLET": 25, "HIT": 140, "WIN": 420, "LOSS": 300}


@dataclass(frozen=True)
class Input:
    direction: str = "N"
    starts: int = 0
    selects: int = 0


class InputDecoder:
    def __init__(self):
        self.line = bytearray()
        self.discard = False
        self.direction = "N"
        self.counters: tuple[int, int] | None = None

    def feed(self, data: bytes) -> tuple[Input, bool]:
        starts = selects = 0
        received = False
        for byte in data:
            if byte == 10:
                if not self.discard:
                    if self.line.rstrip(b"\r") == b"R,1":
                        self.direction = "N"
                        self.counters = None
                    else:
                        packet = self._parse(self.line.rstrip(b"\r"))
                        if packet is not None:
                            received = True
                            direction, start_count, select_count = packet
                            if self.counters is not None:
                                start_delta = (start_count - self.counters[0]) & COUNTER_MASK
                                select_delta = (select_count - self.counters[1]) & COUNTER_MASK
                                if start_delta <= 32 and select_delta <= 32:
                                    starts += start_delta
                                    selects += select_delta
                            self.direction = direction
                            self.counters = (start_count, select_count)
                self.line.clear()
                self.discard = False
            elif not self.discard:
                if len(self.line) == MAX_LINE:
                    self.line.clear()
                    self.discard = True
                else:
                    self.line.append(byte)
        return Input(self.direction, starts, selects), received

    @staticmethod
    def _parse(line: bytes) -> tuple[str, int, int] | None:
        fields = line.split(b",")
        if len(fields) != 5 or fields[:2] != [b"I", b"1"]:
            return None
        direction, start, select = fields[2:]
        if direction not in (b"N", b"U", b"R", b"D", b"L"):
            return None
        if not all(field.isdigit() and len(field) <= 10 for field in (start, select)):
            return None
        starts, selects = int(start), int(select)
        if starts > COUNTER_MASK or selects > COUNTER_MASK:
            return None
        return direction.decode("ascii"), starts, selects


class Controller:
    def __init__(self, port: str | None):
        self.port = port
        self.link: Serial | None = None
        self.decoder = InputDecoder()
        self.connected = False
        self.last_input = 0.0
        self.retry_at = 0.0
        self.next_state = 0.0
        self.last_state: tuple[int, bool] | None = None

    @property
    def status(self) -> str:
        if self.connected:
            return "ESP32 connected"
        if self.port:
            return "Waiting for ESP32 · keyboard active"
        return "Keyboard active"

    def close(self):
        link, self.link = self.link, None
        self.connected = False
        if link is not None:
            link.close()

    def _disconnect(self, now: float):
        self.close()
        self.retry_at = now + 1.0

    def poll(self, now: float) -> Input:
        if self.port is None:
            return Input()
        if self.link is None:
            if now < self.retry_at:
                return Input()
            try:
                self.link = Serial(self.port, BAUD, timeout=0, write_timeout=0.03)
            except (SerialException, OSError):
                self.retry_at = now + 1.0
                return Input()
            self.decoder = InputDecoder()
            self.last_state = None
            self.last_input = now
        try:
            data = self.link.read(min(self.link.in_waiting, 2048))
        except (SerialException, OSError):
            self._disconnect(now)
            return Input()
        inputs, received = self.decoder.feed(data)
        if received:
            self.last_input = now
            self.connected = True
        # Allow the ESP32 USB bridge to reset the board when opening the port.
        if now - self.last_input > (0.6 if self.connected else 3.0):
            self._disconnect(now)
            return Input()
        return inputs if self.connected else Input()

    def _write(self, message: bytes, now: float) -> bool:
        if not self.connected or self.link is None:
            return False
        try:
            return self.link.write(message) == len(message)
        except SerialTimeoutException:
            return False
        except (SerialException, OSError):
            self._disconnect(now)
            return False

    def feedback(self, now: float, algorithm: int, playing: bool, event: str | None):
        state = (algorithm, playing)
        if state != self.last_state or now >= self.next_state:
            if self._write(f"S,1,{algorithm},{int(playing)}\n".encode(), now):
                self.last_state = state
                self.next_state = now + 0.25
        if event in PULSE_MS:
            self._write(f"B,1,{PULSE_MS[event]}\n".encode(), now)
