"""
Face Recognition Attendance System — desktop attendance loop.

Opens the webcam, detects faces, matches them against known encodings,
and updates attendance in Firebase when a recognised student is found.
Press 'q' or 'Esc' (or close the window) to exit.
"""

import os
import sys
from datetime import datetime
from pathlib import Path

import cv2
import cvzone
import face_recognition
import numpy as np

from firebase_config import (
    IMAGE_EXTENSIONS,
    RESOURCES_DIR,
    initialize_firebase,
    load_encodings,
)

SCRIPT_DIR = Path(__file__).resolve().parent
ENCODE_FILE = SCRIPT_DIR / "EncodeFile.json"
WINDOW_NAME = "Face Attendance"
COOLDOWN_SECONDS = int(os.getenv("DESKTOP_ATTENDANCE_COOLDOWN", "30"))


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


def fetch_student_image(bucket, student_id: str):
    """Download and decode a student's thumbnail image from Firebase Storage."""
    blob = bucket.get_blob(f"Images/{student_id}.jpg")
    if blob is None:
        return None
    array = np.frombuffer(blob.download_as_bytes(), np.uint8)
    img = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if img is None:
        return None
    return cv2.resize(img, (216, 216))


def parse_timestamp(raw_timestamp) -> datetime:
    """Parse stored attendance timestamp safely; default to datetime.min if invalid."""
    if not raw_timestamp:
        return datetime.min
    try:
        return datetime.strptime(str(raw_timestamp), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return datetime.min


def main() -> None:
    print("Now opening face recogniser")
    db_ref, bucket = initialize_firebase(include_storage=True, is_teacher=False)

    img_bg_base, img_mode_list = load_ui_assets()

    print("Loading Encode File ...")
    encode_list_known, student_ids = load_encodings(ENCODE_FILE)
    if not encode_list_known:
        print("Error: Encoding file contains no faces. Run encodegenerator.py first.")
        sys.exit(1)
    print("Encode File Loaded")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Unable to open webcam.")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    mode_type = 0
    counter = 0
    student_id = None
    student_info = None
    img_student = None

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
                for encode_face, face_loc in zip(encode_cur_frame, face_cur_frame):
                    matches = face_recognition.compare_faces(encode_list_known, encode_face)
                    face_dis = face_recognition.face_distance(encode_list_known, encode_face)
                    match_index = int(np.argmin(face_dis))

                    if matches[match_index]:
                        y1, x2, y2, x1 = (coord * 4 for coord in face_loc)
                        bbox = (55 + x1, 162 + y1, x2 - x1, y2 - y1)
                        img_background = cvzone.cornerRect(img_background, bbox, rt=0)
                        student_id = student_ids[match_index]

                        if counter == 0:
                            cvzone.putTextRect(img_background, "Loading", (275, 400))
                            cv2.imshow(WINDOW_NAME, img_background)
                            cv2.waitKey(1)
                            counter = 1
                            mode_type = 1
                        break

                if counter != 0:
                    if counter == 1:
                        student_info = db_ref(f"Students/{student_id}").get()
                        if not isinstance(student_info, dict):
                            print(f"Warning: Student record '{student_id}' not found in Firebase.")
                            counter = 0
                            mode_type = 0
                            student_info = None
                            img_student = None
                        else:
                            print(student_info)
                            img_student = fetch_student_image(bucket, student_id)

                            last_time = parse_timestamp(student_info.get("last_attendance_time"))
                            seconds_elapsed = (datetime.now() - last_time).total_seconds()
                            print(seconds_elapsed)

                            if seconds_elapsed > COOLDOWN_SECONDS:
                                ref = db_ref(f"Students/{student_id}")
                                new_total = int(student_info.get("total_attendance", 0)) + 1
                                student_info["total_attendance"] = new_total
                                ref.child("total_attendance").set(new_total)
                                ref.child("last_attendance_time").set(
                                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                )
                            else:
                                mode_type = 3

                    if counter == 0:
                        pass
                    elif mode_type == 3:
                        img_background[44:44 + 633, 808:808 + 414] = img_mode_list[mode_type]
                        counter += 1
                        if counter >= 20:
                            counter = 0
                            mode_type = 0
                            student_info = None
                            img_student = None
                    else:
                        if 10 < counter < 20:
                            mode_type = 2

                        img_background[44:44 + 633, 808:808 + 414] = img_mode_list[mode_type]

                        if counter <= 10 and student_info is not None:
                            cv2.putText(
                                img_background, str(student_info.get("total_attendance", "")),
                                (861, 125), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 1,
                            )
                            cv2.putText(
                                img_background, str(student_info.get("major", "")),
                                (1006, 550), cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1,
                            )
                            cv2.putText(
                                img_background, str(student_id),
                                (1006, 493), cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1,
                            )
                            cv2.putText(
                                img_background, str(student_info.get("standing", "")),
                                (910, 625), cv2.FONT_HERSHEY_COMPLEX, 0.6, (100, 100, 100), 1,
                            )
                            cv2.putText(
                                img_background, str(student_info.get("year", "")),
                                (1025, 625), cv2.FONT_HERSHEY_COMPLEX, 0.6, (100, 100, 100), 1,
                            )
                            cv2.putText(
                                img_background, str(student_info.get("starting_year", "")),
                                (1125, 625), cv2.FONT_HERSHEY_COMPLEX, 0.6, (100, 100, 100), 1,
                            )

                            name_text = str(student_info.get("name", ""))
                            (w, _), _ = cv2.getTextSize(name_text, cv2.FONT_HERSHEY_COMPLEX, 1, 1)
                            offset = (414 - w) // 2
                            cv2.putText(
                                img_background, name_text,
                                (808 + offset, 445), cv2.FONT_HERSHEY_COMPLEX, 1, (50, 50, 50), 1,
                            )

                            if img_student is not None:
                                img_background[175:175 + 216, 909:909 + 216] = img_student

                        counter += 1
                        if counter >= 20:
                            counter = 0
                            mode_type = 0
                            student_info = None
                            img_student = None
                            img_background[44:44 + 633, 808:808 + 414] = img_mode_list[mode_type]
            else:
                mode_type = 0
                counter = 0

            cv2.imshow(WINDOW_NAME, img_background)
            key = cv2.waitKey(33) & 0xFF
            if key in (ord("q"), 27):
                break
            if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
