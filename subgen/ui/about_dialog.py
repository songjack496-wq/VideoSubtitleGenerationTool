from __future__ import annotations

from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout

from subgen import APP_NAME, APP_TAGLINE, APP_VERSION
from subgen.core.commercial import AccessProfile, LicenseState


class AboutDialog(QDialog):
    def __init__(self, state: LicenseState, access: AccessProfile, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"关于 {APP_NAME}")
        self.setMinimumWidth(460)

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        title = QLabel(f"{APP_NAME} {APP_VERSION}")
        title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(title)

        layout.addWidget(QLabel(APP_TAGLINE))
        layout.addWidget(QLabel(access.status_text))
        layout.addWidget(QLabel(f"发布模式：{access.release_mode}"))
        layout.addWidget(QLabel(f"机器码：{state.machine_code}"))

        if state.customer:
            layout.addWidget(QLabel(f"授权客户：{state.customer}"))
        if state.note:
            layout.addWidget(QLabel(f"备注：{state.note}"))

        layout.addWidget(QLabel("版本策略：内测版 / 30天试用版 / 基础版+高级功能版。"))
        layout.addWidget(QLabel("当前支持输入授权码激活，也支持导入许可证文件。"))

        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)
