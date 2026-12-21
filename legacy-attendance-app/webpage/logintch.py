"""
Face Recognition Login (Teachers) — Web integration.

Checks webcam feed for a recognized teacher, prints their JSON profile to
stdout, and exits. Aborts with a JSON error if no recognized face is found.
"""

import json
import sys
from pathlib import Path

import cv2
import cvzone
import face_recognition
import numpy as np

# Add parent directory to path to load centralized firebase_config
SCRIPT_DIR = Path(__file__).resolve().parent
PARENT_DIR = str(SCRIPT_DIR.parent)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from firebase_config import (
    IMAGE_EXTENSIONS,
    RESOURCES_DIR,
    initialize_firebase,
    load_encodings,
)

ENCODE_FILE = SCRIPT_DIR / "EncodeFileT.json"
WINDOW_NAME = "Face Attendance"
MAX_UNRECOGNIZED_FRAMES = 25
MAX_EMPTY_FRAMES = 75


def load_ui_assets():
    """Load background canvas and sorted mode overlay images."""
    bg_path = RESOURCES_DIR / "background.png"
    background = cv2.imread(str(bg_path))
    if background is None:
        raise FileNotFoundError(f"Missing background asset: {bg_path}")

    modes_dir = RESOURCES_DIR / "Modes"
    mode_paths = sorted(
        p for p in modes_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    )
    mode_images = [cv2.imread(str(p)) for p in mode_paths]
    if len(mode_images) < 4 or any(img is None for img in mode_images):
        raise FileNotFoundError(f"Expected 4 valid mode images in: {modes_dir}")

    return background, mode_images


def fetch_teacher_image(bucket, teacher_id: str):
    """Download and decode a teacher's thumbnail image from Firebase Storage."""
    blob = bucket.get_blob(f"ImagesT/{teacher_id}.jpg")
    if blob is None:
        return None
    array = np.frombuffer(blob.download_as_bytes(), np.uint8)
    img = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if img is None:
        return None
    return cv2.resize(img, (216, 216))


def main() -> None:
    try:
        encode_list_known, teacher_ids = load_encodings(ENCODE_FILE)
        if not encode_list_known:
            print(json.dumps({"error": "No face encodings available"}))
            sys.exit(1)

        img_bg_base, img_mode_list = load_ui_assets()
        db_ref, bucket = initialize_firebase(include_storage=True, is_teacher=True)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(1)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print(json.dumps({"error": "Unable to access webcam"}))
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    mode_type = 0
    counter = 0
    teacher_uuid = None
    teacher_info = None
    img_teacher = None
    unrecognized_frames = 0
    empty_frames = 0
    verified = False

    try:
        while True:
            success, img = cap.read()
            if not success:
                break

            img = cv2.flip(img, 1)
            if img.shape[1] != 640 or img.shape[0] != 480:
                img = cv2.resize(img, (640, 480))

            img_small = cv2.resize(img, (0, 0), None, 0.25, 0.25)
            img_small = cv2.cvtColor(img_small, cv2.COLOR_BGR2RGB)

            face_cur_frame = face_recognition.face_locations(img_small)
            encode_cur_frame = face_recognition.face_encodings(img_small, face_cur_frame)

            img_background = img_bg_base.copy()
            img_background[162:162 + 480, 55:55 + 640] = img
            img_background[44:44 + 633, 808:808 + 414] = img_mode_list[mode_type]

            if face_cur_frame:
                empty_frames = 0
                for encode_face, face_loc in zip(encode_cur_frame, face_cur_frame):
                    matches = face_recognition.compare_faces(encode_list_known, encode_face)
                    face_dis = face_recognition.face_distance(encode_list_known, encode_face)
                    match_index = int(np.argmin(face_dis))

                    if matches[match_index]:
                        y1, x2, y2, x1 = (coord * 4 for coord in face_loc)
                        bbox = (55 + x1, 162 + y1, x2 - x1, y2 - y1)
                        img_background = cvzone.cornerRect(img_background, bbox, rt=0)
                        teacher_uuid = teacher_ids[match_index]

                        if counter == 0:
                            cvzone.putTextRect(img_background, "Loading", (275, 400))
                            cv2.imshow(WINDOW_NAME, img_background)
                            cv2.waitKey(1)
                            counter = 1
                            mode_type = 1
                        break

                if counter == 0:
                    unrecognized_frames += 1
                    if unrecognized_frames >= MAX_UNRECOGNIZED_FRAMES:
                        break
                elif 0 < counter < 5:
                    if counter == 1:
                        teacher_info = db_ref(f"Teachers/{teacher_uuid}").get()
                        if not isinstance(teacher_info, dict):
                            break
                        img_teacher = fetch_teacher_image(bucket, teacher_uuid)

                    mode_type = 1
                    img_background[44:44 + 633, 808:808 + 414] = img_mode_list[mode_type]

                    cv2.putText(
                        img_background, str(teacher_info.get("department", "")),
                        (1006, 550), cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1,
                    )
                    cv2.putText(
                        img_background, str(teacher_uuid),
                        (1006, 493), cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1,
                    )

                    name_text = str(teacher_info.get("name", ""))
                    (w, _), _ = cv2.getTextSize(name_text, cv2.FONT_HERSHEY_COMPLEX, 1, 1)
                    offset = (414 - w) // 2
                    cv2.putText(
                        img_background, name_text,
                        (808 + offset, 445), cv2.FONT_HERSHEY_COMPLEX, 1, (50, 50, 50), 1,
                    )

                    if img_teacher is not None:
                        img_background[175:175 + 216, 909:909 + 216] = img_teacher

                    counter += 1
                    if counter == 4:
                        print(
                            json.dumps({
                                "id": teacher_uuid,
                                "name": teacher_info.get("name"),
                                "total_attendance": teacher_info.get("total_attendance"),
                                "assigned_class": teacher_info.get("assigned_class"),
                                "department": teacher_info.get("department"),
                                "year": teacher_info.get("year"),
                                "starting_year": teacher_info.get("starting_year"),
                                "last_attendance_time": teacher_info.get("last_attendance_time"),
                            })
                        )
                        verified = True
            else:
                empty_frames += 1
                if empty_frames >= MAX_EMPTY_FRAMES:
                    break

            if counter >= 5:
                break

            cv2.imshow(WINDOW_NAME, img_background)
            key = cv2.waitKey(33) & 0xFF
            if key in (ord("q"), 27):
                break
            if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

    if not verified:
        print(json.dumps({"error": "Login Not Verified"}))


if __name__ == "__main__":
    main()
