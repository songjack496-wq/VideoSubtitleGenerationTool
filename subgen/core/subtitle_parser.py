from __future__ import annotations

from pathlib import Path
import re


def seconds_to_srt_time(seconds: float) -> str:
    total_ms = max(int(round(seconds * 1000)), 0)
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, ms = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def srt_time_to_seconds(time_str: str) -> float:
    normalized = time_str.replace(",", ".").strip()
    hours, minutes, seconds = normalized.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def seconds_to_lrc_time(seconds: float) -> str:
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"[{minutes:02d}:{secs:05.2f}]"


def normalize_subtitles(subtitles: list[dict]) -> list[dict]:
    normalized: list[dict] = []
    for idx, sub in enumerate(subtitles, start=1):
        normalized.append(
            {
                "index": idx,
                "start": float(sub.get("start", 0.0)),
                "end": float(sub.get("end", 0.0)),
                "text": str(sub.get("text", "")).strip(),
            }
        )
    return normalized


def export_srt(subtitles: list[dict], output_path: str) -> None:
    lines: list[str] = []
    for sub in normalize_subtitles(subtitles):
        lines.extend(
            [
                str(sub["index"]),
                f"{seconds_to_srt_time(sub['start'])} --> {seconds_to_srt_time(sub['end'])}",
                sub["text"],
                "",
            ]
        )
    Path(output_path).write_text("\n".join(lines), encoding="utf-8-sig")


def export_lrc(subtitles: list[dict], output_path: str) -> None:
    lines = ["[ti:SubGen]", "[by:SubGen]", ""]
    for sub in normalize_subtitles(subtitles):
        lines.append(f"{seconds_to_lrc_time(sub['start'])}{sub['text']}")
    Path(output_path).write_text("\n".join(lines), encoding="utf-8")


def export_txt(subtitles: list[dict], output_path: str) -> None:
    content = "\n".join(sub["text"] for sub in normalize_subtitles(subtitles))
    Path(output_path).write_text(content, encoding="utf-8")


def parse_srt(srt_path: str) -> list[dict]:
    content = Path(srt_path).read_text(encoding="utf-8-sig")
    blocks = re.split(r"\r?\n\r?\n", content.strip())
    subtitles: list[dict] = []
    for block in blocks:
        lines = [line for line in block.splitlines() if line.strip()]
        if len(lines) < 3:
            continue
        try:
            index = int(lines[0].strip())
        except ValueError:
            index = len(subtitles) + 1
        start_str, end_str = lines[1].split(" --> ", maxsplit=1)
        subtitles.append(
            {
                "index": index,
                "start": srt_time_to_seconds(start_str),
                "end": srt_time_to_seconds(end_str),
                "text": "\n".join(lines[2:]).strip(),
            }
        )
    return normalize_subtitles(subtitles)
