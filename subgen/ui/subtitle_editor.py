from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction, QColor
from PySide6.QtWidgets import QHeaderView, QMenu, QTableWidget, QTableWidgetItem

from subgen.core.subtitle_parser import seconds_to_srt_time


class SubtitleEditor(QTableWidget):
    subtitle_changed = Signal(int, str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._subtitles: list[dict] = []
        self._suspend_updates = False

        self.setColumnCount(3)
        self.setHorizontalHeaderLabels(["#", "时间轴", "字幕文本"])
        self.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.setColumnWidth(0, 48)
        self.setColumnWidth(1, 190)
        self.setEditTriggers(QTableWidget.EditTrigger.DoubleClicked | QTableWidget.EditTrigger.EditKeyPressed)
        self.itemChanged.connect(self._on_item_changed)

    def contextMenuEvent(self, event) -> None:
        menu = QMenu(self)
        insert_action = QAction("插入一行", self)
        delete_action = QAction("删除当前行", self)
        merge_action = QAction("与下一行合并", self)
        insert_action.triggered.connect(self.insert_empty_row)
        delete_action.triggered.connect(self.delete_current_row)
        merge_action.triggered.connect(self.merge_with_next_row)
        menu.addAction(insert_action)
        menu.addAction(delete_action)
        menu.addAction(merge_action)
        menu.exec(event.globalPos())

    def load_subtitles(self, subtitles: list[dict]) -> None:
        self._subtitles = [dict(item) for item in subtitles]
        self._render_all()

    def clear_subtitles(self) -> None:
        self._subtitles = []
        self.setRowCount(0)

    def add_subtitle_row(self, subtitle: dict) -> None:
        self._subtitles.append(dict(subtitle))
        row = self.rowCount()
        self.insertRow(row)
        self._render_row(row, subtitle)
        self.scrollToBottom()

    def get_subtitles(self) -> list[dict]:
        return [dict(item) for item in self._subtitles]

    def insert_empty_row(self) -> None:
        row = max(self.currentRow(), 0)
        start = self._subtitles[row - 1]["end"] if self._subtitles and row > 0 else 0.0
        subtitle = {"index": row + 1, "start": start, "end": start + 2.0, "text": ""}
        self._subtitles.insert(row, subtitle)
        self._reindex()
        self._render_all()

    def delete_current_row(self) -> None:
        row = self.currentRow()
        if 0 <= row < len(self._subtitles):
            self._subtitles.pop(row)
            self._reindex()
            self._render_all()

    def merge_with_next_row(self) -> None:
        row = self.currentRow()
        if 0 <= row < len(self._subtitles) - 1:
            current = self._subtitles[row]
            next_item = self._subtitles.pop(row + 1)
            current["end"] = next_item.get("end", current["end"])
            current["text"] = f"{current.get('text', '').strip()} {next_item.get('text', '').strip()}".strip()
            self._reindex()
            self._render_all()

    def _render_all(self) -> None:
        self._suspend_updates = True
        self.setRowCount(len(self._subtitles))
        for row, subtitle in enumerate(self._subtitles):
            self._render_row(row, subtitle)
        self._suspend_updates = False

    def _render_row(self, row: int, subtitle: dict) -> None:
        index_item = QTableWidgetItem(str(subtitle["index"]))
        index_item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)
        self.setItem(row, 0, index_item)

        time_text = f"{seconds_to_srt_time(subtitle['start'])} -> {seconds_to_srt_time(subtitle['end'])}"
        time_item = QTableWidgetItem(time_text)
        time_item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)
        time_item.setForeground(QColor("#8E8E93"))
        self.setItem(row, 1, time_item)

        text_item = QTableWidgetItem(subtitle["text"])
        self.setItem(row, 2, text_item)

    def _reindex(self) -> None:
        for idx, subtitle in enumerate(self._subtitles, start=1):
            subtitle["index"] = idx

    def _on_item_changed(self, item: QTableWidgetItem) -> None:
        if self._suspend_updates or item.column() != 2:
            return
        row = item.row()
        if 0 <= row < len(self._subtitles):
            self._subtitles[row]["text"] = item.text()
            self.subtitle_changed.emit(row, item.text())
