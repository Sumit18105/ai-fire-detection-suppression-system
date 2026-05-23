# 🔥 AI-Based Fire Detection and Suppression System

## Overview
This project is an intelligent fire safety system that combines computer vision and multiple sensors to detect and suppress fire automatically.

## Features
- 🔍 AI-based fire detection using camera
- 🌡️ Temperature sensor integration
- 💨 Smoke detection module
- ✅ 2-out-of-3 confirmation logic to reduce false positives
- 🎯 Targeted fire suppression (radius-based control)
- 🤖 Decision engine for smart response
- 🖥️ Simulation mode + Real-time camera mode

## Modules
- fire_detection.py
- sensor_module.py
- decision_engine.py
- suppression_control.py
- simulation_model.py
- dashboard.py

## How It Works
1. Camera detects fire using AI model
2. Sensors (smoke + temperature) validate the detection
3. Decision engine confirms fire (2/3 logic)
4. Suppression system activates in targeted zone
5. System stops automatically after fire is controlled

## Tech Stack
- Python
- OpenCV
- NumPy
- Machine Learning Model (.pt)

## Future Improvements
- IoT hardware integration
- Real-world deployment with Arduino
- Multi-zone suppression system