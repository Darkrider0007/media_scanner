from pathlib import Path
from clamd import ConnectionError as ClamConnectionError
from smoothglue_malware_scan.scanners.clamav import ClamAVScanner
from smoothglue_malware_scan.exceptions import MalwareFoundException
import json, datetime
import logging

logger = logging.getLogger(__name__)

LOG_FILE = "app/logs/smoothglue.json"

scanner = ClamAVScanner("localhost", 3310)


def scan(path: str | Path):
    path_obj = Path(path)
    detected = False
    threat = None
    error = None

    try:
        with open(path_obj, "rb") as f:
            try:
                scanner.scan_stream(f)
            except MalwareFoundException as exc:
                detected = True
                threat = str(exc)
            except ClamConnectionError as exc:
                error = f"ClamAV connection failed: {exc}"
            except Exception as exc:
                error = f"SmoothGlue scan error: {exc}"
    except FileNotFoundError as exc:
        error = f"File not found: {exc}"
    except PermissionError as exc:
        error = f"Permission denied: {exc}"
    except Exception as exc:
        error = f"Failed to open file for scanning: {exc}"

    log = {
        "engine": "SmoothGlue",
        "file": str(path_obj),
        "detected": detected,
        "threat": threat,
        "error": error,
        "time": datetime.datetime.utcnow().isoformat()
    }

    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(log) + "\n")
    except Exception as exc:
        logger.exception("Failed to write scan log: %s", exc)

    return detected
