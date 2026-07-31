#!/usr/bin/env sh
# manim-engine installer — ONE command.
#
#   Local (run from the repo root):
#       sh install.sh
#   Remote (once hosted — installs into ~/.manim-engine):
#       curl -fsSL https://<host>/install.sh | sh
#
# Creates a Python venv, installs every Python dependency (manim + a bundled
# static ffmpeg via imageio-ffmpeg), then installs any missing system tools
# (ffmpeg / LaTeX) automatically with winget, brew, or apt via `doctor --fix`.
set -e

INSTALL_URL="${MANIM_ENGINE_URL:-https://github.com/USER/manim-engine/archive/refs/heads/main.tar.gz}"
DEST="${MANIM_ENGINE_DEST:-$HOME/.manim-engine}"

echo "==> [0/4] manim-engine installer"

# Resolve the source: explicit path/URL arg > current dir if it's the repo > download.
SRC=""
if [ -n "$1" ]; then
    SRC="$1"
elif [ -f ./pyproject.toml ]; then
    SRC="$(pwd)"
fi

if [ -z "$SRC" ]; then
    echo "    downloading $INSTALL_URL"
    tmp="$(mktemp -d)"
    if command -v curl >/dev/null 2>&1; then
        curl -fsSL "$INSTALL_URL" -o "$tmp/repo.tgz"
    elif command -v wget >/dev/null 2>&1; then
        wget -q "$INSTALL_URL" -O "$tmp/repo.tgz"
    else
        echo "    need curl or wget to download the engine"
        exit 1
    fi
    tar -xzf "$tmp/repo.tgz" -C "$tmp"
    SRC="$tmp/$(ls "$tmp" | grep -v repo.tgz | head -n1)"
    if [ -n "$MANIM_ENGINE_DEST" ] || [ "$DEST" != "$HOME/.manim-engine" ] || [ -d "$DEST" ]; then
        rm -rf "$DEST" 2>/dev/null || true
        mkdir -p "$(dirname "$DEST")"
        mv "$SRC" "$DEST"
        SRC="$DEST"
    fi
    echo "    source: $SRC"
else
    echo "    using local source: $SRC"
fi

cd "$SRC" || { echo "    cannot enter $SRC"; exit 1; }

PY=python3
command -v python >/dev/null 2>&1 && PY=python

if [ -f .venv/Scripts/python.exe ]; then
    VP=.venv/Scripts/python.exe
    ME=.venv/Scripts/manim-engine.exe
else
    VP=.venv/bin/python
    ME=.venv/bin/manim-engine
fi

echo "==> [1/4] Python virtual environment"
[ -x "$VP" ] || "$PY" -m venv .venv

echo "==> [2/4] Python packages (manim, imageio-ffmpeg, ...)"
if command -v uv >/dev/null 2>&1; then
    uv pip install --python "$VP" --quiet .
else
    "$VP" -m pip install --upgrade pip --quiet
    "$VP" -m pip install --quiet .
fi

echo "==> [3/4] System tools (ffmpeg, LaTeX) — auto-install if missing"
"$ME" doctor --fix

echo "==> [4/4] Verify"
"$ME" doctor

echo ""
echo "Done."
echo "    Binary:   $ME"
echo "    Activate: source $(pwd)/.venv/bin/activate     (Windows: $(pwd)\\\.venv\\Scripts\\Activate.ps1)"
echo "    Next:     manim-engine new my-plan.json"
