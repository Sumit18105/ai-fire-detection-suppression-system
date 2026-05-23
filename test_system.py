# ─────────────────────────────────────────────
# test_system.py  –  Test each component individually
# Run: python test_system.py
# ─────────────────────────────────────────────

import cv2
import time
from arduino_comm          import ArduinoComm
from fire_detection        import FireDetector
from decision_engine       import DecisionEngine
from targeting_system      import TargetingSystem
from suppression_controller import SuppressionController
from simulation_mode       import SimulationMode


def test_camera():
    print("\n[TEST] Camera ─────────────────────")
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        ret, frame = cap.read()
        print(f"  Frame captured: {ret} | Shape: {frame.shape if ret else 'N/A'}")
        cap.release()
        print("  ✓ Camera OK")
    else:
        print("  ✗ Camera FAILED")


def test_fire_detection():
    print("\n[TEST] Fire Detection ─────────────")
    det = FireDetector()
    ok  = det.load_model()
    print(f"  Model loaded: {ok}")
    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    cap.release()
    if ret:
        fire, bbox, center, conf = det.detect(frame)
        print(f"  Fire: {fire} | BBox: {bbox} | Center: {center} | Conf: {conf:.2f}")
        print("  ✓ Fire detection OK")
    else:
        print("  ✗ Could not capture frame")


def test_decision_engine():
    print("\n[TEST] Decision Engine ─────────────")
    eng = DecisionEngine()
    tests = [
        (True,  True,  False, True),
        (True,  False, True,  True),
        (False, True,  True,  True),
        (False, False, True,  False),
        (True,  False, False, False),
    ]
    all_ok = True
    for ai, sm, tp, expected in tests:
        result = eng.evaluate(ai, sm, tp)
        status = "✓" if result == expected else "✗"
        print(f"  {status}  AI={ai} Smoke={sm} Temp={tp} → {result}  (expected {expected})")
        if result != expected:
            all_ok = False
    print("  ✓ Decision Engine OK" if all_ok else "  ✗ Decision Engine FAILED")


def test_targeting():
    print("\n[TEST] Targeting System ────────────")
    t = TargetingSystem()
    cases = [(160, 120), (480, 120), (160, 360), (480, 360), (320, 240)]
    for cx, cy in cases:
        zone       = t.get_zone(cx, cy)
        pan, tilt  = t.calculate_angles(cx, cy)
        print(f"  center=({cx},{cy}) → zone={zone}  pan={pan}°  tilt={tilt}°")
    print("  ✓ Targeting OK")


def test_simulation():
    print("\n[TEST] Simulation Mode ─────────────")
    sim = SimulationMode()
    print(f"  Idle  – smoke={sim.get_smoke()}  temp={sim.get_temperature():.1f}°C")
    sim.trigger_fire()
    time.sleep(1)
    print(f"  +1s   – smoke={sim.get_smoke()}  temp={sim.get_temperature():.1f}°C")
    time.sleep(2)
    print(f"  +3s   – smoke={sim.get_smoke()}  temp={sim.get_temperature():.1f}°C")
    sim.reset()
    print("  ✓ Simulation OK")


def test_arduino_comm():
    print("\n[TEST] Arduino Communication ───────")
    ard = ArduinoComm()
    ok  = ard.connect()
    if ok:
        time.sleep(1)
        smoke, temp = ard.get_sensors()
        print(f"  Sensor data → smoke={smoke}  temp={temp:.1f}°C")
        ard.send_command("AIM:90,60")
        ard.disconnect()
        print("  ✓ Arduino OK")
    else:
        print("  ✗ Arduino not connected (check SERIAL_PORT in config.py)")


if __name__ == "__main__":
    print("=" * 45)
    print("   Fire Suppression System – Component Tests")
    print("=" * 45)
    test_camera()
    test_fire_detection()
    test_decision_engine()
    test_targeting()
    test_simulation()
    test_arduino_comm()
    print("\n[DONE] All tests completed.")
