# ─────────────────────────────────────────────
# targeting_system.py  –  Zone & servo angle calculator
# ─────────────────────────────────────────────

import numpy as np
from config import (ZONES, FRAME_WIDTH, FRAME_HEIGHT,
                    PAN_MIN, PAN_MAX, PAN_CENTER,
                    TILT_MIN, TILT_MAX, TILT_CENTER)


class TargetingSystem:
    def __init__(self):
        self.current_zone = None
        self.pan_angle    = PAN_CENTER
        self.tilt_angle   = TILT_CENTER

    def get_zone(self, cx, cy):
        for zone_id, (x1, y1, x2, y2) in ZONES.items():
            if x1 <= cx < x2 and y1 <= cy < y2:
                self.current_zone = zone_id
                return zone_id
        self.current_zone = 1   # fallback
        return 1

    def calculate_angles(self, cx, cy):
        """
        Map fire pixel coordinates to servo pan/tilt angles.
        Fire on the left  → pan servo turns left (higher angle).
        Fire at the top   → tilt servo tilts up  (lower angle).
        """
        pan  = int(np.interp(cx, [0, FRAME_WIDTH],  [PAN_MAX,  PAN_MIN]))
        tilt = int(np.interp(cy, [0, FRAME_HEIGHT], [TILT_MIN, TILT_MAX]))

        self.pan_angle  = max(PAN_MIN,  min(PAN_MAX,  pan))
        self.tilt_angle = max(TILT_MIN, min(TILT_MAX, tilt))
        return self.pan_angle, self.tilt_angle

    def reset(self):
        self.current_zone = None
        self.pan_angle    = PAN_CENTER
        self.tilt_angle   = TILT_CENTER
