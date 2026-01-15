from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.utils.file_stream import save_upload_stream, delete_existing_uploads, save_bytes_stream
from app.services.scan_pipeline import scan_all
import asyncio
import logging
import zipfile
import io
from typing import List, Optional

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


@router.post("/upload_folder")
async def upload_folder(zip_file: Optional[UploadFile] = File(None), files: Optional[List[UploadFile]] = File(None), file: Optional[List[UploadFile]] = File(None)):
    """Accept either a zip file (single UploadFile) or multiple files and run scans on each file inside.

    - If a zip is provided, it will be extracted in-memory and each member file scanned.
    - If multiple files are provided, each file will be saved and scanned.
    """
    logger.info("Upload folder request received")

    try:
        # Remove previous uploads
        logger.debug("Deleting existing uploads")
        delete_existing_uploads()

        if zip_file:
            logger.debug(f"Processing uploaded zip: {zip_file.filename}")
            data = await zip_file.read()
            try:
                z = zipfile.ZipFile(io.BytesIO(data))
            except zipfile.BadZipFile:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is not a valid zip archive")

            results_list = []
            for member in z.namelist():
                # skip directories
                if member.endswith("/"):
                    continue
                try:
                    with z.open(member) as f:
                        file_bytes = f.read()
                except Exception:
                    logger.exception("Failed to read member from zip: %s", member)
                    continue

                # save member bytes and scan
                path = save_bytes_stream(file_bytes)
                result = scan_all(path)
                if asyncio.iscoroutine(result):
                    result = await result

                if result is None:
                    res, score = None, None
                elif isinstance(result, tuple) and len(result) == 2:
                    res, score = result
                else:
                    res, score = result, None

                results_list.append({"file": member, "scan_results": res, "threat_score": score})

            return {"results": results_list}

        # support both `files` and repeated `file` form fields (curl using -F 'file=@...')
        uploaded_files = []
        if files:
            uploaded_files.extend(files)
        if file:
            uploaded_files.extend(file)

        if uploaded_files:
            results_list = []
            for f in uploaded_files:
                logger.debug(f"Saving uploaded file: {f.filename}")
                path = await save_upload_stream(f)
                result = scan_all(path)
                if asyncio.iscoroutine(result):
                    result = await result

                if result is None:
                    res, score = None, None
                elif isinstance(result, tuple) and len(result) == 2:
                    res, score = result
                else:
                    res, score = result, None

                results_list.append({"file": f.filename, "scan_results": res, "threat_score": score})

            return {"results": results_list}

        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provide a zip file or multiple files to upload")

    except HTTPException:
        raise
    except Exception:
        logger.exception("Error processing upload folder")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")


