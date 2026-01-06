# Contribution Guidelines

Thanks for your interest in contributing to Media Scanner! To keep things smooth and safe, please follow these guidelines.

## Getting Started
- Fork the repository and create a feature branch from `main`.
- Use a local virtual environment and install dependencies.
- Prefer Windows for development if using the default ClamAV path; Linux/macOS are supported with small adjustments (see below).

## Environment Setup
- Windows: run `./setup.ps1` (generates venv, installs deps, starts server). Create `requirements.lock` first using pip-tools if not present.
- Linux/macOS:
  - `python3 -m venv .venv && source .venv/bin/activate`
  - `pip install -r requirements.txt`
  - `uvicorn app.main:app --host 127.0.0.1 --port 8000`
- ClamAV:
  - Windows: follow `CLAMAV_SETUP.md` and ensure `clamscan.exe` path matches the setting in `app/scanners/clamav_scanner.py`.
  - Linux/macOS: install ClamAV (`clamav`/`clamav-daemon`) and ensure `clamd` listens on `127.0.0.1:3310` for SmoothGlue.

## Development Standards
- Keep changes focused and minimal; avoid unrelated refactors.
- Follow existing code style and structure (modules under `app/`).
- Avoid inline comments unless necessary; use clear naming over comments.
- Update documentation when behavior or setup changes.

## Commit & PR Process
- Write clear, descriptive commit messages.
- Open a Pull Request with:
  - A concise summary of the change
  - Setup/usage notes if applicable
  - Screenshots or sample responses for API changes
- Keep PRs small and atomic; larger efforts should be split across multiple PRs.
- Link related issues and reference any external dependencies or tooling changes.

## Testing & Validation
- Manually test `POST /upload` with a small file to verify all scanners run and logs are written.
- Verify `app/logs/*` JSON files and `app/logs/final_report.csv` entries are created.
- If you add configuration toggles, include sensible defaults and document them.

## Security & Privacy
- Do not commit malware samples or sensitive files.
- Treat scanner results as one layer of defense; note limitations in docs when relevant.

## Licensing Notes
- The project integrates ClamAV (GNU-licensed). Review the official ClamAV license and usage terms for redistribution and packaging considerations.

## Reporting Issues
- Include OS, Python version, steps to reproduce, and relevant logs.
- For scanner errors, attach snippets from `app/logs/*.json` if possible.

We appreciate your contributions — thank you!
