# ─────────────────────────────────────────────
# main.py  –  Entry point. Run this file.
# ─────────────────────────────────────────────

import cv2
import time
import threading
import tkinter as tk

from config               import (CAMERA_INDEX, CAMERA_SOURCE,
                                  FRAME_WIDTH, FRAME_HEIGHT, SIMULATION_MODE,
                                  PAN_CENTER, TILT_CENTER, SMOKE_THRESHOLD, 
                                  TEMP_THRESHOLD, IP_WEBCAM_URL)
from arduino_comm         import ArduinoComm
from fire_detection       import FireDetector
from sensor_module        import SensorModule
from decision_engine      import DecisionEngine
from targeting_system     import TargetingSystem
from suppression_controller import SuppressionController
from voice_alert          import VoiceAlert
from simulation_mode      import SimulationMode
from dashboard            import Dashboard


class FireSuppressionSystem:

    ALERT_COOLDOWN = 6      # seconds between voice alerts

    def __init__(self):
        self._arduino       = ArduinoComm()
        self._detector      = FireDetector()
        self._sensors       = SensorModule(self._arduino)
        self._engine        = DecisionEngine()
        self._targeting     = TargetingSystem()
        self._suppression   = SuppressionController(self._arduino)
        self._voice         = VoiceAlert()
        self._sim           = SimulationMode() if SIMULATION_MODE else None

        self.dashboard      = None
        self._cap           = None
        self._running       = False
        self._det_thread    = None
        self._last_alert    = 0.0
        self._last_warning  = 0.0   # cooldown for 1-signal early warnings

    # ── Initialization ─────────────────────────────────────────────
    def initialize(self):
        print("[System] Starting initialization...")

        ok_model = self._detector.load_model()
        if not ok_model:
            print("[System] WARNING: Model not loaded. Detection disabled.")

        if not SIMULATION_MODE:
            if not self._arduino.connect():
                print("[System] WARNING: Arduino not found. Switching to simulation.")
                self._sim = SimulationMode()

        # FIXED: only open webcam if sim is NOT using a static test image
        need_camera = True
        if self._sim and self._sim._use_image:
            print("[System] Simulation image mode — webcam will not be used.")
            need_camera = False

        if need_camera:
            # Open camera based on CAMERA_SOURCE set in config.py
            # "ip_webcam" → connects to phone IP Webcam app via URL
            # "webcam"    → opens local webcam by index number
            if CAMERA_SOURCE == "ip_webcam":
                print(f"[System] Connecting to IP Webcam: {IP_WEBCAM_URL}")
                self._cap = cv2.VideoCapture(IP_WEBCAM_URL)
            else:
                print(f"[System] Opening webcam index: {CAMERA_INDEX}")
                self._cap = cv2.VideoCapture(CAMERA_INDEX)

            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_WIDTH)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
            if not self._cap.isOpened():
                if CAMERA_SOURCE == "ip_webcam":
                    print("[System] ERROR: Cannot connect to IP Webcam.")
                    print(f"  → Make sure phone and PC are on same WiFi.")
                    print(f"  → Check IP_WEBCAM_URL in config.py: {IP_WEBCAM_URL}")
                    print(f"  → Make sure IP Webcam app is running on phone.")
                else:
                    print("[System] ERROR: Cannot open webcam. Exiting.")
                return False

        print("[System] Initialization complete ✓")
        return True

    # ── Start background detection thread ─────────────────────────
    def start(self):
        self._running    = True
        self._det_thread = threading.Thread(
            target=self._detection_loop, daemon=True)
        self._det_thread.start()

    # ── Read the next frame (camera OR static test image) ──────────
    def _get_frame(self):
        """
        FIXED: In simulation image mode, return the static test image
        repeatedly instead of reading from the webcam.
        This prevents random detections from whatever the webcam sees.
        """
        if self._sim:
            ok, img = self._sim.get_test_frame()
            if ok:
                return True, img

        # Fall back to live webcam
        if self._cap:
            return self._cap.read()

        return False, None

    # ── Main detection & control loop ─────────────────────────────
    def _detection_loop(self):
        while self._running:
            ret, frame = self._get_frame()      # FIXED: uses image or camera
            if not ret or frame is None:
                time.sleep(0.05)
                continue

            # ── 1. AI fire detection ───────────────────────────────
            fire_det, bbox, center, conf = self._detector.detect(frame)

            # ── 2. Sensor readings ─────────────────────────────────
            if self._sim:
                smoke = self._sim.get_smoke()
                temp  = self._sim.get_temperature()
            else:
                self._sensors.update()
                smoke, temp = self._sensors.get_readings()

            # ── 3. Decision engine ─────────────────────────────────
            fire_confirmed = self._engine.evaluate(
                fire_det,
                smoke > SMOKE_THRESHOLD,
                temp  > TEMP_THRESHOLD
            )
            _, active_sigs = self._engine.status()

            # ── 3b. Early warning — speak on ANY single signal ─────
            # Gives an audio heads-up before 2-of-3 confirmation.
            # Uses a separate cooldown so it doesn't block the main alert.
            if not fire_confirmed and len(active_sigs) == 1:
                self._early_warning(active_sigs[0])

            # ── 4. Targeting & suppression ─────────────────────────
            zone = self._targeting.current_zone
            pan  = self._targeting.pan_angle
            tilt = self._targeting.tilt_angle

            if fire_confirmed:
                if center:
                    cx, cy    = center
                    zone      = self._targeting.get_zone(cx, cy)
                    pan, tilt = self._targeting.calculate_angles(cx, cy)

                    if not self._suppression.is_active:
                        self._suppression.activate(zone, pan, tilt)
                        self._alert(zone)
                    else:
                        self._suppression.update_aim(pan, tilt)

                else:
                    # No visual center — hold last known position
                    if not self._suppression.is_active and zone is not None:
                        self._suppression.activate(zone, pan, tilt)
                        self._alert(zone)

                status_msg = f"🔥 FIRE CONFIRMED – Zone {zone}! Suppressing..."
            else:
                if self._suppression.is_active:
                    self._suppression.deactivate()
                    self._targeting.reset()
                    self._voice.speak("Fire suppressed. Returning to standby.")
                    status_msg = "Fire suppressed. Monitoring..."
                elif len(active_sigs) == 1:
                    status_msg = f"⚠ Early warning: {active_sigs[0]} triggered. Monitoring..."
                else:
                    status_msg = "Monitoring environment..."

            # ── 5. Annotate frame ──────────────────────────────────
            annotated = self._detector.annotate(frame)
            self._draw_overlay(annotated, smoke, temp, zone, fire_confirmed)

            # ── 6. Push to dashboard ───────────────────────────────
            if self.dashboard:
                self.dashboard.update(
                    frame          = annotated,
                    fire_detected  = fire_det,
                    fire_confirmed = fire_confirmed,
                    confidence     = conf,
                    smoke          = smoke,
                    temperature    = temp,
                    zone           = zone,
                    pan            = pan,
                    tilt           = tilt,
                    suppression_on = self._suppression.is_active,
                    active_signals = active_sigs,
                    status_msg     = status_msg,
                )

            time.sleep(0.03)    # ~30 FPS cap

    def _alert(self, zone):
        now = time.time()
        if now - self._last_alert > self.ALERT_COOLDOWN:
            self._last_alert = now
            self._voice.speak(
                f"Warning. Fire detected in zone {zone}. "
                "Activating fire suppression system."
            )

    def _early_warning(self, signal_name):
        """
        Spoken early warning when exactly 1-of-3 signals triggers.
        Says which sensor detected something so the user can investigate.
        Has its own cooldown (20s) — longer than main alert to avoid spam.
        """
        now = time.time()
        if now - self._last_warning > 20:
            self._last_warning = now
            # Build a natural message per signal type
            if signal_name == "AI Vision":
                msg = "Attention. Camera has detected a possible fire. Please check the area."
            elif signal_name == "Smoke":
                msg = "Attention. Smoke detected. Possible fire. Please check the area."
            elif signal_name == "Temperature":
                msg = "Attention. High temperature detected. Possible fire. Please check the area."
            else:
                msg = f"Attention. {signal_name} alert triggered. Please check the area."
            self._voice.speak(msg)

    def _draw_overlay(self, frame, smoke, temp, zone, confirmed):
        h, w = frame.shape[:2]
        bar  = frame.copy()
        cv2.rectangle(bar, (0, 0), (w, 36), (0, 0, 0), -1)
        cv2.addWeighted(bar, 0.6, frame, 0.4, 0, frame)
        color = (0, 0, 255) if confirmed else (255, 255, 255)
        cv2.putText(
            frame,
            f"Smoke: {smoke}  Temp: {temp:.1f}C  Zone: {zone or '--'}",
            (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 1
        )

    # ── Shutdown ───────────────────────────────────────────────────
    def stop(self):
        self._running = False
        if self._cap:
            self._cap.release()
        self._suppression.deactivate()
        self._arduino.disconnect()
        self._voice.stop()          # cleanly shut down speech thread
        print("[System] Shutdown complete.")


# ── Entry point ────────────────────────────────────────────────────
def main():
    system = FireSuppressionSystem()

    # ── SIMULATION IMAGE MODE ──────────────────────────────────────
    # To test with a static image instead of the webcam, uncomment:
    # system._sim.set_test_image("fire_test.jpg")
    # ──────────────────────────────────────────────────────────────

    if not system.initialize():
        return

    root      = tk.Tk()
    dashboard = Dashboard(root)
    system.dashboard = dashboard

    system.start()

    # ── SIMULATION KEYBOARD CONTROLS ──────────────────────────────
    # Press F  → trigger simulated fire  (raises smoke + temp)
    # Press R  → reset / clear fire
    # Press T  → speak a test alert RIGHT NOW (tests voice directly)
    # These only work when SIMULATION_MODE = True in config.py
    if SIMULATION_MODE and system._sim:
        def on_key(event):
            key = event.keysym.upper()
            if key == "F":
                system._sim.trigger_fire()
                print("[KEY] Fire triggered — smoke+temp rising...")
            elif key == "R":
                system._sim.reset()
                print("[KEY] Simulation reset.")
            elif key == "T":
                system._voice.speak(
                    "Test alert. Fire detected in zone 1. "
                    "Activating suppression system."
                )
                print("[KEY] Test speech queued.")
        root.bind("<Key>", on_key)
        print("\n[Sim Controls]  F = trigger fire  |  R = reset  |  T = test voice\n")
    # ──────────────────────────────────────────────────────────────

    def on_close():
        system.stop()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)

    try:
        root.mainloop()
    except KeyboardInterrupt:
        system.stop()


if __name__ == "__main__":
    main()

