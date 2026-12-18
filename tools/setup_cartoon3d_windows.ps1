$ErrorActionPreference = "Stop"
Write-Host "=== The Last Page / Cartoon 3D setup ==="
if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python Launcher (py.exe) was not found. Install Python 3.10+ and enable the Python Launcher."
}
$py = "py"
& $py -3 --version
if ($LASTEXITCODE -ne 0) { throw "Python 3.10+ is required." }
Write-Host "Installing Python dependencies..."
& $py -3 -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }
& $py -3 -m pip install numpy opencv-python
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }
Write-Host "Running automated tests..."
& $py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Tests failed. Copy the full error output and send it in ChatGPT." }
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Warning "FFmpeg was not found on PATH. Tests passed, but MP4 export needs FFmpeg. Install FFmpeg and reopen PowerShell."
} else {
    Write-Host "FFmpeg found."
}
Write-Host "Setup and tests completed."
