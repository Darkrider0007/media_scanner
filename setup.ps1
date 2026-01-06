<#
  Media Scanner Environment Setup (Windows only)
#>

[CmdletBinding()]
param(
    [string]$VenvPath = ".venv",
    [string]$LockFile = "requirements.lock"
)

# ================= UI HELPERS =================
function Write-Section($t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }
function Write-Info($t)    { Write-Host "[INFO] $t" -ForegroundColor DarkCyan }
function Write-Success($t) { Write-Host "[OK]   $t" -ForegroundColor Green }
function Write-Warn($t)    { Write-Host "[WARN] $t" -ForegroundColor Yellow }
function Write-Fail($t)    { Write-Host "[ERROR] $t" -ForegroundColor Red }

function Show-Banner {
    Write-Host ""
    Write-Host "====================================" -ForegroundColor Magenta
    Write-Host "   Media Scanner Environment Setup" -ForegroundColor Magenta
    Write-Host "====================================" -ForegroundColor Magenta
    Write-Host "Creates venv, installs deps, prepares dirs"
    Write-Host ""
}

# ================= PATH SETUP =================
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Show-Banner

# ================= PYTHON DETECTION =================
Write-Section "Detecting Python"

$pythonExe  = $null
$pythonArgs = @()

if (Get-Command py -ErrorAction SilentlyContinue) {
    $pythonExe  = "py"
    $pythonArgs = @("-3")
}
elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonExe  = "python"
}
else {
    Write-Fail "Python 3 not found. Install Python and retry."
    exit 1
}

Write-Info "Using Python: $pythonExe $($pythonArgs -join ' ')"

# ================= VENV SETUP =================
Write-Section "Preparing virtual environment"

$venvFullPath = Join-Path $Root $VenvPath
$venvPython   = Join-Path $venvFullPath "Scripts\python.exe"

if (-not (Test-Path $venvFullPath)) {
    Write-Info "Creating virtual environment..."
    & $pythonExe @pythonArgs -m venv $venvFullPath
    if ($LASTEXITCODE -ne 0) {
        Write-Fail "Virtual environment creation failed."
        exit 1
    }
    Write-Success "Virtual environment created."
}
else {
    Write-Warn "Virtual environment already exists."
}

if (-not (Test-Path $venvPython)) {
    Write-Fail "Venv python not found at $venvPython"
    exit 1
}

# ================= PIP =================
Write-Section "Upgrading pip"
& $venvPython -m pip install --upgrade pip --disable-pip-version-check
Write-Success "pip upgraded."

# ================= DEPENDENCIES =================
Write-Section "Installing dependencies"

$lockPath = Join-Path $Root $LockFile
if (-not (Test-Path $lockPath)) {
    Write-Fail "requirements.lock not found."
    exit 1
}

& $venvPython -m pip install --disable-pip-version-check -r $lockPath
if ($LASTEXITCODE -ne 0) {
    Write-Fail "Dependency installation failed."
    exit 1
}
Write-Success "Dependencies installed."

# ================= LOG DIRECTORY & FILES =================
Write-Section "Ensuring log directory and files"

$logsDir = Join-Path $Root "app\logs"

# Ensure logs directory exists
if (-not (Test-Path $logsDir)) {
    New-Item -ItemType Directory -Path $logsDir -Force | Out-Null
    Write-Success "Created: $logsDir"
}
else {
    Write-Info "Exists: $logsDir"
}

# Required log files
$logFiles = @(
    "clamav.json",
    "openshield.json",
    "smoothglue.json",
    "final_report.csv"
)

foreach ($file in $logFiles) {
    $filePath = Join-Path $logsDir $file
    if (-not (Test-Path $filePath)) {
        New-Item -ItemType File -Path $filePath -Force | Out-Null
        Write-Success "Created log file: $file"
    }
    else {
        Write-Info "Log file exists: $file"
    }
}


# ================= Storage DIRECTORY =================
Write-Section "Ensuring storage directory"

$dirs = @(
    (Join-Path $Root "storage\uploads")
)

foreach ($dir in $dirs) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Success "Created: $dir"
    }
    else {
        Write-Info "Exists: $dir"
    }
}

# ================= GIT CHECK =================
Write-Section "Git checks"
if (Get-Command git -ErrorAction SilentlyContinue) {
    git rev-parse --is-inside-work-tree *> $null
    if ($LASTEXITCODE -eq 0) {
        Write-Info "Git repository detected."
    }
    else {
        Write-Warn "Not inside a git repository."
    }
}

# ================= ACTIVATE =================
Write-Section "Activating virtual environment"

$activateScript = Join-Path $venvFullPath "Scripts\Activate.ps1"

if (-not (Test-Path $activateScript)) {
    Write-Fail "Activate.ps1 not found at $activateScript"
    exit 1
}

. $activateScript
Write-Success "Virtual environment activated in current shell."


Write-Success "Setup complete."

# ================= RUN APPLICATION =================
Write-Section "Running application"
Write-Info "Starting uvicorn (CTRL+C to stop)..."

& $venvPython -m uvicorn app.main:app --host 127.0.0.1 --port 8000
if ($LASTEXITCODE -ne 0) {
    Write-Fail "uvicorn exited with code $LASTEXITCODE"
    exit $LASTEXITCODE
}
Write-Success "uvicorn stopped."