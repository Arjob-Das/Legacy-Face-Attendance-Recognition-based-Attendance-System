"""
Centralized Firebase configuration and shared runtime helpers.

Loads Firebase URLs, storage buckets, and service account paths from
environment variables (optionally populated via a local .env file), validates
entity identifiers, and provides safe JSON-based face encoding serialization.
"""

import json
import os
import re
from pathlib import Path

import firebase_admin
from firebase_admin import credentials, db, storage

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional fallback if dotenv not installed
    load_dotenv = None

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent
RESOURCES_DIR = BASE_DIR / "Resources"

SAFE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}

if load_dotenv is not None:
    # Prefer legacy-attendance-app/.env, then fall back to repo root .env.
    # Existing OS environment variables always take precedence (override=False).
    load_dotenv(BASE_DIR / ".env", override=False)
    load_dotenv(REPO_ROOT / ".env", override=False)


def validate_entity_id(entity_id: str, label: str = "ID") -> str:
    """Validate an entity ID to prevent path traversal and invalid Firebase keys."""
    cleaned = str(entity_id).strip()
    if not cleaned or not SAFE_ID_PATTERN.match(cleaned):
        raise ValueError(
            f"Invalid {label}: must contain only letters, digits, underscores, or hyphens."
        )
    return cleaned


def resolve_service_account_path(raw_path: str) -> Path:
    """Resolve a service account JSON path relative to legacy-attendance-app/ or CWD."""
    candidate = Path(raw_path)
    if candidate.is_absolute():
        if candidate.is_file():
            return candidate
        raise FileNotFoundError(f"Firebase service account file not found: {candidate}")

    for base in (BASE_DIR, REPO_ROOT, Path.cwd()):
        resolved = base / candidate
        if resolved.is_file():
            return resolved

    raise FileNotFoundError(
        f"Firebase service account file '{raw_path}' not found. "
        f"Copy the matching *.json.template in '{BASE_DIR}' and configure your credentials."
    )


def initialize_firebase(include_storage: bool = True, is_teacher: bool = False):
    """Initialize the Firebase app and return db reference getter and storage bucket.

    Args:
        include_storage: If True, include the storageBucket in the config.
        is_teacher: If True, initialize/use the teacher Firebase project.

    Returns:
        A tuple of (db_ref_func, storage bucket or None).
    """
    prefix = "TEACHER" if is_teacher else "STUDENT"
    default_sa = "serviceAccountKey2.json" if is_teacher else "serviceAccountKey.json"

    app_name = "teacher" if is_teacher else "[DEFAULT]"
    db_url = os.getenv(f"{prefix}_FIREBASE_DATABASE_URL", "").strip()
    storage_bucket = os.getenv(f"{prefix}_FIREBASE_STORAGE_BUCKET", "").strip()
    service_account = os.getenv(f"{prefix}_FIREBASE_SERVICE_ACCOUNT", default_sa).strip()

    if not db_url:
        raise ValueError(
            f"Missing environment variable '{prefix}_FIREBASE_DATABASE_URL'. "
            "Configure it in your environment or .env file (see .env.example)."
        )
    if include_storage and not storage_bucket:
        raise ValueError(
            f"Missing environment variable '{prefix}_FIREBASE_STORAGE_BUCKET'. "
            "Configure it in your environment or .env file (see .env.example)."
        )

    config = {"databaseURL": db_url}
    if include_storage and storage_bucket:
        config["storageBucket"] = storage_bucket

    try:
        app = firebase_admin.get_app(app_name)
    except ValueError:
        sa_path = resolve_service_account_path(service_account)
        cred = credentials.Certificate(str(sa_path))
        app = firebase_admin.initialize_app(cred, config, name=app_name)

    def db_ref(path: str = ""):
        return db.reference(path, app=app)

    bucket = storage.bucket(app=app) if include_storage and storage_bucket else None
    return db_ref, bucket


def save_encodings(filepath, encodings, entity_ids) -> None:
    """Safely serialize face encodings and IDs to JSON (no pickle)."""
    if len(encodings) != len(entity_ids):
        raise ValueError("Encodings and IDs lists must have the same length.")

    payload = {
        "encodings": [
            enc.tolist() if hasattr(enc, "tolist") else list(enc)
            for enc in encodings
        ],
        "ids": [str(entity_id) for entity_id in entity_ids],
    }
    target = Path(filepath)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as f:
        json.dump(payload, f)


def load_encodings(filepath):
    """Safely deserialize face encodings and IDs from JSON (no pickle)."""
    import numpy as np

    target = Path(filepath)
    if not target.is_file():
        raise FileNotFoundError(
            f"Encoding file not found: {target}. Run the encoding script first."
        )

    with target.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    if not isinstance(payload, dict) or "encodings" not in payload or "ids" not in payload:
        raise ValueError(f"Malformed encoding file: {target}")

    encodings = [np.asarray(enc, dtype=np.float64) for enc in payload["encodings"]]
    entity_ids = [str(entity_id) for entity_id in payload["ids"]]

    if len(encodings) != len(entity_ids):
        raise ValueError(f"Corrupted encoding file (mismatched lengths): {target}")

    return encodings, entity_ids
