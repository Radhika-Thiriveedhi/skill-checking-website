"""Safe file upload storage and retrieval utilities."""

import os
import uuid
from typing import Optional, Tuple
from werkzeug.utils import secure_filename
from app.utils.validators import validate_file_extension


def save_uploaded_file(
    file_storage,
    target_folder: str,
    allowed_extensions: set,
    prefix: str = "file",
) -> Tuple[Optional[dict], Optional[str]]:
    """
    Validate and save an uploaded Werkzeug FileStorage safely.

    Returns (metadata_dict, error_message).
    """
    if not file_storage or not getattr(file_storage, "filename", ""):
        return None, None

    original_name = file_storage.filename
    if not validate_file_extension(original_name, allowed_extensions):
        allowed_str = ", ".join(sorted(allowed_extensions))
        return None, f"Unsupported file type for '{original_name}'. Allowed: {allowed_str}."

    os.makedirs(target_folder, exist_ok=True)
    safe_original = secure_filename(original_name) or "upload.bin"
    ext = safe_original.rsplit(".", 1)[1].lower() if "." in safe_original else "bin"
    stored_name = f"{prefix}_{uuid.uuid4().hex[:10]}_{safe_original}"
    full_path = os.path.join(target_folder, stored_name)
    file_storage.save(full_path)
    file_size = os.path.getsize(full_path)

    return {
        "original_filename": safe_original,
        "stored_filename": stored_name,
        "file_path": full_path,
        "file_size": file_size,
        "file_type": ext,
    }, None


def delete_uploaded_file(file_path: Optional[str]) -> bool:
    """Delete a file from disk if it exists without raising on missing files."""
    if not file_path:
        return False
    try:
        if os.path.isfile(file_path):
            os.remove(file_path)
            return True
    except OSError:
        return False
    return False


def resolve_safe_path(base_dir: str, relative_or_stored_path: str) -> Optional[str]:
    """Ensure resolved path remains strictly inside base_dir (rejects sibling-prefix & ..)."""
    if not relative_or_stored_path:
        return None
    real_base = os.path.realpath(base_dir)
    candidate = (
        relative_or_stored_path
        if os.path.isabs(relative_or_stored_path)
        else os.path.join(real_base, relative_or_stored_path)
    )
    real_target = os.path.realpath(candidate)
    if not real_target.startswith(real_base + os.sep):
        return None
    return real_target if os.path.isfile(real_target) else None
