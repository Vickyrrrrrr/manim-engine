"""External binary resolution: ffmpeg/ffprobe with automatic fallbacks.

Preferred: the real ffmpeg/ffprobe on PATH (installed by the bootstrap scripts).
Fallback: imageio-ffmpeg's bundled static ffmpeg binary (pip-installable), so
verify/concat keep working even when no system ffmpeg is present.
"""
import re
import shutil
import subprocess


def ffmpeg_exe():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def ffprobe_exe():
    return shutil.which("ffprobe")


def _run(args):
    return subprocess.run(args, capture_output=True)


def probe_duration(path):
    """Seconds of media at `path`. ffprobe first, then ffmpeg -i stderr parse."""
    ffprobe = ffprobe_exe()
    if ffprobe:
        p = _run([ffprobe, "-v", "error", "-show_entries", "format=duration",
                  "-of", "csv=p=0", path])
        if p.returncode == 0 and p.stdout.strip():
            return float(p.stdout.decode().strip())
    ffmpeg = ffmpeg_exe()
    if ffmpeg is None:
        raise RuntimeError("no ffmpeg/ffprobe found — run the bootstrap script or `pip install imageio-ffmpeg`")
    p = _run([ffmpeg, "-i", path])
    m = re.search(rb"Duration:\s*(\d+):(\d+):(\d+\.\d+)", p.stderr)
    if not m:
        raise RuntimeError(f"cannot probe duration of {path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def probe_dims(path):
    """(width, height) of the first video stream; falls back to (1920, 1080)."""
    ffprobe = ffprobe_exe()
    if ffprobe:
        p = _run([ffprobe, "-v", "error", "-select_streams", "v:0",
                  "-show_entries", "stream=width,height", "-of", "csv=p=0", path])
        if p.returncode == 0:
            dims = p.stdout.decode().strip().split(",")
            if len(dims) == 2:
                try:
                    return int(dims[0]), int(dims[1])
                except ValueError:
                    pass
    ffmpeg = ffmpeg_exe()
    if ffmpeg is not None:
        p = _run([ffmpeg, "-i", path])
        m = re.search(rb"Video:.*?(\d{2,5})x(\d{2,5})", p.stderr)
        if m:
            return int(m.group(1)), int(m.group(2))
    return 1920, 1080
