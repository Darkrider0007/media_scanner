from fastapi import FastAPI
from app.api.upload import router
from app.core.logging_config import setup_logging
import threading
import time
import webbrowser
from os import getenv

setup_logging()

app = FastAPI(title="Media Malware Scanner")
app.include_router(router)


@app.on_event("startup")
async def _open_swagger_ui():
	"""Attempt to open the Swagger docs in the default browser on startup.

	Uses `HOST` and `PORT` environment variables if present, otherwise
	defaults to `127.0.0.1:8000` which matches the project's README.
	"""
	host = getenv("HOST", "127.0.0.1")
	port = getenv("PORT", "8000")
	url = f"http://{host}:{port}/docs"

	def _open():
		# small delay to let the server start accepting connections
		time.sleep(0.5)
		try:
			webbrowser.open(url)
		except Exception:
			pass

	threading.Thread(target=_open, daemon=True).start()
