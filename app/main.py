from fastapi import FastAPI
from app.api.upload import router
from app.core.logging_config import setup_logging

setup_logging()

app = FastAPI(title="Media Malware Scanner")
app.include_router(router)
