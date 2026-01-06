# ClamAV Setup Guide (Windows Focused)

This document explains how to install, configure, and verify **ClamAV** for use with a Python/FastAPI malware scanning service.
Windows is covered in detail. Linux and macOS guidance is included for portability.

---

## 1. What is ClamAV?

ClamAV is an open-source antivirus engine used for:

* Malware detection
* Virus signature scanning
* File and stream scanning

In this project, ClamAV is used as a **core scanning engine** for large media files (images/videos up to several GB).

---

## 2. Windows Installation (Recommended Method)

### 2.1 Download Installer

Download the official Windows installer from:

[https://www.clamav.net/downloads](https://www.clamav.net/downloads)

Choose:

* **Windows 64-bit (MSI)**

---

### 2.2 Install ClamAV

During installation:

* Keep the default install path

  ```
  C:\Program Files\ClamAV
  ```

* Allow installation of:

  * `clamscan.exe`
  * `freshclam.exe`
* Windows Defender may warn — allow it

---

## 3. Configure ClamAV (Required on Windows)

ClamAV does **not** work out-of-the-box on Windows until config files are created.

### 3.1 Create Config Files

Navigate to:

```
C:\Program Files\ClamAV\conf_examples
```

Copy and rename:

```
clamd.conf.sample      → clamd.conf
freshclam.conf.sample  → freshclam.conf
```

Place the renamed files in:

```
C:\Program Files\ClamAV
```

---

### 3.2 Minimal Required Edits

Open `freshclam.conf` and ensure:

* The line `Example` is **commented or removed**
* This line exists (or leave default):

  ```
  DatabaseMirror database.clamav.net
  ```

Open `clamd.conf` and ensure:

* The line `Example` is **commented or removed**
* Enable TCP socket (recommended for services):

  ```
  TCPSocket 3310
  TCPAddr 127.0.0.1
  ```

---

## 4. Update Virus Signatures

Run PowerShell **as Administrator**:

```powershell
cd "C:\Program Files\ClamAV"
.\freshclam.exe
```

Expected result:

* Signature databases download successfully
* No configuration errors

---

## 5. Verify Installation

### 5.1 Check Version

```powershell
& "C:\Program Files\ClamAV\clamscan.exe" --version
```

Expected:

```
ClamAV 1.x.x
```

---

### 5.2 Scan a Known Clean File

```powershell
& "C:\Program Files\ClamAV\clamscan.exe" "C:\Windows\System32\notepad.exe"
```

Expected:

```
notepad.exe: OK
```

---

### 5.3 Test Malware Detection (EICAR)

Create test file:

```powershell
Set-Content eicar.txt 'X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*' -NoNewline
```

Scan it:

```powershell
& "C:\Program Files\ClamAV\clamscan.exe" eicar.txt
```

Expected:

```
Eicar-Test-Signature FOUND
```

---

## 6. Using ClamAV with Python (Windows)

### Important Notes

* Python **virtual environments do NOT include ClamAV**
* ClamAV is a **system-level binary**
* Python calls ClamAV using `subprocess`

Always use the **absolute path**:

```
C:\Program Files\ClamAV\clamscan.exe
```

Example:

```python
subprocess.run(
    [r"C:\Program Files\ClamAV\clamscan.exe", file_path],
    capture_output=True,
    text=True
)
```

---

## 7. Linux Setup (Brief)

### Install

Ubuntu/Debian:

```bash
sudo apt update
sudo apt install clamav clamav-daemon
```

Update signatures:

```bash
sudo freshclam
```

Scan:

```bash
clamscan file.mp4
```

Daemon socket (default):

```
/var/run/clamav/clamd.ctl
```

---

## 8. macOS Setup (Brief)

Using Homebrew:

```bash
brew install clamav
```

Copy configs:

```bash
cp /opt/homebrew/etc/clamav/*.sample /opt/homebrew/etc/clamav/
```

Update:

```bash
freshclam
```

Scan:

```bash
clamscan file.jpg
```

---

## 9. Performance & Large Files

Recommended settings:

* Use **file-based scanning**, not in-memory
* Stream uploads to disk first
* Scan completed files in one pass
* Avoid scanning partial uploads

ClamAV can handle **multi-GB files safely** if disk I/O is used.

---

## 10. Security Notes

* Do NOT expose ClamAV ports publicly
* Keep signature updates automated
* Treat scan results as **one layer**, not absolute truth
* Combine with behavioral or heuristic scanners
