"""
Image Uploader & Encoder (Teachers).

Reads images from webpage/ImagesT/, generates 128-d face encodings, resizes
images to 216x216, uploads them to Firebase Storage, and saves aligned
encodings safely as JSON in webpage/EncodeFileT.json.
"""

import sys
from pathlib import Path

import cv2
import face_recognition

# Add parent directory to path to load centralized firebase_config
SCRIPT_DIR = Path(__file__).resolve().parent
PARENT_DIR = str(SCRIPT_DIR.parent)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from firebase_config import (
    IMAGE_EXTENSIONS,
    initialize_firebase,
    save_encodings,
    validate_entity_id,
)

IMAGES_DIR = SCRIPT_DIR / "ImagesT"
ENCODE_FILE = SCRIPT_DIR / "EncodeFileT.json"


def main() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    image_paths = sorted(
        p for p in IMAGES_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    )

    _, bucket = initialize_firebase(include_storage=True, is_teacher=True)

    encode_list = []
    teacher_ids = []

    print("Encoding Started ...")
    for img_path in image_paths:
        try:
            teacher_id = validate_entity_id(img_path.stem, label="Teacher ID")
        except ValueError as exc:
            print(f"Skipping '{img_path.name}': {exc}")
            continue

        img = cv2.imread(str(img_path))
        if img is None:
            print(f"Skipping unreadable image '{img_path.name}'.")
            continue

        # Extract face encoding before downscaling for better accuracy
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encodings = face_recognition.face_encodings(img_rgb)
        if not encodings:
            print(f"Warning: No face detected in '{img_path.name}'; skipping.")
            continue

        # Resize thumbnail in memory to 216x216 before uploading so the source image is preserved
        img_resized = cv2.resize(img, (216, 216))
        ok, buffer = cv2.imencode(".jpg", img_resized)
        if not ok:
            print(f"Warning: Failed to encode thumbnail for '{img_path.name}'; skipping.")
            continue

        blob = bucket.blob(f"ImagesT/{teacher_id}.jpg")
        blob.upload_from_string(buffer.tobytes(), content_type="image/jpeg")

        encode_list.append(encodings[0])
        teacher_ids.append(teacher_id)

    save_encodings(ENCODE_FILE, encode_list, teacher_ids)
    print(f"Encoding Complete: saved {len(teacher_ids)} encoding(s) to '{ENCODE_FILE.name}'.")


if __name__ == "__main__":
    main()
