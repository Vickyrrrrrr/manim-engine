#!/usr/bin/env bash
# manim-engine bootstrap — one command: venv + all Python packages + ffmpeg + LaTeX.
# Usage:  bash bootstrap.sh
set -e

root="$(cd "$(dirname "$0")" && pwd)"
venv="$root/.venv"
py="$venv/bin/python"
me="$venv/bin/manim-engine"

echo "==> [1/4] Python virtual environment: $venv"
[ -x "$py" ] || python3 -m venv "$venv"

echo "==> [2/4] Installing manim-engine + dependencies (manim, imageio-ffmpeg, ...)"
"$py" -m pip install --upgrade pip --quiet
"$py" -m pip install "$root" --quiet

echo "==> [3/4] System tools (ffmpeg, LaTeX)"
if ! command -v ffmpeg >/dev/null 2>&1; then
    if command -v apt-get >/dev/null 2>&1; then
        echo "    installing ffmpeg via apt..."
        sudo apt-get install -y ffmpeg
    elif command -v brew >/dev/null 2>&1; then
        echo "    installing ffmpeg via brew..."
        brew install ffmpeg
    else
        echo "    WARNING: install ffmpeg manually (https://ffmpeg.org)"
    fi
else
    echo "    ffmpeg already present"
fi
if ! command -v pdflatex >/dev/null 2>&1; then
    if command -v apt-get >/dev/null 2>&1; then
        echo "    installing TeX Live via apt (needed for MathTex)..."
        sudo apt-get install -y texlive-latex-extra texlive-fonts-recommended
    elif command -v brew >/dev/null 2>&1; then
        echo "    installing MacTeX via brew (large)..."
        brew install --cask mactex-no-gui
    else
        echo "    WARNING: install a LaTeX engine manually (https://tug.org/texlive)"
    fi
else
    echo "    pdflatex already present"
fi

echo "==> [4/4] Doctor check"
"$me" doctor || { echo "NOTE: open a new terminal so PATH picks up new tools."; exit 1; }

echo ""
echo "Done. Activate with:  source $venv/bin/activate"
echo "Then run:            manim-engine new my-plan.json"
