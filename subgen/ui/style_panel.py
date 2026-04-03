from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QFormLayout, QGroupBox, QSpinBox


class StylePanel(QGroupBox):
    def __init__(self, parent=None) -> None:
        super().__init__("烧录样式", parent)

        self.font_name = QComboBox()
        self.font_name.addItems(["Microsoft YaHei", "SimHei", "Arial"])

        self.font_size = QSpinBox()
        self.font_size.setRange(12, 72)
        self.font_size.setValue(24)

        self.font_color = QComboBox()
        self.font_color.addItems(["white", "yellow", "red", "black"])

        self.outline_color = QComboBox()
        self.outline_color.addItems(["black", "white"])

        self.outline_width = QSpinBox()
        self.outline_width.setRange(0, 8)
        self.outline_width.setValue(2)

        self.position = QComboBox()
        self.position.addItems(["bottom", "center", "top"])

        layout = QFormLayout(self)
        layout.addRow("字体", self.font_name)
        layout.addRow("字号", self.font_size)
        layout.addRow("颜色", self.font_color)
        layout.addRow("描边", self.outline_color)
        layout.addRow("描边宽度", self.outline_width)
        layout.addRow("位置", self.position)

    def get_style(self) -> dict:
        return {
            "font_name": self.font_name.currentText(),
            "font_size": self.font_size.value(),
            "font_color": self.font_color.currentText(),
            "outline_color": self.outline_color.currentText(),
            "outline_width": self.outline_width.value(),
            "position": self.position.currentText(),
        }
