# Media Scanner (FastAPI)

A lightweight malware scanning service for large media files (images/videos, multi‑GB safe via streamed I/O). It exposes a simple HTTP endpoint to upload a file, streams it to disk, and runs multiple scanners:

- ClamAV (signature antivirus)
- SmoothGlue ClamAV stream scanner
- OpenShield CLI scanner

Results are logged to JSON files and aggregated into a CSV with a simple threat score.

---

### Key Features

- FastAPI app with a single `POST /upload` endpoint
- Streams uploads to `storage/uploads/` without loading entire files into memory
- Runs ClamAV via subprocess, SmoothGlue via daemon (`clamd`), and OpenShield via CLI
- Writes per‑engine logs under `app/logs/` and appends a row to `app/logs/final_report.csv`

## Project Layout

- App entrypoint: [app/main.py](app/main.py)
- Upload API: [app/api/upload.py](app/api/upload.py)
- Pipeline: [app/services/scan_pipeline.py](app/services/scan_pipeline.py)
- File streaming: [app/utils/file_stream.py](app/utils/file_stream.py)
- Scanners: [app/scanners/clamav_scanner.py](app/scanners/clamav_scanner.py), [app/scanners/smoothglue_scanner.py](app/scanners/smoothglue_scanner.py), [app/scanners/openshield_scanner.py](app/scanners/openshield_scanner.py)
- Logs: [app/logs](app/logs)

---

### API

- `file`: uploaded filename
- `scan_results`: per‑engine status
- `threat_score`: aggregated score

Example requests:

```bash
# curl (Windows, macOS, Linux)
curl -F "file=@/path/to/file.mp4" http://127.0.0.1:8000/upload
```

```powershell
# PowerShell 7+
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/upload -Form @{ file = Get-Item "C:\path\to\file.mp4" }
```

### Swagger Docs

- **OpenAPI & UI endpoints:** FastAPI exposes the OpenAPI schema and automatically provides two UI views:
  - Swagger UI: `/docs`
  - ReDoc: `/redoc`
  - Raw OpenAPI JSON: `/openapi.json`

- **Auto-open on startup:** This project attempts to open the Swagger UI in your default browser when the application starts. It uses the `HOST` and `PORT` environment variables (if set) to construct the docs URL; otherwise it defaults to `127.0.0.1:8000`.

- **Run examples:**

```bash
# start with uvicorn (default host/port shown in README)
uvicorn app.main:app --host 127.0.0.1 --port 8000

# or specify host/port via environment variables
HOST=0.0.0.0 PORT=8000 uvicorn app.main:app --host 0.0.0.0 --port 8000
```

- If your browser does not open automatically, visit `http://<host>:<port>/docs` (for example, `http://127.0.0.1:8000/docs`) to access the Swagger UI.

---

### Windows Quick Start (Recommended)

Prerequisites:

- Python 3.10+
- PowerShell (Run as Administrator for ClamAV updates)
- ClamAV installed and configured (see [CLAMAV_SETUP.md](CLAMAV_SETUP.md))

1) Install ClamAV and update signatures

- Follow [CLAMAV_SETUP.md](CLAMAV_SETUP.md) sections 2–5
- Ensure `freshclam` completes without errors

2) Generate a dependency lock file (first‑time only)

```powershell
# Uses pip‑tools to create requirements.lock from requirements.txt
python -m pip install pip-tools
pip-compile -o requirements.lock requirements.txt
```

3. Run the setup script (creates venv, installs deps, starts server)

```powershell
# From repo root
./setup.ps1
```

The app starts with Uvicorn on `http://127.0.0.1:8000` and serves the upload endpoint.

Notes:

- The ClamAV subprocess path is hard‑coded for Windows in [app/scanners/clamav_scanner.py](app/scanners/clamav_scanner.py) as `C:\\Program Files\\ClamAV\\clamscan.exe`. Adjust it if you installed elsewhere.
- SmoothGlue connects to `clamd` at `localhost:3310`. Ensure the daemon is running and accessible.

