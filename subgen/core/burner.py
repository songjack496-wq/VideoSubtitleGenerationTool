from __future__ import annotations

import re
import subprocess
import threading
from pathlib import Path

from PySide6.QtCore import QObject, Signal

from .ffmpeg_wrapper import get_ffmpeg_path, get_media_info
from .utils import temp_ascii_copy


class SubtitleBurner(QObject):
    progress_updated = Signal(int)
    burn_finished = Signal(str)
    burn_failed = Signal(str)
    status_updated = Signal(str)

    def burn(self, video_path: str, srt_path: str, output_path: str, style: dict) -> None:
        thread = threading.Thread(
            target=self._run_burn,
            args=(video_path, srt_path, output_path, style),
            daemon=True,
        )
        thread.start()

    def _run_burn(self, video_path: str, srt_path: str, output_path: str, style: dict) -> None:
        safe_copy = None
        try:
            self.status_updated.emit("正在烧录字幕...")
            media_info = get_media_info(video_path)
            if not media_info["has_video"]:
                raise RuntimeError("当前文件没有视频轨道，无法执行字幕烧录。")

            safe_copy = temp_ascii_copy(srt_path, ".srt")
            safe_srt = str(safe_copy).replace("\\", "/").replace(":", "\\:")

            position_map = {"bottom": "Alignment=2", "center": "Alignment=5", "top": "Alignment=8"}
            color_map = {
                "white": "&H00FFFFFF",
                "yellow": "&H0000FFFF",
                "black": "&H00000000",
                "red": "&H000000FF",
            }

            subtitles_filter = (
                f"subtitles='{safe_srt}':force_style='"
                f"FontName={style.get('font_name', 'Microsoft YaHei')},"
                f"FontSize={style.get('font_size', 24)},"
                f"PrimaryColour={color_map.get(style.get('font_color', 'white'), '&H00FFFFFF')},"
                f"OutlineColour={color_map.get(style.get('outline_color', 'black'), '&H00000000')},"
                f"Outline={style.get('outline_width', 2)},"
                f"BorderStyle=1,"
                f"{position_map.get(style.get('position', 'bottom'), 'Alignment=2')}'"
            )

            cmd = [
                get_ffmpeg_path(),
                "-y",
                "-i",
                video_path,
                "-vf",
                subtitles_filter,
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "18",
                "-c:a",
                "copy",
                output_path,
            ]
            process = subprocess.Popen(
                cmd,
                stderr=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
            )

            duration = float(media_info["duration"] or 0.0)
            pattern = re.compile(r"time=(\d+):(\d+):(\d+\.\d+)")
            if process.stderr:
                for raw_line in process.stderr:
                    line = raw_line.decode("utf-8", errors="replace")
                    match = pattern.search(line)
                    if match and duration > 0:
                        hours, minutes, seconds = match.groups()
                        current = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
                        self.progress_updated.emit(min(int(current / duration * 100), 99))

            return_code = process.wait()
            if return_code != 0:
                raise RuntimeError("FFmpeg 返回非零退出码。")

            self.progress_updated.emit(100)
            self.status_updated.emit("烧录完成")
            self.burn_finished.emit(output_path)
        except Exception as exc:
            self.burn_failed.emit(f"烧录失败：{exc}")
        finally:
            if safe_copy and Path(safe_copy).exists():
                Path(safe_copy).unlink(missing_ok=True)
                Path(safe_copy).parent.rmdir()
