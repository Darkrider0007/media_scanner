import subprocess
import json
import traceback
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

LOG_DIR = Path("logs/clamav")
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = "app/logs/clamav.json"

CLAMAV_PATH = r"C:\Program Files\ClamAV\clamscan.exe"

def scan(file_path: Path | str):
    logger.info(f"Scanning file with ClamAV: {file_path}")
    """Scan a file using ClamAV subprocess"""
    file_path_obj = Path(file_path)
    result_file = LOG_DIR / f"{file_path_obj.name}.json"

    try:
        cmd = [CLAMAV_PATH, str(file_path_obj)]
        proc = subprocess.run(cmd, capture_output=True, text=True)

        logger.info(f"ClamAV scan completed for: {file_path} with return code {proc.returncode}")

        # Prepare JSON log
        log = {
            "file": str(file_path),
            "output": proc.stdout,
            "error": proc.stderr,
            "returncode": proc.returncode
        }

        try:
            with result_file.open("w", encoding="utf-8") as f:
                json.dump(log, f, indent=4)
            with open(LOG_FILE, "a") as f:
                f.write(json.dumps(log) + "\n")
        except Exception:
            logger.exception("Failed to write ClamAV result file")
        # Threat score: infected = 100, clean = 0
        score = 100 if "FOUND" in proc.stdout else 0
        logger.info(f"Threat score for {file_path}: {score}")
        return False if score == 0 else True

    except Exception:
        err_trace = traceback.format_exc()
        logger.exception(f"Exception while scanning file: {file_path}")
        log = {
            "file": str(file_path),
            "output": None,
            "error": err_trace,
            "returncode": None
        }
        try:
            with result_file.open("w", encoding="utf-8") as f:
                json.dump(log, f, indent=4)
            
            with open(LOG_FILE, "a") as f:
                f.write(json.dumps(log) + "\n")
                
        except Exception:
            logger.exception("Failed to write error result file")
        # Use -1 to indicate scan error
        return log, -1
