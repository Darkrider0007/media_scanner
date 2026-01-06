from app.scanners import clamav_scanner, smoothglue_scanner, openshield_scanner
from app.core.scoring import calculate_score
import csv
import logging

logger = logging.getLogger(__name__)
CSV_LOG = "app/logs/final_report.csv"

def scan_all(path):
    logger.info(f"Starting scan for file at: {path}")

    # run scanners with error handling per scanner to avoid one failure stopping others
    results = {}
    try:
        results["clamav"] = clamav_scanner.scan(path)
    except Exception as e:
        logger.exception(f"Error running clamav scanner for {path}: {e}")
        results["clamav"] = None

    try:
        results["smoothglue"] = smoothglue_scanner.scan(path)
    except Exception as e:
        logger.exception(f"Error running smoothglue scanner for {path}: {e}")
        results["smoothglue"] = None

    try:
        results["openshield"] = openshield_scanner.scan(path)
    except Exception as e:
        logger.exception(f"Error running openshield scanner for {path}: {e}")
        results["openshield"] = None

    logger.info("Scan completed - results withheld")

    # calculate score with handling
    try:
        score = calculate_score(results)
    except Exception as e:
        logger.exception(f"Error calculating score for {path}: {e}")
        score = None

    logger.info(f"Calculated threat score: {score}")

    # log to CSV, handle IO errors
    try:
        with open(CSV_LOG, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([path, *results.values(), score])
        logger.info(f"Logged scan results to {CSV_LOG}")
    except Exception as e:
        logger.exception(f"Error logging scan results to {CSV_LOG} for {path}: {e}")

    # modify results to return format
    if results["clamav"] == False:
        results["clamav"] = "No Threats Found"
    else:
        results["clamav"] = "Threats Detected"

    if results["smoothglue"] == False:
        results["smoothglue"] = "No Threats Found"
    else:
        results["smoothglue"] = "Threats Detected"

    if results["openshield"] == False:
        results["openshield"] = "No Threats Found"
    else:
        results["openshield"] = "Threats Detected"
    
    if score is None:
        score = -1 

    return results, score
