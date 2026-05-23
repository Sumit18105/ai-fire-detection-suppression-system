# ─────────────────────────────────────────────
# voice_alert.py
#
# KEY FIX: win32com requires CoInitialize() to be called at the
# START of every thread that uses COM objects on Windows.
# Without it, Dispatch("SAPI.SpVoice") silently fails or hangs.
# ─────────────────────────────────────────────

import threading
import queue


class VoiceAlert:
    def __init__(self):
        self._queue  = queue.Queue()
        self._thread = threading.Thread(target=self._worker, daemon=False)
        self._thread.start()

    def speak(self, text):
        """Non-blocking. Drops message if one is already queued."""
        if self._queue.empty():
            self._queue.put(text)

    def stop(self):
        """Shut down cleanly — call this in system.stop()."""
        self._queue.put(None)
        self._thread.join(timeout=5)

    def _worker(self):
        # ── CRITICAL: initialize COM for this thread on Windows ───
        try:
            import pythoncom
            pythoncom.CoInitialize()
        except ImportError:
            pass  # pywin32 auto-handles in some versions — safe to skip

        # ── Try win32com SAPI first (confirmed on this machine) ────
        speaker = None
        try:
            import win32com.client
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            speaker.Rate   = 0
            speaker.Volume = 100
            print("[VoiceAlert] Ready — using Windows SAPI")
        except Exception as e:
            print(f"[VoiceAlert] win32com failed: {e}")

        # ── Fallback: pyttsx3 ──────────────────────────────────────
        engine = None
        if speaker is None:
            try:
                import pyttsx3
                engine = pyttsx3.init()
                engine.setProperty("rate",   150)
                engine.setProperty("volume", 1.0)
                print("[VoiceAlert] Ready — using pyttsx3")
            except Exception as e:
                print(f"[VoiceAlert] pyttsx3 failed: {e}")

        if speaker is None and engine is None:
            print("[VoiceAlert] No TTS engine — alerts will print only.")

        # ── Message loop ───────────────────────────────────────────
        while True:
            text = self._queue.get()
            if text is None:        # shutdown sentinel
                break

            if speaker:
                try:
                    speaker.Speak(text)
                    continue
                except Exception as e:
                    print(f"[VoiceAlert] SAPI error: {e}")

            if engine:
                try:
                    engine.say(text)
                    engine.runAndWait()
                    continue
                except Exception as e:
                    print(f"[VoiceAlert] pyttsx3 error: {e}")

            # print fallback
            print(f"\n🔊 ALERT: {text}\n")
