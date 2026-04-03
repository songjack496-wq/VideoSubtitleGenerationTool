from __future__ import annotations

import json
import tempfile
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QGuiApplication
from PySide6.QtWidgets import (
    QButtonGroup,
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from subgen import APP_NAME, APP_VERSION
from subgen.core.burner import SubtitleBurner
from subgen.core.commercial import (
    AccessProfile,
    LicenseError,
    activate_from_code,
    clear_license,
    current_machine_code,
    distribution_docs,
    import_license_file,
    is_default_license_secret,
    load_license_state,
    resolve_access_profile,
    LICENSE_SECRET_ENV,
)
from subgen.core.ffmpeg_wrapper import get_media_info
from subgen.core.subtitle_parser import export_lrc, export_srt, export_txt
from subgen.core.utils import app_data_dir
from subgen.ui.about_dialog import AboutDialog
from subgen.ui.drop_zone import DropZone
from subgen.ui.style_panel import StylePanel
from subgen.ui.subtitle_editor import SubtitleEditor


class MainWindow(QMainWindow):
    def __init__(self, transcriber, parent=None) -> None:
        super().__init__(parent)
        self.transcriber = transcriber
        self.burner = SubtitleBurner()
        self.current_file: str | None = None
        self.subtitles: list[dict] = []
        self._last_burn_srt: str | None = None
        self._is_transcribing = False
        self.license_state = load_license_state()
        self.access_profile: AccessProfile = resolve_access_profile(self.license_state)

        self.setWindowTitle(f"{APP_NAME} {self.access_profile.edition_label}")
        self.resize(1180, 760)
        self._build_ui()
        self._build_menus()
        self._connect_signals()
        self._sync_license_state()

    def _build_ui(self) -> None:
        container = QWidget()
        container.setObjectName("main_container")
        self.setCentralWidget(container)

        root = QVBoxLayout(container)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        header_row = QHBoxLayout()
        header_text = QVBoxLayout()
        header_text.setSpacing(4)
        title = QLabel("SubGen 字幕生成工具")
        title.setStyleSheet("font-size: 24px; font-weight: 700;")
        subtitle = QLabel("本地识别、字幕编辑、字幕烧录")
        subtitle.setStyleSheet("color: #8E8E93;")
        header_text.addWidget(title)
        header_text.addWidget(subtitle)
        header_row.addLayout(header_text)
        header_row.addStretch(1)

        self.edition_badge = QLabel()
        self.edition_badge.setObjectName("edition_badge")
        self.edition_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_row.addWidget(self.edition_badge)
        root.addLayout(header_row)

        self.drop_zone = DropZone()
        root.addWidget(self.drop_zone)

        self.file_info = QLabel("未选择文件")
        root.addWidget(self.file_info)

        lang_row = QHBoxLayout()
        lang_row.addWidget(QLabel("识别语言"))
        self.lang_group = QButtonGroup(self)
        self.lang_group.setExclusive(True)
        self.language_buttons = {}
        for text, value in [("自动检测", None), ("中文", "zh"), ("English", "en"), ("日本語", "ja")]:
            button = QPushButton(text)
            button.setCheckable(True)
            button.setObjectName("lang_btn")
            self.lang_group.addButton(button)
            self.language_buttons[button] = value
            lang_row.addWidget(button)
        next(iter(self.language_buttons.keys())).setChecked(True)
        lang_row.addStretch(1)

        self.start_button = QPushButton("开始识别")
        self.start_button.setObjectName("primary_btn")
        lang_row.addWidget(self.start_button)
        root.addLayout(lang_row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        root.addWidget(self.progress)

        self.editor = SubtitleEditor()
        root.addWidget(self.editor, 1)

        export_row = QHBoxLayout()
        self.export_srt_btn = QPushButton("导出 SRT")
        self.export_lrc_btn = QPushButton("导出 LRC")
        self.export_txt_btn = QPushButton("导出 TXT")
        for button in [self.export_srt_btn, self.export_lrc_btn, self.export_txt_btn]:
            button.setObjectName("export_btn")
            export_row.addWidget(button)
        export_row.addStretch(1)
        root.addLayout(export_row)

        burn_row = QHBoxLayout()
        self.style_panel = StylePanel()
        burn_row.addWidget(self.style_panel)
        self.burn_button = QPushButton("烧录到视频")
        self.burn_button.setObjectName("burn_btn")
        burn_row.addWidget(self.burn_button, alignment=Qt.AlignmentFlag.AlignBottom)
        burn_row.addStretch(1)
        root.addLayout(burn_row)

        self.setStatusBar(QStatusBar())

    def _build_menus(self) -> None:
        menu_bar = self.menuBar()

        commercial_menu = menu_bar.addMenu("商业版")

        activate_action = QAction("输入授权码激活...", self)
        activate_action.triggered.connect(self._activate_with_code)
        commercial_menu.addAction(activate_action)

        status_action = QAction("查看授权状态", self)
        status_action.triggered.connect(self._show_license_status)
        commercial_menu.addAction(status_action)

        machine_action = QAction("复制机器码", self)
        machine_action.triggered.connect(self._copy_machine_code)
        commercial_menu.addAction(machine_action)

        import_action = QAction("导入许可证文件...", self)
        import_action.triggered.connect(self._import_license)
        commercial_menu.addAction(import_action)

        clear_action = QAction("清除许可证", self)
        clear_action.triggered.connect(self._clear_license)
        commercial_menu.addAction(clear_action)

        pricing_action = QAction("收费建议", self)
        pricing_action.triggered.connect(self._show_pricing_hint)
        commercial_menu.addAction(pricing_action)

        help_menu = menu_bar.addMenu("帮助")

        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

        open_logs_action = QAction("打开日志目录", self)
        open_logs_action.triggered.connect(self._open_log_dir)
        help_menu.addAction(open_logs_action)

        docs_menu = help_menu.addMenu("商业文档")
        for label, path in distribution_docs().items():
            action = QAction(label, self)
            action.triggered.connect(lambda _checked=False, target=path: self._open_local_file(target))
            docs_menu.addAction(action)

    def _connect_signals(self) -> None:
        self.drop_zone.file_selected.connect(self._on_file_selected)
        self.start_button.clicked.connect(self._start_transcription)
        self.editor.subtitle_changed.connect(self._update_subtitle_text)

        self.export_srt_btn.clicked.connect(lambda: self._export("srt"))
        self.export_lrc_btn.clicked.connect(lambda: self._export("lrc"))
        self.export_txt_btn.clicked.connect(lambda: self._export("txt"))
        self.burn_button.clicked.connect(self._burn_subtitles)

        self.transcriber.progress_updated.connect(self.progress.setValue)
        self.transcriber.segment_ready.connect(self._append_segment)
        self.transcriber.transcription_finished.connect(self._finish_transcription)
        self.transcriber.transcription_failed.connect(self._on_transcription_failed)
        self.transcriber.status_updated.connect(self.statusBar().showMessage)

        self.burner.progress_updated.connect(self.progress.setValue)
        self.burner.status_updated.connect(self.statusBar().showMessage)
        self.burner.burn_finished.connect(self._on_burn_finished)
        self.burner.burn_failed.connect(self._show_error)

    def _selected_language(self) -> str | None:
        for button, value in self.language_buttons.items():
            if button.isChecked():
                return value
        return None

    def _set_transcribing(self, active: bool) -> None:
        self._is_transcribing = active
        self.start_button.setEnabled(not active)
        self.start_button.setText("识别中..." if active else "开始识别")

    def _sync_license_state(self) -> None:
        self.edition_badge.setText(f"{self.access_profile.edition_label} {APP_VERSION}")
        self.setWindowTitle(f"{APP_NAME} {self.access_profile.edition_label}")
        self.statusBar().showMessage(self.access_profile.status_text)
        self.burn_button.setEnabled(self.access_profile.can_burn_video)
        self.style_panel.setEnabled(self.access_profile.can_burn_video)
        self.burn_button.setToolTip(self.access_profile.paywall_message if not self.access_profile.can_burn_video else "")

    def _refresh_access_profile(self) -> None:
        self.access_profile = resolve_access_profile(self.license_state)
        self._sync_license_state()

    def _show_about(self) -> None:
        AboutDialog(self.license_state, self.access_profile, self).exec()

    def _show_license_status(self) -> None:
        lines = [
            f"版本状态：{self.access_profile.edition_label}",
            f"发布模式：{self.access_profile.release_mode}",
            f"机器码：{self.license_state.machine_code}",
            self.access_profile.status_text,
        ]
        if self.access_profile.trial_state:
            lines.append(f"试用开始：{self.access_profile.trial_state.started_at}")
            lines.append(f"试用到期：{self.access_profile.trial_state.expires_at}")
        if self.license_state.customer:
            lines.append(f"授权客户：{self.license_state.customer}")
        if self.license_state.note:
            lines.append(f"备注：{self.license_state.note}")
        if is_default_license_secret():
            lines.append(f"安全提醒：未配置授权密钥，请先设置环境变量 {LICENSE_SECRET_ENV}")
        QMessageBox.information(self, "授权状态", "\n".join(lines))

    def _show_pricing_hint(self) -> None:
        QMessageBox.information(
            self,
            "收费建议",
            "建议先免费试用，再切到低价年费或买断。\n\n当前已经支持输入授权码激活，不依赖网站或服务端。",
        )

    def _copy_machine_code(self) -> None:
        machine_code = current_machine_code()
        QGuiApplication.clipboard().setText(machine_code)
        self.statusBar().showMessage(f"机器码已复制：{machine_code}")

    def _activate_with_code(self) -> None:
        code, accepted = QInputDialog.getMultiLineText(
            self,
            "输入授权码",
            "粘贴授权码：",
        )
        if not accepted:
            return
        try:
            self.license_state = activate_from_code(code)
            self._refresh_access_profile()
            QMessageBox.information(
                self,
                "激活成功",
                f"授权客户：{self.license_state.customer}\n到期时间：{self.license_state.expires_at}",
            )
        except LicenseError as exc:
            self._show_error(f"授权码无效：{exc}")

    def _import_license(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择许可证文件",
            "",
            "许可证文件 (*.json *.subgenlic)",
        )
        if not file_path:
            return
        try:
            self.license_state = import_license_file(file_path)
            self._refresh_access_profile()
            QMessageBox.information(
                self,
                "导入成功",
                f"许可证已导入。\n授权客户：{self.license_state.customer}\n到期时间：{self.license_state.expires_at}",
            )
        except (LicenseError, json.JSONDecodeError, OSError) as exc:
            self._show_error(f"许可证导入失败：{exc}")

    def _clear_license(self) -> None:
        answer = QMessageBox.question(self, "清除许可证", "确定要清除当前本地许可证吗？")
        if answer != QMessageBox.StandardButton.Yes:
            return
        clear_license()
        self.license_state = load_license_state()
        self._refresh_access_profile()
        self.statusBar().showMessage("许可证已清除")

    def _open_local_file(self, path: Path) -> None:
        if not path.exists():
            self._show_error(f"文件不存在：{path}")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def _open_log_dir(self) -> None:
        self._open_local_file(app_data_dir())

    def _on_file_selected(self, file_path: str) -> None:
        self.current_file = file_path
        try:
            info = get_media_info(file_path)
            duration = int(info["duration"])
            minutes, seconds = divmod(duration, 60)
            self.file_info.setText(f"文件：{Path(file_path).name}  时长：{minutes:02d}:{seconds:02d}")
            self.statusBar().showMessage("文件已加载")
        except Exception:
            self.file_info.setText(f"文件：{Path(file_path).name}")
            self.statusBar().showMessage("文件已加载，未能读取时长")

    def _start_transcription(self) -> None:
        if not self.current_file:
            self._show_error("请先选择一个视频或音频文件。")
            return
        self.progress.setValue(0)
        self.subtitles = []
        self.editor.clear_subtitles()
        self._set_transcribing(True)
        self.statusBar().showMessage("正在准备识别，首次运行可能需要下载模型...")
        self.transcriber.transcribe(self.current_file, self._selected_language())

    def _append_segment(self, subtitle: dict) -> None:
        self.subtitles.append(dict(subtitle))
        self.editor.add_subtitle_row(subtitle)

    def _finish_transcription(self, subtitles: list[dict]) -> None:
        self._set_transcribing(False)
        self.subtitles = [dict(item) for item in subtitles]
        self.editor.load_subtitles(self.subtitles)
        self.statusBar().showMessage("识别完成")

    def _on_transcription_failed(self, message: str) -> None:
        self._set_transcribing(False)
        self._show_error(message)

    def _update_subtitle_text(self, row: int, text: str) -> None:
        if 0 <= row < len(self.subtitles):
            self.subtitles[row]["text"] = text

    def _export(self, file_type: str) -> None:
        subtitles = self.editor.get_subtitles()
        if not subtitles:
            self._show_error("当前没有可导出的字幕。")
            return

        suffix_map = {"srt": ".srt", "lrc": ".lrc", "txt": ".txt"}
        base = Path(self.current_file or "output").with_suffix(suffix_map[file_type])
        save_path, _ = QFileDialog.getSaveFileName(
            self,
            f"导出 {file_type.upper()}",
            str(base),
            f"{file_type.upper()} 文件 (*{suffix_map[file_type]})",
        )
        if not save_path:
            return

        try:
            if file_type == "srt":
                export_srt(subtitles, save_path)
            elif file_type == "lrc":
                export_lrc(subtitles, save_path)
            else:
                export_txt(subtitles, save_path)
            self.statusBar().showMessage(f"已导出到 {save_path}")
        except Exception as exc:
            self._show_error(f"导出失败：{exc}")

    def _burn_subtitles(self) -> None:
        if not self.access_profile.can_burn_video:
            self._show_error(self.access_profile.paywall_message)
            return
        if not self.current_file:
            self._show_error("请先选择视频文件。")
            return
        if Path(self.current_file).suffix.lower() not in {".mp4", ".mov", ".avi", ".mkv"}:
            self._show_error("烧录只支持视频文件。")
            return

        subtitles = self.editor.get_subtitles()
        if not subtitles:
            self._show_error("当前没有可烧录的字幕。")
            return

        output_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出烧录视频",
            str(Path(self.current_file).with_name(f"{Path(self.current_file).stem}_subtitled.mp4")),
            "MP4 文件 (*.mp4)",
        )
        if not output_path:
            return

        temp_file = tempfile.NamedTemporaryFile(prefix="subgen_", suffix=".srt", delete=False)
        temp_file.close()
        self._last_burn_srt = temp_file.name
        export_srt(subtitles, self._last_burn_srt)

        self.progress.setValue(0)
        self.burner.burn(self.current_file, self._last_burn_srt, output_path, self.style_panel.get_style())

    def _on_burn_finished(self, output_path: str) -> None:
        self._cleanup_temp_srt()
        QMessageBox.information(self, "烧录完成", f"输出文件：\n{output_path}")

    def _cleanup_temp_srt(self) -> None:
        if self._last_burn_srt:
            Path(self._last_burn_srt).unlink(missing_ok=True)
            self._last_burn_srt = None

    def _show_error(self, message: str) -> None:
        self._cleanup_temp_srt()
        self.statusBar().showMessage(message)
        QMessageBox.critical(self, "错误", message)
