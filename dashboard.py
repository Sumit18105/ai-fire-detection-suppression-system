# ─────────────────────────────────────────────
# dashboard.py  –  Tkinter real-time monitoring UI
# ─────────────────────────────────────────────

import tkinter as tk
from tkinter import ttk
import threading
import cv2
from PIL import Image, ImageTk


class Dashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Fire Detection & Suppression System")
        self.root.configure(bg="#1a1a2e")
        self.root.geometry("1050x660")
        self.root.resizable(False, False)

        # ── Thread-safe shared state ────────────────────────────────
        self._lock             = threading.Lock()
        self._frame            = None
        self._fire_detected    = False
        self._fire_confirmed   = False
        self._confidence       = 0.0
        self._smoke_value      = 0
        self._temperature      = 0.0
        self._zone             = None
        self._pan              = 90
        self._tilt             = 60
        self._suppression_on   = False
        self._active_signals   = []
        self._status_msg       = "Initializing..."

        self._build_ui()
        self._refresh()     # start the periodic UI loop

    # ── Build all widgets ──────────────────────────────────────────
    def _build_ui(self):
        BG1, BG2 = "#1a1a2e", "#16213e"
        ACC      = "#00b4d8"

        # Title
        tk.Label(self.root, text="🔥 AI Fire Detection & Suppression System",
                 font=("Arial", 15, "bold"), bg=BG1, fg="#e94560"
                 ).pack(pady=(8, 4))

        # ── Main horizontal frame ──────────────────────────────────
        main = tk.Frame(self.root, bg=BG1)
        main.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        # ── Left: video + status ───────────────────────────────────
        left = tk.Frame(main, bg=BG2, bd=2, relief=tk.GROOVE)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        tk.Label(left, text="📷  Live Camera Feed",
                 font=("Arial", 10, "bold"), bg=BG2, fg=ACC
                 ).pack(pady=(6, 2))

        self._video_lbl = tk.Label(left, bg="#000000", width=480, height=360)
        self._video_lbl.pack(padx=6, pady=4)

        self._status_lbl = tk.Label(
            left, text="Status: Initializing...",
            font=("Arial", 10), bg=BG2, fg="#90e0ef",
            wraplength=470, justify=tk.LEFT)
        self._status_lbl.pack(pady=(2, 6), padx=8, anchor="w")

        # ── Right: info panels ─────────────────────────────────────
        right = tk.Frame(main, bg=BG1, width=310)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 0))
        right.pack_propagate(False)

        # Detection panel
        det = self._panel(right, " 🔍  Detection Status ")
        self._lbl_ai    = self._row(det, "AI Detection:",  "NO FIRE")
        self._lbl_conf  = self._row(det, "Confidence:",    "0.00")
        self._lbl_cfm   = self._row(det, "Confirmed:",     "NO")
        self._lbl_sigs  = self._row(det, "Active Signals:","—")

        # Sensor panel
        sen = self._panel(right, " 📡  Sensor Readings ")
        self._lbl_smoke = self._row(sen, "Smoke (ADC):",   "0")
        self._bar_smoke = ttk.Progressbar(sen, length=220, maximum=1023)
        self._bar_smoke.pack(padx=12, pady=(0, 4))
        self._lbl_temp  = self._row(sen, "Temperature:",   "0.0 °C")
        self._bar_temp  = ttk.Progressbar(sen, length=220, maximum=130)
        self._bar_temp.pack(padx=12, pady=(0, 6))

        # Targeting panel
        tgt = self._panel(right, " 🎯  Zone & Targeting ")
        self._lbl_zone  = self._row(tgt, "Fire Zone:",     "—")
        self._lbl_pan   = self._row(tgt, "Pan Angle:",     "90°")
        self._lbl_tilt  = self._row(tgt, "Tilt Angle:",    "60°")

        # Suppression panel
        sup = self._panel(right, " 💧  Suppression ")
        self._lbl_supp  = self._row(sup, "System Status:", "STANDBY")
        self._ind_supp  = tk.Label(sup, text="●  STANDBY",
                                   font=("Arial", 11, "bold"),
                                   bg=BG2, fg="#4caf50")
        self._ind_supp.pack(pady=(2, 8))

    def _panel(self, parent, title):
        f = tk.LabelFrame(parent, text=title,
                          font=("Arial", 9, "bold"),
                          bg="#16213e", fg="#00b4d8", bd=2)
        f.pack(fill=tk.X, padx=6, pady=4)
        return f

    def _row(self, parent, label, default):
        f = tk.Frame(parent, bg="#16213e")
        f.pack(fill=tk.X, padx=10, pady=2)
        tk.Label(f, text=label, font=("Arial", 9), bg="#16213e",
                 fg="#adb5bd", width=16, anchor="w").pack(side=tk.LEFT)
        val = tk.Label(f, text=default, font=("Arial", 9, "bold"),
                       bg="#16213e", fg="#ffffff", anchor="w")
        val.pack(side=tk.LEFT)
        return val

    # ── Update shared state (called from background thread) ────────
    def update(self, frame, fire_detected, fire_confirmed, confidence,
               smoke, temperature, zone, pan, tilt,
               suppression_on, active_signals, status_msg):
        with self._lock:
            self._frame          = frame.copy() if frame is not None else None
            self._fire_detected  = fire_detected
            self._fire_confirmed = fire_confirmed
            self._confidence     = confidence
            self._smoke_value    = smoke
            self._temperature    = temperature
            self._zone           = zone
            self._pan            = pan
            self._tilt           = tilt
            self._suppression_on = suppression_on
            self._active_signals = list(active_signals)
            self._status_msg     = status_msg

    # ── Periodic UI refresh (main thread via after()) ──────────────
    def _refresh(self):
        with self._lock:
            frame          = self._frame
            fire_det       = self._fire_detected
            fire_cfm       = self._fire_confirmed
            conf           = self._confidence
            smoke          = self._smoke_value
            temp           = self._temperature
            zone           = self._zone
            pan            = self._pan
            tilt           = self._tilt
            supp           = self._suppression_on
            sigs           = list(self._active_signals)
            status         = self._status_msg

        # Video
        if frame is not None:
            rgb    = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb    = cv2.resize(rgb, (480, 360))
            img    = Image.fromarray(rgb)
            imgtk  = ImageTk.PhotoImage(image=img)
            self._video_lbl.imgtk = imgtk      # prevent GC
            self._video_lbl.configure(image=imgtk)

        # Detection
        if fire_det:
            self._lbl_ai.config(text="🔥 FIRE DETECTED", fg="#ff4444")
        else:
            self._lbl_ai.config(text="✅ No Fire",        fg="#4caf50")

        self._lbl_conf.config(text=f"{conf:.2f}")

        if fire_cfm:
            self._lbl_cfm.config(text="⚠ YES – CONFIRMED", fg="#ff4444")
        else:
            self._lbl_cfm.config(text="NO",                 fg="#4caf50")

        self._lbl_sigs.config(
            text=", ".join(sigs) if sigs else "—")

        # Sensors
        self._lbl_smoke.config(text=str(smoke))
        self._bar_smoke["value"] = smoke
        self._lbl_temp.config(text=f"{temp:.1f} °C")
        self._bar_temp["value"]  = temp

        # Targeting
        self._lbl_zone.config(text=str(zone) if zone else "—")
        self._lbl_pan.config(text=f"{pan}°")
        self._lbl_tilt.config(text=f"{tilt}°")

        # Suppression
        if supp:
            self._lbl_supp.config(text="ACTIVE",           fg="#ff4444")
            self._ind_supp.config(text="●  SPRAYING 💧",   fg="#ff4444")
        else:
            self._lbl_supp.config(text="STANDBY",          fg="#4caf50")
            self._ind_supp.config(text="●  STANDBY",       fg="#4caf50")

        # Status bar
        self._status_lbl.config(text=f"▶  {status}")

        # Schedule next refresh in 100 ms
        self.root.after(100, self._refresh)
