from ultralytics import YOLO
model = YOLO("fire_model.pt")
print(model.names)
