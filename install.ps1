# manim-engine installer - ONE command (Windows).
#
#   Local (run from the repo root):
#       powershell -ExecutionPolicy Bypass -File .\install.ps1
#   Remote (once hosted - installs into ~\.manim-engine):
#       irm https://<host>/install.ps1 | iex
#
# Creates a Python venv, installs every Python dependency (manim + a bundled
# static ffmpeg via imageio-ffmpeg), then installs any missing system tools
# (ffmpeg / LaTeX) automatically via winget.
param([string]$Source = "")

$ErrorActionPreference = "Stop"
$InstallUrl = if ($env:MANIM_ENGINE_URL) { $env:MANIM_ENGINE_URL } else { "https://github.com/USER/manim-engine/archive/refs/heads/main.tar.gz" }
$Dest = if ($env:MANIM_ENGINE_DEST) { $env:MANIM_ENGINE_DEST } else { Join-Path $HOME ".manim-engine" }

Write-Host "==> [0/4] manim-engine installer"

if (-not $Source) {
    if (Test-Path ".\pyproject.toml") {
        $Source = (Get-Location).Path
    } else {
        Write-Host "    downloading $InstallUrl"
        $tmp = Join-Path ([IO.Path]::GetTempPath()) "manim-engine-$([guid]::NewGuid())"
        New-Item -ItemType Directory -Path $tmp | Out-Null
        $tgz = Join-Path $tmp "repo.tgz"
        Invoke-RestMethod -Uri $InstallUrl -OutFile $tgz
        tar -xzf $tgz -C $tmp
        $extracted = Get-ChildItem $tmp -Directory | Select-Object -First 1
        if (Test-Path $Dest) { Remove-Item -Recurse -Force $Dest }
        New-Item -ItemType Directory -Path (Split-Path $Dest) -Force | Out-Null
        Move-Item $extracted.FullName $Dest
        Remove-Item -Recurse -Force $tmp
        $Source = $Dest
    }
}

Set-Location $Source
$py = Join-Path $PWD ".venv\Scripts\python.exe"
$me = Join-Path $PWD ".venv\Scripts\manim-engine.exe"

Write-Host "==> [1/4] Python virtual environment"
if (-not (Test-Path $py)) { python -m venv .venv }

Write-Host "==> [2/4] Python packages (manim, imageio-ffmpeg, ...)"
if (Get-Command uv -ErrorAction SilentlyContinue) {
    uv pip install --python $py --quiet $PWD
} else {
    & $py -m pip install --upgrade pip --quiet
    & $py -m pip install --quiet $PWD
}

Write-Host "==> [3/4] System tools (ffmpeg, LaTeX) - auto-install if missing"
& $me doctor --fix

Write-Host "==> [4/4] Verify"
& $me doctor

Write-Host ""
Write-Host "Done."
Write-Host "    Binary:   $me"
Write-Host "    Activate: $PWD\.venv\Scripts\Activate.ps1"
Write-Host "    Next:     manim-engine new my-plan.json"
