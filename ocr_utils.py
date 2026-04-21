import cv2
from paddleocr import PaddleOCR
from pyzbar.pyzbar import decode
from langdetect import detect

# Load PaddleOCR models
ocr_models = {
    'en': PaddleOCR(use_angle_cls=True, lang='en'),
    'hi': PaddleOCR(use_angle_cls=True, lang='ch')  # For Hindi + Marathi (Devanagari)
}

def get_ocr_model(text_hint=""):
    """
    Detects language from a sample string and returns the appropriate OCR model.
    """
    try:
        lang = detect(text_hint)
        print(f"[INFO] Detected language: {lang}")
        if lang in ['hi', 'mr']:  # Marathi uses same script as Hindi
            return ocr_models['hi']
        return ocr_models.get(lang, ocr_models['en'])  # Fallback to English if unsupported
    except Exception as e:
        print(f"[WARN] Language detection failed: {e}")
        return ocr_models['en']

def extract_text_from_image(image_path):
    """
    Performs multilingual OCR with dynamic language detection.
    """
    try:
        # Step 1: Preview text using English OCR to estimate language
        preview = ocr_models['en'].ocr(image_path, cls=True)
        preview_lines = [line[1][0] for block in preview for line in block]
        preview_text = " ".join(preview_lines)

        # Step 2: Get appropriate model based on preview
        ocr_model = get_ocr_model(preview_text)

        # Step 3: Final OCR
        result = ocr_model.ocr(image_path, cls=True)
        lines = [line[1][0] for block in result for line in block]
        text = "\n".join(lines).strip()

        print("[INFO] OCR Word Count:", len(text.split()))
        print("[DEBUG] OCR Preview:", text[:300])
        return text

    except Exception as e:
        print(f"[ERROR] PaddleOCR failed: {e}")
        return ""

def extract_isbn_from_barcode(image_path):
    """
    Extracts ISBN from barcode in image using pyzbar.
    """
    try:
        image = cv2.imread(image_path)
        barcodes = decode(image)
        for barcode in barcodes:
            data = barcode.data.decode('utf-8')
            if data.isdigit() and len(data) in [10, 13]:
                print(f"[INFO] Detected ISBN: {data}")
                return data
        print("[INFO] No valid ISBN barcode found.")
    except Exception as e:
        print(f"[ERROR] Barcode extraction failed: {e}")
    return None

def guess_title_from_text(text):
    """
    Heuristically guesses book title from extracted OCR text.
    """
    lines = text.splitlines()
    candidates = [line.strip() for line in lines if 2 <= len(line.split()) <= 10 and len(line) <= 60]

    if candidates:
        best = max(candidates, key=len)
        print(f"[INFO] Guessed title: {best}")
        return best

    print("[INFO] No suitable title line found.")
    return ""