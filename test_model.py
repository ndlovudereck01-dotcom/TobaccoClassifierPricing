from ultralytics import YOLO

model = YOLO('models/bales_best.pt')

# Process a test video and save the annotated result
results = model.predict(
    source='4.mp4',   # path to your unseen clip
    save=True,                 # saves to runs/detect/predictX/
    conf=0.5,                  # confidence threshold
    show=False,                # don't display live
    stream=True                # process frame by frame (low memory)
)