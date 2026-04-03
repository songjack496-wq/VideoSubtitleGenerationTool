from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFileDialog, QLabel, QVBoxLayout, QWidget


SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".mp3", ".m4a", ".wav", ".flac"}


class DropZone(QWidget):
    file_selected = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("drop_zone")
        self.setAcceptDrops(True)

        self.title_label = QLabel("拖入视频或音频文件到这里")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hint_label = QLabel("支持 mp4 / mov / avi / mkv / mp3 / m4a / wav / flac\n点击也可以选择文件")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.addWidget(self.title_label)
        layout.addWidget(self.hint_label)

    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if Path(url.toLocalFile()).suffix.lower() in SUPPORTED_EXTENSIONS:
                    event.acceptProposedAction()
                    return
        event.ignore()

    def dropEvent(self, event) -> None:
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if Path(file_path).suffix.lower() in SUPPORTED_EXTENSIONS:
                self.file_selected.emit(file_path)
                event.acceptProposedAction()
                return

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "选择媒体文件",
                "",
                "媒体文件 (*.mp4 *.mov *.avi *.mkv *.mp3 *.m4a *.wav *.flac)",
            )
            if file_path:
                self.file_selected.emit(file_path)
        super().mousePressEvent(event)