---

### Linux/macOS Manual Setup

1) Install ClamAV and update signatures

- Linux (Debian/Ubuntu): `sudo apt install clamav clamav-daemon && sudo freshclam`
- macOS (Homebrew): `brew install clamav && freshclam`
- For details, see [CLAMAV_SETUP.md](CLAMAV_SETUP.md) sections 7–8

2) Create and activate a virtual environment, then install deps

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

1) Prepare directories (created on first run, but safe to ensure):

- `storage/uploads`
- `app/logs` with files: `clamav.json`, `openshield.json`, `smoothglue.json`, `final_report.csv`

1) Start the server

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Platform Notes:

- Edit the ClamAV path in [app/scanners/clamav_scanner.py](app/scanners/clamav_scanner.py) to `clamscan` (on PATH) or your installation path.
- Ensure `clamd` is enabled and listening on `127.0.0.1:3310` for SmoothGlue; see daemon config in [CLAMAV_SETUP.md](app/CLAMAV_SETUP.md).

---

### ClamAV Setup & License Reference

- Local guide: [CLAMAV_SETUP.md](CLAMAV_SETUP.md)
- Official downloads and docs: <https://www.clamav.net/downloads>
- ClamAV is a GNU-licensed project; consult the official site for current licensing details and terms.

---

### Troubleshooting

- ClamAV not found: verify `clamscan` path in [app/scanners/clamav_scanner.py](app/scanners/clamav_scanner.py) and that signatures are updated (`freshclam`).
- SmoothGlue connection error: ensure `clamd` is running with `TCPSocket 3310` and `TCPAddr 127.0.0.1` (see [CLAMAV_SETUP.md](CLAMAV_SETUP.md)).
- OpenShield CLI missing: install `openshield` CLI or remove that scanner from the pipeline.
- Permission issues: run terminal as Administrator (Windows) or fix file/dir permissions on Linux/macOS.

---

### Contributing

See the contribution guidelines in [contributes.md](contributes.md).

---

### Folder Upload API

- **Endpoint:** `POST /upload_folder`
- **Accepts:**
 	- A single zip archive via form field `zip_file` (multipart/form-data). The server will extract the archive in-memory and scan each file member.
 	- Multiple files via repeated form fields named `file` (curl: `-F 'file=@...')` or via the `files` field (array of UploadFile).
- **Behavior:**
 	- The endpoint removes any previous uploads by calling `delete_existing_uploads()` before saving new files.
 	- Each file is saved to the `storage/uploads/` directory and passed to the existing pipeline (`scan_all`) so the same scanners and logging apply.
 	- Results are appended to `app/logs/final_report.csv` and the endpoint returns JSON with an array `results` containing objects with keys: `file`, `scan_results`, and `threat_score`.
- **Memory note:**
 	- Normal file uploads are streamed to disk to avoid large memory usage. When uploading a zip archive the server reads the archive into memory to iterate its members — avoid extremely large zip files if memory is limited.
- **Examples**

Zip archive (each member scanned):

```bash
curl -X POST -F "zip_file=@/path/to/archive.zip" http://127.0.0.1:8000/upload_folder
```

Multiple files (repeat `file` field):

```bash
curl -X POST \
 -F "file=@/C:/Users/rohan/Downloads/Solo Leveling/S02E13.mkv" \
 -F "file=@/C:/Users/rohan/Downloads/Solo Leveling/S02E12.mkv" \
 -F "file=@/C:/Users/rohan/Downloads/Solo Leveling/S02E11.mkv" \
 http://127.0.0.1:8000/upload_folder
```

Windows PowerShell example (multiple files):

```powershell
# PowerShell 7+
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/upload_folder -Form @{ file = Get-Item "C:\path\to\file1.mkv"; file = Get-Item "C:\path\to\file2.mkv" }
```