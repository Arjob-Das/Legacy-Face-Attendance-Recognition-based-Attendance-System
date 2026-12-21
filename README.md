# Legacy Face Recognition Attendance System

A legacy face-recognition attendance system built with OpenCV, `face_recognition` (`dlib`), PHP, and Firebase (Realtime Database + Cloud Storage). It pairs a desktop webcam GUI with a local PHP portal that invokes Python scripts via CLI/JSON IPC for registration, login, and attendance tracking.

> **Status:** This is the archived/legacy desktop-and-PHP implementation. For the modernized web application rewrite, see [FaceAttend](https://github.com/Arjob-Das/Face-recognition-web-app-login-attendance-).

---

## Architecture

The system runs locally on a host with an attached webcam and coordinates between PHP web forms, Python OpenCV/`face_recognition` scripts, and two Firebase projects (Students and Teachers):

```mermaid
graph TD
    subgraph Frontend ["PHP Web Portal (legacy-attendance-app/)"]
        A["account.html / student_login.php / teacher_login.php"] -->|shell_exec| B["Python Backend Scripts"]
        C["student_account_creation.php / teacher_account_creation.php"] -->|Upload Portrait & Form Data| D["Local Images/ & ImagesT/"]
    end

    subgraph Backend ["Python OpenCV & dlib Engine"]
        B -->|Load JSON Encodings| E["EncodeFile.json / EncodeFileT.json"]
        B -->|Webcam Capture| F["OpenCV VideoCapture + Resources/ UI"]
        B -->|128-d Face Match| G["face_recognition (dlib)"]
        B -->|stdout JSON / Count| A
    end

    subgraph Cloud ["Firebase Projects (Student & Teacher)"]
        B -->|Read & Update Attendance| H["Firebase Realtime Database"]
        C -->|adddata.py / adddatateacher.py| H
        D -->|image_uploader.py / image_uploader_T.py| I["Firebase Cloud Storage"]
    end
```

### Key Characteristics
- **Dual-Role Support:** Separate Firebase projects and face encoding stores for Students (`EncodeFile.json`) and Teachers (`EncodeFileT.json`).
- **Safe JSON Serialization:** Face encodings are stored in JSON (`EncodeFile.json` / `EncodeFileT.json`) instead of `pickle`.
- **Environment-Based Configuration:** Firebase database URLs, storage buckets, service account paths, and attendance cooldowns are loaded from environment variables (`.env` supported via `python-dotenv`).
- **Attendance Cooldowns:** Prevents duplicate entries within configurable cooldown windows (defaults: `30s` desktop `test.py`, `300s` student web `stud_face.py`, `30s` teacher web `teach_face.py`).
- **Local-Host Caveat:** Because PHP invokes OpenCV GUI scripts via `shell_exec`, the PHP server and webcam must reside on the same desktop host session.

---

## Project Structure

```text
.
├── .env.example                          # Environment variable template (Firebase URLs, buckets, cooldowns)
├── .gitattributes
├── .gitignore
├── LICENSE
├── README.md
└── legacy-attendance-app/
    ├── firebase_config.py                # Env-driven Firebase initialization, ID validation, JSON encoding I/O
    ├── requirements.txt                  # Python dependencies
    ├── serviceAccountKey.json.template   # Template for Student Firebase service account key
    ├── serviceAccountKey2.json.template  # Template for Teacher Firebase service account key
    ├── add_data_db.py                    # Interactive CLI to insert Student records into Firebase
    ├── encodegenerator.py                # Encodes legacy-attendance-app/Images/ -> EncodeFile.json & uploads to Storage
    ├── test.py                           # Desktop continuous webcam attendance GUI loop
    ├── loginpt.py                        # Single-match student verification script (returns JSON)
    ├── attendance.php                    # Root PHP trigger for test.py
    ├── index1.php                        # Legacy static HTML registration form prototype (no backend handler)
    ├── index2.php                        # Root PHP student verification page invoking loginpt.py
    ├── style.css / style1.css            # Stylesheets for root PHP pages
    ├── Resources/                        # Shared OpenCV GUI canvas & status panel overlays
    │   ├── background.png
    │   └── Modes/ (1.png .. 4.png)
    └── webpage/                          # Extended PHP student & teacher portal
        ├── account.html                  # Portal landing page
        ├── student_account_creation.php  # Student registration & image upload form
        ├── teacher_account_creation.php  # Teacher registration & image upload form
        ├── student_login.php             # Student face-recognition login page
        ├── teacher_login.php             # Teacher face-recognition login page
        ├── student_viewer.php            # Student profile lookup by ID (linked from teacher login)
        ├── attendance.php                # Student attendance trigger (stud_face.py)
        ├── attendanceT.php               # Teacher attendance trigger (teach_face.py)
        ├── adddata.py                    # CLI writer for Student records (called by PHP)
        ├── adddatateacher.py             # CLI writer for Teacher records (called by PHP)
        ├── image_uploader.py             # Encodes webpage/Images/ -> EncodeFile.json & uploads thumbnails
        ├── image_uploader_T.py           # Encodes webpage/ImagesT/ -> EncodeFileT.json & uploads thumbnails
        ├── loginpt.py                    # Student face login script (JSON stdout)
        ├── logintch.py                   # Teacher face login script (JSON stdout)
        ├── studentview.py                # Student DB lookup script (JSON stdout)
        ├── stud_face.py                  # Student attendance GUI script (prints updated count)
        ├── teach_face.py                 # Teacher attendance GUI script (prints updated count)
        ├── style.css .. style4.css       # Portal stylesheets
        └── bgp1 (Custom).jpg / texture.jpeg / texture1.jpg
```

---

## Prerequisites

- **Hardware:** Local webcam attached to the machine running Python/OpenCV.
- **Python:** Python 3.9–3.12 with `pip` and `venv`.
  - Building `dlib` requires a C++ toolchain and CMake:
    - **Windows:** Visual Studio Build Tools (*Desktop development with C++*) + `cmake`.
    - **Linux (Ubuntu/Debian):** `build-essential cmake pkg-config libx11-dev libatlas-base-dev libgtk-3-dev libboost-python-dev python3-dev`.
  - On Python 3.12+, `face-recognition`'s dependency `face_recognition_models` relies on `pkg_resources`; install `setuptools<81` if needed.
- **PHP Web Server (for Portal Mode):** PHP 7.4+ via Apache/XAMPP or `php -S` running in a desktop session that can open OpenCV GUI windows.
- **Firebase:** Two Firebase projects (Students and Teachers) with Realtime Database and Cloud Storage enabled.

---

## Setup & Configuration

1. **Create a Python virtual environment and install dependencies:**
   ```bash
   cd legacy-attendance-app
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   # source venv/bin/activate

   pip install -r requirements.txt
   ```

2. **Add Firebase service account credentials:**
   - Copy `legacy-attendance-app/serviceAccountKey.json.template` to `legacy-attendance-app/serviceAccountKey.json` and paste your Student Firebase service account JSON.
   - Copy `legacy-attendance-app/serviceAccountKey2.json.template` to `legacy-attendance-app/serviceAccountKey2.json` and paste your Teacher Firebase service account JSON.
   - Both key files are git-ignored.

3. **Configure environment variables:**
   - Copy `.env.example` (at the repository root) to `.env` (either at repo root or inside `legacy-attendance-app/`):
     ```env
     STUDENT_FIREBASE_DATABASE_URL=https://your-student-project-default-rtdb.firebaseio.com/
     STUDENT_FIREBASE_STORAGE_BUCKET=your-student-project.appspot.com
     STUDENT_FIREBASE_SERVICE_ACCOUNT=serviceAccountKey.json

     TEACHER_FIREBASE_DATABASE_URL=https://your-teacher-project-default-rtdb.firebaseio.com/
     TEACHER_FIREBASE_STORAGE_BUCKET=your-teacher-project.appspot.com
     TEACHER_FIREBASE_SERVICE_ACCOUNT=serviceAccountKey2.json
     ```
   - Optional: Set `PYTHON_BIN` in your web server environment if PHP should invoke a specific virtualenv Python executable (defaults to `python` on Windows and `python3` elsewhere).

---

## Running the Application

### 1. Desktop Mode (`legacy-attendance-app/`)
1. Add student metadata to Firebase:
   ```bash
   python add_data_db.py
   ```
2. Place student portrait images (`.jpg`/`.jpeg`/`.png`) inside `legacy-attendance-app/Images/`, named by student ID (e.g., `123456.jpg`).
3. Upload thumbnails and generate `EncodeFile.json`:
   ```bash
   python encodegenerator.py
   ```
4. Start the real-time attendance GUI (press `q` or `Esc` to exit):
   ```bash
   python test.py
   ```

### 2. PHP Webpage Portal Mode (`legacy-attendance-app/webpage/`)
Serve `legacy-attendance-app/` via XAMPP/Apache or PHP's built-in server:
```bash
php -S localhost:8000 -t legacy-attendance-app
```
Then open:
- **Portal Home:** `http://localhost:8000/webpage/account.html`
- **Student Registration:** `http://localhost:8000/webpage/student_account_creation.php` (writes to Firebase via `adddata.py` and encodes `webpage/Images/` via `image_uploader.py`)
- **Teacher Registration:** `http://localhost:8000/webpage/teacher_account_creation.php` (encodes `webpage/ImagesT/` via `image_uploader_T.py` and writes to Firebase via `adddatateacher.py`)
- **Student Login / Attendance:** `http://localhost:8000/webpage/student_login.php` -> `attendance.php`
- **Teacher Login / Attendance / Student Lookup:** `http://localhost:8000/webpage/teacher_login.php` -> `attendanceT.php` & `student_viewer.php`

---

## License

This project is licensed under the [MIT License](LICENSE).
