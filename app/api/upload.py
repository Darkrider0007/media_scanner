from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.utils.file_stream import save_upload_stream, delete_existing_uploads
from app.services.scan_pipeline import scan_all
import asyncio
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/upload")
async def upload(file: UploadFile = File(...)):
    logger.info(f"Upload request received for file: {file.filename}")

    try:
        # Delete existing uploads
        logger.debug("Deleting existing uploads")
        delete_existing_uploads()

        # Save uploaded file
        logger.debug(f"Saving uploaded file: {file.filename}")
        path = await save_upload_stream(file)
        logger.info(f"File saved successfully at: {path}")

        # Run scan pipeline
        logger.debug(f"Starting scan pipeline for: {path}")
        result = scan_all(path)

        if asyncio.iscoroutine(result):
            result = await result
            logger.info("Scan completed asynchronously")

        if result is None:
            results, score = None, None
            logger.warning("No scan results returned")

        elif isinstance(result, tuple) and len(result) == 2:
            results, score = result
            logger.info(f"Scan results and score obtained - Score: {score}")

        else:
            results, score = result, None
            logger.warning("Scan results obtained without score")

        logger.info(f"Scan processing completed for: {file.filename}")
        return {
            "file": file.filename,
            "scan_results": results,
            "threat_score": score
        }

    except Exception:
        logger.exception("Error processing upload")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")
