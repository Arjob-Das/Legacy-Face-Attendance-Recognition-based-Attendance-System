"""
Add Teacher Data.

Invoked by PHP registration form. Inserts teacher details into Firebase.
"""

import sys
from pathlib import Path

# Add parent directory to path to load centralized firebase_config
PARENT_DIR = str(Path(__file__).resolve().parent.parent)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from firebase_config import initialize_firebase, validate_entity_id


def main() -> None:
    if len(sys.argv) < 9:
        print("Error: Missing required teacher registration arguments.")
        sys.exit(1)

    # Args: fname, lname, teach_id, year, starting_year, assigned_class, total_attendance, dept...
    first_name = sys.argv[1].strip()
    last_name = sys.argv[2].strip()
    try:
        teach_id = validate_entity_id(sys.argv[3], label="Teacher ID")
        year = int(sys.argv[4])
        starting_year = int(sys.argv[5])
        assigned_class = sys.argv[6].strip()
        total_attendance = int(sys.argv[7])
    except ValueError as exc:
        print(f"Error: {exc}")
        sys.exit(1)

    department = " ".join(sys.argv[8:]).strip()

    db_ref, _ = initialize_firebase(include_storage=False, is_teacher=True)

    teacher_data = {
        "name": f"{first_name} {last_name}".strip(),
        "department": department,
        "starting_year": starting_year,
        "total_attendance": total_attendance,
        "assigned_class": assigned_class,
        "year": year,
        "last_attendance_time": "2022-12-11 00:54:34",
    }

    db_ref(f"Teachers/{teach_id}").set(teacher_data)
    print("Data Added Successfully")


if __name__ == "__main__":
    main()
