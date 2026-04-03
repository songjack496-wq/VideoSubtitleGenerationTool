from __future__ import annotations

import logging
import threading

from PySide6.QtCore import QObject, Signal

from .ffmpeg_wrapper import ensure_ffmpeg_in_path
from .utils import model_storage_dir

try:
    import whisper
except Exception:
    whisper = None


MODEL_NAME = "small"


class Transcriber(QObject):
    progress_updated = Signal(int)
    segment_ready = Signal(dict)
    transcription_finished = Signal(list)
    transcription_failed = Signal(str)
    status_updated = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._model = None
        self._cancelled = False
        self._loading_lock = threading.Lock()

    def preload_model(self) -> None:
        thread = threading.Thread(target=self._preload_safe, daemon=True)
        thread.start()

    def _preload_safe(self) -> None:
        try:
            self._ensure_model()
        except Exception as exc:
            logging.exception("Model preload failed")
            self.status_updated.emit(f"模型预加载失败：{exc}")

    def cancel(self) -> None:
        self._cancelled = True
        self.status_updated.emit("已取消识别")

    def transcribe(self, file_path: str, language: str | None = None) -> None:
        self._cancelled = False
        logging.info("Transcription requested for %s language=%s", file_path, language)
        self.status_updated.emit("正在准备识别...")
        self.progress_updated.emit(1)
        thread = threading.Thread(
            target=self._run_transcription,
            args=(file_path, language),
            daemon=True,
        )
        thread.start()

    def _ensure_model(self):
        if self._model is not None:
            return self._model
        if whisper is None:
            raise RuntimeError("缺少 openai-whisper 依赖，请先安装 requirements.txt。")
        with self._loading_lock:
            if self._model is not None:
                return self._model

            model_dir = model_storage_dir()
            model_file = model_dir / f"{MODEL_NAME}.pt"
            logging.info("Using model dir: %s", model_dir)
            self._model = self._load_model_with_retry(model_dir, model_file)
            self.status_updated.emit("模型加载完成")
            logging.info("Model loaded successfully")
            return self._model

    def _load_model_with_retry(self, model_dir, model_file):
        if model_file.exists():
            self.status_updated.emit("正在加载本地 Whisper 模型...")
        else:
            self.status_updated.emit("首次运行需要下载 Whisper small 模型，请稍候...")

        try:
            return whisper.load_model(MODEL_NAME, download_root=str(model_dir))
        except RuntimeError as exc:
            message = str(exc)
            if "SHA256 checksum" not in message:
                raise

            logging.warning("Corrupted model detected at %s, deleting and retrying once", model_file)
            self.status_updated.emit("检测到模型文件损坏，正在重新下载...")
            model_file.unlink(missing_ok=True)
            return whisper.load_model(MODEL_NAME, download_root=str(model_dir))

    def _run_transcription(self, file_path: str, language: str | None) -> None:
        try:
            ensure_ffmpeg_in_path()
            model = self._ensure_model()
            self.status_updated.emit("正在识别音频...")
            self.progress_updated.emit(5)

            options: dict = {
                "task": "transcribe",
                "verbose": False,
                "word_timestamps": True,
                "condition_on_previous_text": True,
            }
            if language:
                options["language"] = language

            result = model.transcribe(file_path, **options)
            if self._cancelled:
                return

            segments = result.get("segments", [])
            subtitles: list[dict] = []
            total = max(len(segments), 1)
            for idx, segment in enumerate(segments, start=1):
                if self._cancelled:
                    return
                subtitle = {
                    "index": idx,
                    "start": float(segment.get("start", 0.0)),
                    "end": float(segment.get("end", 0.0)),
                    "text": str(segment.get("text", "")).strip(),
                }
                subtitles.append(subtitle)
                self.segment_ready.emit(subtitle)
                self.progress_updated.emit(5 + int(idx / total * 90))

            self.progress_updated.emit(100)
            self.status_updated.emit("识别完成")
            logging.info("Transcription finished with %s segments", len(subtitles))
            self.transcription_finished.emit(subtitles)
        except Exception as exc:
            logging.exception("Transcription failed")
            self.transcription_failed.emit(f"识别失败：{exc}")
