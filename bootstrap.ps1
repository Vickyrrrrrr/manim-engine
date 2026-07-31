# manim-engine bootstrap — one command: venv + all Python packages + ffmpeg + LaTeX.
# Usage:  powershell -ExecutionPolicy Bypass -File .\bootstrap.ps1
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$venv = Join-Path $root ".venv"
$py = Join-Path $venv "Scripts\python.exe"
$me = Join-Path $venv "Scripts\manim-engine.exe"

Write-Host "==> [1/4] Python virtual environment: $venv"
if (-not (Test-Path $py)) {
    python -m venv $venv
    if (-not (Test-Path $py)) { Write-Host "FAIL: could not create venv (is Python 3.10+ installed?)"; exit 1 }
}

Write-Host "==> [2/4] Installing manim-engine + dependencies (manim, imageio-ffmpeg, ...)"
& $py -m pip install --upgrade pip --quiet
& $py -m pip install $root --quiet
if ($LASTEXITCODE -ne 0) { Write-Host "FAIL: pip install failed"; exit 1 }

Write-Host "==> [3/4] System tools (ffmpeg, LaTeX) via winget"
if (Get-Command winget -ErrorAction SilentlyContinue) {
    if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
        Write-Host "    installing ffmpeg (Gyan.FFmpeg)..."
        winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements | Out-Null
    } else { Write-Host "    ffmpeg already present" }
    if (-not (Get-Command pdflatex -ErrorAction SilentlyContinue)) {
        Write-Host "    installing MiKTeX (needed for MathTex; ~250 MB)..."
        winget install --id MiKTeX.MiKTeX -e --accept-source-agreements --accept-package-agreements | Out-Null
    } else { Write-Host "    pdflatex already present" }
} else {
    Write-Host "    winget not found - install ffmpeg + LaTeX manually (https://ffmpeg.org, https://miktex.org)"
}

Write-Host "==> [4/4] Doctor check"
& $me doctor
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "NOTE: ffmpeg/pdflatex may need a NEW terminal so PATH picks them up."
    Write-Host "On MiKTeX first run, allow it to install missing LaTeX packages automatically."
    exit 1
}
Write-Host ""
Write-Host "Done. Activate with:  $venv\Scripts\Activate.ps1"
Write-Host "Then run:            manim-engine new my-plan.json"
