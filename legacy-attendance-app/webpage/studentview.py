"""
Student Viewer.

Queries and prints JSON information for a specific student ID passed as a CLI argument.
"""

import json
import sys
from pathlib import Path

# Add parent directory to path to load centralized firebase_config
PARENT_DIR = str(Path(__file__).resolve().parent.parent)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from firebase_config import initialize_firebase, validate_entity_id


def main() -> None:
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Missing student ID parameter."}))
        sys.exit(1)

    try:
        student_id = validate_entity_id(sys.argv[1], label="Student ID")
        db_ref, _ = initialize_firebase(include_storage=False, is_teacher=False)
        student_info = db_ref(f"Students/{student_id}").get()
    except Exception as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(1)

    if not isinstance(student_info, dict):
        print(json.dumps({"error": f"Student with ID {student_id} not found."}))
        sys.exit(1)

    print(
        json.dumps({
            "id": student_id,
            "name": student_info.get("name"),
            "total_attendance": student_info.get("total_attendance"),
            "standing": student_info.get("standing"),
            "major": student_info.get("major"),
            "year": student_info.get("year"),
            "starting_year": student_info.get("starting_year"),
            "last_attendance_time": student_info.get("last_attendance_time"),
        })
    )


if __name__ == "__main__":
    main()
