import subprocess
import json, datetime
import logging

logger = logging.getLogger(__name__)

LOG_FILE = "app/logs/openshield.json"

def scan(path):
    """Scan a file using OpenShield subprocess"""
    logger.info(f"Scanning file with OpenShield: {path}")
    try:
        result = subprocess.run(
            ["openshield", "scan", path],
            capture_output=True,
            text=True
        )

        logger.info(f"OpenShield scan completed for: {path} with return code {result.returncode}")
        detected = "infected" in (result.stdout or "").lower()

        log = {
            "engine": "OpenShield",
            "file": path,
            "detected": detected,
            "output": result.stdout,
            "time": datetime.datetime.utcnow().isoformat()
        }

        try:
            with open(LOG_FILE, "a") as f:
                f.write(json.dumps(log) + "\n")
        except Exception:
            logger.exception("Failed to write OpenShield log")

        return detected

    except FileNotFoundError as e:
        logger.exception("OpenShield executable not found")
        error_log = {
            "engine": "OpenShield",
            "file": path,
            "detected": False,
            "error": str(e),
            "time": datetime.datetime.utcnow().isoformat()
        }
        try:
            with open(LOG_FILE, "a") as f:
                f.write(json.dumps(error_log) + "\n")
        except Exception:
            logger.exception("Failed to write OpenShield error log")
        return False

    except Exception as e:
        logger.exception("OpenShield scan failed")
        error_log = {
            "engine": "OpenShield",
            "file": path,
            "detected": False,
            "error": str(e),
            "time": datetime.datetime.utcnow().isoformat()
        }
        try:
            with open(LOG_FILE, "a") as f:
                f.write(json.dumps(error_log) + "\n")
        except Exception:
            logger.exception("Failed to write OpenShield error log")
        return False
