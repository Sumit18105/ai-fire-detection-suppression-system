# diagnose_voice.py
# Place in C:\Sumit\hackathon\fire_suppression_system\
# Run: python diagnose_voice.py

import sys, threading, queue

print("=" * 50)
print(f"  Python: {sys.version}")
print(f"  Platform: {sys.platform}")
print("=" * 50)

print("\n[1] Importing pyttsx3...")
try:
    import pyttsx3
    print("  OK")
except ImportError as e:
    print(f"  FAIL: {e}")
    print("  Fix: pip install pyttsx3")
    sys.exit(1)

print("\n[2] pyttsx3.init()...")
try:
    engine = pyttsx3.init()
    print("  OK")
except Exception as e:
    print(f"  FAIL: {e}")
    sys.exit(1)

print("\n[3] Voices available:")
try:
    voices = engine.getProperty("voices")
    if not voices:
        print("  NONE FOUND - go to Settings > Time & Language > Speech > Add a voice")
    else:
        for v in voices:
            print(f"  - {v.name}")
except Exception as e:
    print(f"  FAIL: {e}")

print("\n[4] Speaking on MAIN thread (listen for audio)...")
try:
    engine.say("Main thread test.")
    engine.runAndWait()
    print("  OK")
except Exception as e:
    print(f"  FAIL: {e}")

print("\n[5] Speaking from worker thread...")
q, result = queue.Queue(), {}
def worker():
    try:
        e2 = pyttsx3.init()
        e2.say(q.get(timeout=5))
        e2.runAndWait()
        result["ok"] = True
    except Exception as ex:
        result["error"] = str(ex)
t = threading.Thread(target=worker, daemon=True)
t.start(); q.put("Worker thread test."); t.join(timeout=10)
if result.get("ok"): print("  OK")
elif result.get("error"): print(f"  FAIL: {result['error']}")
else: print("  FAIL: timed out silently")

print("\n[6] win32com SAPI...")
try:
    import win32com.client
    win32com.client.Dispatch("SAPI.SpVoice").Speak("SAPI test.")
    print("  OK - win32com works")
except ImportError:
    print("  NOT AVAILABLE - fix: pip install pywin32")
except Exception as e:
    print(f"  FAIL: {e}")

print("\n" + "=" * 50)
print("  Paste the full output for a fix.")
print("=" * 50)
