import os
import shutil
from pathlib import Path

from fastapi import UploadFile


MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


def save_file(file: UploadFile, path: str):
    """Save an uploaded file to a safe destination while preventing traversal attacks."""
    if file is None or file.filename is None:
        raise ValueError("No file was provided")

    file_name = Path(file.filename).name
    if not file_name or file_name in {".", ".."}:
        raise ValueError("Invalid file name")

    if any(part in {"..", ""} for part in Path(file.filename).parts):
        raise ValueError("Path traversal is not allowed")

    target_path = Path(path)
    if target_path.suffix == "":
        target_dir = target_path.resolve()
        target_dir.mkdir(parents=True, exist_ok=True)
        safe_name = file_name
        target_file = (target_dir / safe_name).resolve()
    else:
        target_dir = target_path.parent.resolve()
        target_dir.mkdir(parents=True, exist_ok=True)
        safe_name = target_path.name
        target_file = target_path.resolve()

    if target_file.parent != target_dir:
        raise ValueError("Destination directory mismatch")

    if target_file.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported file type")

    file.file.seek(0, os.SEEK_END)
    file_size = file.file.tell()
    file.file.seek(0)
    if file_size > MAX_FILE_SIZE:
        raise ValueError("File is too large")

    with open(target_file, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return str(target_file)

