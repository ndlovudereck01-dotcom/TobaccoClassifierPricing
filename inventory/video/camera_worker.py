import cv2
import time
import logging
import redis
import django
import os
import sys
import numpy as np

# Set up Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tobacco_floor_management.settings')
django.setup()

from inventory.models import Camera, Bale, BaleMovement, Zone
from inventory.utils.ocr_utils import perform_ocr, extract_bale_id
from inventory.utils.tracking import find_nearest_track
from inventory.utils.redis_state import get_redis_client

logger = logging.getLogger(__name__)

def process_camera(camera_id):
    try:
        camera = Camera.objects.select_related('zone').get(id=camera_id)
    except Camera.DoesNotExist:
        logger.error(f"Camera with id {camera_id} not found.")
        return

    # Load models
    from ultralytics import YOLO
    from deep_sort_realtime.deepsort_tracker import DeepSort

    logger.info(f"Starting worker for camera {camera.name} (zone: {camera.zone.name})")

    # Model paths (relative to project root)
    BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    bale_model_path = os.path.join(BASE, 'models', 'bales_best.pt')
    person_model_path = os.path.join(BASE, 'models', 'yolov8n.pt')

    bale_model = YOLO(bale_model_path)
    person_model = YOLO(person_model_path)
    tracker = DeepSort(max_age=30)

    cap = cv2.VideoCapture(camera.rtsp_url)
    if not cap.isOpened():
        logger.error(f"Cannot open RTSP stream: {camera.rtsp_url}")
        return

    redis_client = get_redis_client()
    known_bales_in_frame = set()
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            logger.warning("Failed to grab frame, reconnecting...")
            cap.release()
            time.sleep(5)
            cap = cv2.VideoCapture(camera.rtsp_url)
            continue

        frame_count += 1
        # Skip every other frame to reduce load
        if frame_count % 2 != 0:
            continue

        # 1. Bale detection
        bale_results = bale_model(frame, classes=[0], verbose=False)
        bale_boxes = bale_results[0].boxes.xyxy.cpu().numpy() if bale_results[0].boxes else []

        # 2. Person detection + DeepSORT tracking
        person_results = person_model(frame, classes=[0], verbose=False)
        detections = []
        if person_results[0].boxes:
            for box in person_results[0].boxes:
                x1, y1, x2, y2 = map(float, box.xyxy[0].tolist())
                conf = float(box.conf[0])
                detections.append(([x1, y1, x2-x1, y2-y1], conf, 'person'))
        tracks = tracker.update_tracks(detections, frame=frame)

        # 3. Process each bale
        for box in bale_boxes:
            x1, y1, x2, y2 = map(int, box[:4])
            crop = frame[y1:y2, x1:x2]
            if crop.size == 0:
                continue

            ocr_text, confidence = perform_ocr(crop)
            bale_id = extract_bale_id(ocr_text)
            if not bale_id:
                continue

            # Deduplication per camera session
            if bale_id in known_bales_in_frame:
                continue
            known_bales_in_frame.add(bale_id)

            # Find nearest human track
            nearest_track_id = find_nearest_track(tracks, box)

            # Check zone state in Redis
            last_zone_name = redis_client.hget('bale_zone', bale_id)
            current_zone_name = camera.zone.name

            if last_zone_name != current_zone_name:
                logger.info(f"Bale {bale_id} moved to {current_zone_name} (last seen: {last_zone_name})")
                # Create DB records
                bale, _ = Bale.objects.get_or_create(bale_id=bale_id)
                from_zone = Zone.objects.get(name=last_zone_name) if last_zone_name else None
                to_zone = camera.zone

                BaleMovement.objects.create(
                    bale=bale,
                    camera=camera,
                    from_zone=from_zone,
                    to_zone=to_zone,
                    ocr_text=ocr_text,
                    confidence=confidence,
                    human_track_id=nearest_track_id
                )
                # Update Redis
                redis_client.hset('bale_zone', bale_id, current_zone_name)
            else:
                # Still in same zone, just update timestamp if needed? No.
                pass

        # Clear known bales every ~150 frames (~5 seconds at 30fps)
        if frame_count % 150 == 0:
            known_bales_in_frame.clear()

    cap.release()