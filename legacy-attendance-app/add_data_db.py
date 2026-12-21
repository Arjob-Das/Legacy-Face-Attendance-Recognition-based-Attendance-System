"""
Add Student Data to Firebase.

Interactive CLI tool that prompts for student details and writes
them to the Firebase Realtime Database under the Students/ node.
"""

from firebase_config import initialize_firebase, validate_entity_id


def prompt_int(prompt_text: str) -> int:
    """Prompt until a valid integer is entered."""
    while True:
        raw = input(prompt_text).strip()
        try:
            return int(raw)
        except ValueError:
            print("Invalid integer. Please try again.")


def prompt_student_id() -> str:
    """Prompt until a valid student ID is entered."""
    while True:
        raw = input("Enter Student Id : ").strip()
        try:
            return validate_entity_id(raw, label="Student ID")
        except ValueError as exc:
            print(exc)


def main() -> None:
    db_ref, _ = initialize_firebase(include_storage=False)
    ref = db_ref("Students")
    data = {}

    while True:
        student_id = prompt_student_id()
        name = input("Enter Name : ").strip()
        major = input("Enter Major Subject : ").strip()
        starting_year = prompt_int("Enter Starting Year : ")
        total_attendance = prompt_int("Enter Total Attendance : ")
        standing = input("Enter Standing (A-K) : ").strip()
        year = prompt_int("Enter the year : ")

        data[student_id] = {
            "name": name,
            "major": major,
            "starting_year": starting_year,
            "total_attendance": total_attendance,
            "standing": standing,
            "year": year,
            "last_attendance_time": "2022-12-11 00:54:34",
        }

        choice = input("Enter Y to continue entering more : ").strip()
        if choice not in ("Y", "y"):
            break

    for key, value in data.items():
        ref.child(key).set(value)

    print(f"Successfully added {len(data)} student(s) to database.")


if __name__ == "__main__":
    main()
