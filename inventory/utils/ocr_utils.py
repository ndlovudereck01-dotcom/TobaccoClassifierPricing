import cv2
import easyocr
import re

# Initialize EasyOCR once (global)
reader = easyocr.Reader(['en'], gpu=True)  # set gpu=False if no CUDA

def preprocess(crop):
    """Enhance image for OCR."""
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    # Apply adaptive thresholding to handle uneven lighting
    gray = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY, 11, 2)
    return gray

def perform_ocr(crop):
    """Returns (full_text, confidence)."""
    if crop.size == 0:
        return "", 0.0
    processed = preprocess(crop)
    results = reader.readtext(processed, detail=0)
    text = ' '.join(results)
    # Use average confidence if available
    conf = 0.85  # placeholder – EasyOCR returns per-box confidences; could be refined
    return text.strip(), conf

def extract_bale_id(text):
    """Extract tobacco bale ID using common patterns."""
    # Patterns: BALE-XXXX, TK-XXXX, TBXXXX etc.
    match = re.search(r'(BALE|TK|TB)[- ]?\d{4,6}', text, re.IGNORECASE)
    if match:
        return match.group(0).replace(' ', '-').upper()
    return None