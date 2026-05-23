# ─────────────────────────────────────────────
# suppression_controller.py  –  Zone + pump control
# FIXED: blocking time.sleep() calls moved to a background thread
#        so the detection loop is never stalled
# ─────────────────────────────────────────────

import time
import threading
from config import PAN_CENTER, TILT_CENTER


class SuppressionController:
    def __init__(self, arduino_comm):
        self._arduino  = arduino_comm
        self.is_active = False

    def activate(self, zone, pan, tilt):
        if not self.is_active:
            self.is_active = True
            # FIXED: run the timed command sequence in a background thread
            #        so _detection_loop is not blocked
            t = threading.Thread(
                target=self._activate_sequence,
                args=(zone, pan, tilt),
                daemon=True
            )
            t.start()

    def _activate_sequence(self, zone, pan, tilt):
        """Send zone → aim → spray with short delays (runs in its own thread)."""
        self._arduino.send_command(f"ZONE:{zone}")
        time.sleep(0.1)
        self._arduino.send_command(f"AIM:{pan},{tilt}")
        time.sleep(0.3)
        self._arduino.send_command("SPRAY")
        print(f"[Suppression] ACTIVE  zone={zone}  pan={pan}  tilt={tilt}")

    def update_aim(self, pan, tilt):
        if self.is_active:
            self._arduino.send_command(f"AIM:{pan},{tilt}")

    def deactivate(self):
        if self.is_active:
            self._arduino.send_command("STOP")
            self._arduino.send_command(f"AIM:{PAN_CENTER},{TILT_CENTER}")
            self.is_active = False
            print("[Suppression] DEACTIVATED")
