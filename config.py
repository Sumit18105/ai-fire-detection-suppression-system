# ─────────────────────────────────────────────
# config.py  –  All system configuration
# ─────────────────────────────────────────────

# Camera

# CAMERA_SOURCE: set to "webcam" for built-in/USB camera
#                set to "ip_webcam" for phone IP Webcam app
CAMERA_SOURCE = "ip_webcam"
# CAMERA_SOURCE = "webcam" 

# CAMERA_INDEX: used only when CAMERA_SOURCE = "webcam"
CAMERA_INDEX = 1
# CAMERA_INDEX = 0

# IP_WEBCAM_URL: used only when CAMERA_SOURCE = "ip_webcam"
# Open IP Webcam app on phone → Start Server → copy the IP shown
# Replace 192.168.1.5 with your phone's actual IP address
# IP_WEBCAM_URL = "http://192.168.1.5:8080/video"
IP_WEBCAM_URL = "http://10.29.14.1:8080/video"

FRAME_WIDTH         = 640
FRAME_HEIGHT        = 480

# Serial port for Arduino
# Windows: "COM3"  |  Linux/Mac: "/dev/ttyUSB0"
SERIAL_PORT         = "COM3"
SERIAL_BAUD         = 9600

# AI model path  (run download_model.py first)
MODEL_PATH          = "fire_model.pt"

# Fire detection confidence threshold (0.0 to 1.0)
FIRE_CONFIDENCE     = 0.750

# Sensor thresholds
SMOKE_THRESHOLD     = 400     # MQ-2 ADC value (0–1023)
TEMP_THRESHOLD      = 50.0    # Celsius

# Zone layout  (frame is split into 2×2 grid)
# Format: zone_id -> (x1, y1, x2, y2) in pixels
ZONES = {
    1: (0,   0,   320, 240),
    2: (320, 0,   640, 240),
    3: (0,   240, 320, 480),
    4: (320, 240, 640, 480),
}

# Servo angle limits (degrees)
PAN_MIN     = 30
PAN_MAX     = 150
PAN_CENTER  = 90
TILT_MIN    = 30
TILT_MAX    = 90
TILT_CENTER = 60

# Set True to run without Arduino (for testing/demo)
SIMULATION_MODE = True
# SIMULATION_MODE = False
