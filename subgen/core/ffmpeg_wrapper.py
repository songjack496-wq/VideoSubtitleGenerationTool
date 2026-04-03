from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from .utils import app_data_dir, resource_path

try:
    import imageio_ffmpeg
except Exception:
    imageio_ffmpeg = None


WINDOWS = sys.platform.startswith("win")


def _bundled_binary(name: str) -> Path:
    candidates = [
        resource_path(Path("assets") / name),
        resource_path(Path("bin") / name),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def find_binary(name: str) -> str:
    bundled = _bundled_binary(name)
    if bundled.exists():
        return str(bundled)
    fallback_name = Path(name).stem if WINDOWS else name
    system_binary = shutil.which(name) or shutil.which(fallback_name)
    if system_binary:
        return system_binary
    if fallback_name == "ffmpeg" and imageio_ffmpeg is not None:
        return imageio_ffmpeg.get_ffmpeg_exe()
    raise FileNotFoundError(f"未找到 {name}，请将其放入 subgen/assets、安装 imageio-ffmpeg，或加入系统 PATH。")


def get_ffmpeg_path() -> str:
    return find_binary("ffmpeg.exe" if WINDOWS else "ffmpeg")


def _alias_base_dir() -> Path:
    try:
        base = app_data_dir() / "bin"
        base.mkdir(parents=True, exist_ok=True)
        return base
    except Exception:
        fallback = Path(r"D:\subgen_ascii") / ".runtime_bin"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback


def _ensure_ffmpeg_alias(ffmpeg_path: str) -> str:
    source = Path(ffmpeg_path)
    if source.name.lower() == "ffmpeg.exe":
        return str(source.parent)

    alias_dir = _alias_base_dir()
    alias_path = alias_dir / ("ffmpeg.exe" if WINDOWS else "ffmpeg")
    if not alias_path.exists() or alias_path.stat().st_size != source.stat().st_size:
        shutil.copy2(source, alias_path)
    return str(alias_dir)


def ensure_ffmpeg_in_path() -> str:
    ffmpeg_path = get_ffmpeg_path()
    ffmpeg_dir = _ensure_ffmpeg_alias(ffmpeg_path)
    current_path = os.environ.get("PATH", "")
    if ffmpeg_dir not in current_path.split(os.pathsep):
        os.environ["PATH"] = ffmpeg_dir + os.pathsep + current_path
    return ffmpeg_path


def get_media_info(file_path: str) -> dict:
    ffmpeg_path = ensure_ffmpeg_in_path()
    ffprobe_path = _bundled_binary("ffprobe.exe" if WINDOWS else "ffprobe")
    if ffprobe_path.exists() or shutil.which("ffprobe"):
        probe = str(ffprobe_path) if ffprobe_path.exists() else shutil.which("ffprobe")
        cmd = [
            probe,
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            file_path,
        ]
        completed = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(completed.stdout or "{}")
        duration = float(data.get("format", {}).get("duration", 0.0) or 0.0)
        streams = data.get("streams", [])
        has_video = any(stream.get("codec_type") == "video" for stream in streams)
        return {"duration": duration, "streams": streams, "has_video": has_video}

    cmd = [ffmpeg_path, "-i", file_path]
    completed = subprocess.run(cmd, capture_output=True, text=True)
    stderr = completed.stderr or ""
    duration_match = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", stderr)
    duration = 0.0
    if duration_match:
        hours, minutes, seconds = duration_match.groups()
        duration = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    has_video = " Video: " in stderr
    has_audio = " Audio: " in stderr
    return {"duration": duration, "streams": [], "has_video": has_video, "has_audio": has_audio}
