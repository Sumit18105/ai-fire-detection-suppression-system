# fire_detection.py
# FIXED: added warning when model has no 'fire' class (e.g. generic yolov8n.pt)

import cv2
import os
import torch
from ultralytics import YOLO
from config import MODEL_PATH, FIRE_CONFIDENCE, FRAME_WIDTH, FRAME_HEIGHT

FIRE_CLASS_NAME = "fire"


class FireDetector:
    def __init__(self):
        self.model          = None
        self.fire_class_ids = []
        self.fire_detected  = False
        self.fire_bbox      = None
        self.fire_center    = None
        self.confidence     = 0.0
        self.device         = "cuda" if torch.cuda.is_available() else "cpu"

    def load_model(self):
        path = MODEL_PATH if os.path.exists(MODEL_PATH) else "yolov8n.pt"
        try:
            self.model = YOLO(path)

            self.fire_class_ids = [
                idx for idx, name in self.model.names.items()
                if FIRE_CLASS_NAME.lower() in name.lower()
            ]

            print(f"[FireDetector] Model loaded: {path}")
            print(f"[FireDetector] Running on: {self.device.upper()}")
            print(f"[FireDetector] Class names: {self.model.names}")
            print(f"[FireDetector] Fire class IDs: {self.fire_class_ids}")

            # FIXED: warn clearly if no fire class exists in the loaded model
            if not self.fire_class_ids:
                print(
                    "[FireDetector] WARNING: No 'fire' class found in this model.\n"
                    "  AI fire detection is DISABLED.\n"
                    "  Download a fire-trained YOLOv8 model from:\n"
                    "  https://universe.roboflow.com/ (search 'fire detection YOLOv8')\n"
                    "  and replace fire_model.pt with it."
                )

            return True

        except Exception as e:
            print(f"[FireDetector] Model load failed: {e}")
            return False

    def detect(self, frame):
        if self.model is None or not self.fire_class_ids:
            # No model or no fire class — skip detection silently
            self.fire_detected = False
            self.fire_bbox     = None
            self.fire_center   = None
            self.confidence    = 0.0
            return False, None, None, 0.0

        results   = self.model(frame, verbose=False, device=self.device)[0]
        best_conf = 0.0
        best_box  = None

        for box in results.boxes:
            cls_id = int(box.cls[0])
            conf   = float(box.conf[0])

            if cls_id in self.fire_class_ids and conf >= FIRE_CONFIDENCE:
                if conf > best_conf:
                    best_conf = conf
                    best_box  = box.xyxy[0].cpu().numpy().astype(int)

        if best_box is not None:
            x1, y1, x2, y2    = best_box
            cx, cy             = int((x1 + x2) / 2), int((y1 + y2) / 2)
            self.fire_detected = True
            self.fire_bbox     = (x1, y1, x2, y2)
            self.fire_center   = (cx, cy)
            self.confidence    = best_conf
        else:
            self.fire_detected = False
            self.fire_bbox     = None
            self.fire_center   = None
            self.confidence    = 0.0

        return self.fire_detected, self.fire_bbox, self.fire_center, self.confidence

    def annotate(self, frame):
        out = frame.copy()
        if self.fire_detected and self.fire_bbox:
            x1, y1, x2, y2 = self.fire_bbox
            cx, cy          = self.fire_center
            cv2.rectangle(out, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(out, f"FIRE  {self.confidence:.2f}",
                        (x1, max(y1 - 10, 10)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 255), 2)
            cv2.circle(out, (cx, cy), 6, (0, 255, 255), -1)
        return out
