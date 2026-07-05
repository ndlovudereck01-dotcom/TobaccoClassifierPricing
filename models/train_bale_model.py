from ultralytics import YOLO

# Load a model
model = YOLO('yolov8n.pt')  # or yolov8s.pt for better accuracy

# Train
results = model.train(
    data='models/bale_dataset.yaml',
    epochs=100,
    imgsz=640,
    batch=8,
    name='bales',
    patience=20,          # early stopping
    device=0              # GPU 0, or 'cpu'
)

# Export to a fast format (optional)
model.export(format='onnx')