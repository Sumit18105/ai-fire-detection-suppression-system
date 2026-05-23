# ─────────────────────────────────────────────
# arduino_comm.py  –  Serial communication with Arduino
# ─────────────────────────────────────────────

import serial
import threading
import time
from config import SERIAL_PORT, SERIAL_BAUD


class ArduinoComm:
    def __init__(self):
        self.ser            = None
        self.connected      = False
        self._smoke_value   = 0
        self._temperature   = 0.0
        self._lock          = threading.Lock()
        self._running       = False
        self._read_thread   = None

    def connect(self):
        try:
            self.ser = serial.Serial(SERIAL_PORT, SERIAL_BAUD, timeout=1)
            time.sleep(2)                   # wait for Arduino reset
            self.connected  = True
            self._running   = True
            self._read_thread = threading.Thread(
                target=self._read_loop, daemon=True)
            self._read_thread.start()
            print(f"[Arduino] Connected on {SERIAL_PORT}")
            return True
        except Exception as e:
            print(f"[Arduino] Connection failed: {e}")
            self.connected = False
            return False

    # ── Background reader ──────────────────────────────────────────
    def _read_loop(self):
        while self._running and self.connected:
            try:
                if self.ser and self.ser.in_waiting > 0:
                    raw  = self.ser.readline()
                    line = raw.decode("utf-8", errors="ignore").strip()
                    self._parse(line)
            except Exception as e:
                print(f"[Arduino] Read error: {e}")
                self.connected = False
                break
            time.sleep(0.05)

    def _parse(self, line):
        # Arduino sends:  SENSOR:<smoke>,<temp>
        if line.startswith("SENSOR:"):
            try:
                parts = line[7:].split(",")
                with self._lock:
                    self._smoke_value = int(parts[0])
                    self._temperature = float(parts[1])
            except Exception:
                pass

    # ── Send command to Arduino ────────────────────────────────────
    def send_command(self, cmd):
        if self.connected and self.ser:
            try:
                with self._lock:
                    self.ser.write((cmd + "\n").encode("utf-8"))
                print(f"[Arduino] >> {cmd}")
            except Exception as e:
                print(f"[Arduino] Send error: {e}")

    # ── Read sensor values ─────────────────────────────────────────
    def get_sensors(self):
        with self._lock:
            return self._smoke_value, self._temperature

    def disconnect(self):
        self._running = False
        if self.ser:
            self.ser.close()
        self.connected = False
        print("[Arduino] Disconnected")
