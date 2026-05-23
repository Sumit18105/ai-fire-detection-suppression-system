# ─────────────────────────────────────────────
# download_model.py  –  Download fire detection model
# Run once: python download_model.py
# ─────────────────────────────────────────────

import os
from ultralytics import YOLO

MODEL_FILE = "fire_model.pt"

if os.path.exists(MODEL_FILE):
    print(f"[✓] Model '{MODEL_FILE}' already exists.")
else:
    print("[*] Downloading YOLOv8n base model as fire_model.pt ...")
    model = YOLO("yolov8n.pt")
    os.rename("yolov8n.pt", MODEL_FILE)
    print(f"[✓] Saved as '{MODEL_FILE}'")
    print()
    print("NOTE: This is a general YOLOv8 model.")
    print("For better fire detection, replace fire_model.pt with a")
    print("fire-trained model from: https://universe.roboflow.com/")
    print("Search 'fire detection YOLOv8' and download the .pt file.")
