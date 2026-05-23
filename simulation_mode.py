# ─────────────────────────────────────────────
# simulation_mode.py  –  Fake sensor data + static image source
# FIXED: added image simulation so testing doesn't rely on webcam.
#        Call set_test_image("path/to/fire.jpg") to feed a static
#        image instead of live camera frames.
# ─────────────────────────────────────────────

import random
import time
import cv2


class SimulationMode:
    def __init__(self):
        self._fire_active  = False
        self._fire_time    = None
        self._smoke_base   = 80
        self._temp_base    = 27.0

        # ── Image simulation (optional) ────────────────────────────
        self._test_image   = None   # set via set_test_image()
        self._use_image    = False

    # ── Image source ───────────────────────────────────────────────
    def set_test_image(self, image_path):
        """
        Load a static image to use instead of the webcam.
        Call this before starting the system.
        Example: sim.set_test_image("fire_test.jpg")
        """
        img = cv2.imread(image_path)
        if img is None:
            print(f"[Simulation] ERROR: Could not load image: {image_path}")
            self._use_image = False
        else:
            self._test_image = img
            self._use_image  = True
            print(f"[Simulation] ✓ Test image loaded: {image_path}  shape={img.shape}")

    def get_test_frame(self):
        """
        Returns the static test image if set, otherwise None.
        main.py checks this and skips VideoCapture.read() if not None.
        """
        if self._use_image and self._test_image is not None:
            return True, self._test_image.copy()
        return None, None

    def clear_test_image(self):
        """Switch back to live webcam."""
        self._test_image = None
        self._use_image  = False
        print("[Simulation] Test image cleared. Using live camera.")

    # ── Fire trigger ───────────────────────────────────────────────
    def trigger_fire(self):
        self._fire_active = True
        self._fire_time   = time.time()
        print("[Simulation] 🔥 Fire triggered!")

    def reset(self):
        self._fire_active = False
        self._fire_time   = None
        print("[Simulation] Fire cleared.")

    # ── Sensor simulation ──────────────────────────────────────────
    def get_smoke(self):
        if self._fire_active:
            elapsed = time.time() - self._fire_time
            return min(1023, int(self._smoke_base + elapsed * 120))
        return self._smoke_base + random.randint(-15, 15)

    def get_temperature(self):
        if self._fire_active:
            elapsed = time.time() - self._fire_time
            return min(130.0, self._temp_base + elapsed * 6)
        return self._temp_base + random.uniform(-1.0, 1.0)
