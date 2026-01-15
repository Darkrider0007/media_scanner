import aiofiles
import os
import shutil
from uuid import uuid4
import logging

UPLOAD_DIR = "storage/uploads"
logger = logging.getLogger(__name__)


def delete_existing_uploads():
    """Remove all existing uploads before saving a new file."""
    try:
        if not os.path.exists(UPLOAD_DIR):
            logger.info(f"OS Path not exists: {UPLOAD_DIR}")
            return

        # Remove all files and subdirectories but keep the main directory
        for entry in os.listdir(UPLOAD_DIR):
            path = os.path.join(UPLOAD_DIR, entry)
            try:
                if os.path.isfile(path) or os.path.islink(path):
                    os.unlink(path)
                elif os.path.isdir(path):
                    shutil.rmtree(path)
            except Exception:
                logger.exception("Failed to remove entry: %s", path)
        logger.info(f"Deleted all existing uploads in: {UPLOAD_DIR}")
    except Exception:
        logger.exception("Failed to delete existing uploads in: %s", UPLOAD_DIR)


async def save_upload_stream(upload_file):
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_id = str(uuid4())
    path = os.path.join(UPLOAD_DIR, file_id)

    try:
        async with aiofiles.open(path, "wb") as out:
            while chunk := await upload_file.read(1024 * 1024):  # 1MB chunks
                await out.write(chunk)
        return path
    except Exception:
        logger.exception("Error saving upload to: %s", path)
        # Attempt to remove any partial file
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            logger.exception("Failed to remove partial file: %s", path)
        raise


async def save_bytes_stream(data: bytes):
    """Save raw bytes to a new upload file and return the path."""
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_id = str(uuid4())
    path = os.path.join(UPLOAD_DIR, file_id)

    try:
        async with aiofiles.open(path, "wb") as out:
            await out.write(data)
        return path
    except Exception:
        logger.exception("Error saving bytes to: %s", path)
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            logger.exception("Failed to remove partial file: %s", path)
        raise
