"""主窗口：音视频截取工具的界面布局与交互逻辑。"""

import os

from datetime import datetime, timedelta

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QLineEdit,
    QFileDialog,
    QSlider,
    QProgressBar,
    QMessageBox,
    QGroupBox,
    QFormLayout,
    QDateEdit,
    QTimeEdit,
)
from PySide6.QtCore import Qt, QTime
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtMultimediaWidgets import QVideoWidget

from services.player_controller import PlayerController
from services.clip_service import execute_clip, check_ffmpeg_available
from services.time_service import ms_to_hms
from utils.validators import (
    validate_output_dir,
    validate_cuts,
)


def ms_to_human(ms: int) -> str:
    """毫秒转人类可读时间 HH:MM:SS。"""
    total_seconds = int(ms) // 1000
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


class MainWindow(QMainWindow):
    """音视频截取工具主窗口。"""

    VIDEO_EXTENSIONS = ["*.ts", "*.mp4"]
    AUDIO_EXTENSIONS = ["*.acc", "*.s48", "*.mp3"]
    SUPPORTED_EXTENSIONS = VIDEO_EXTENSIONS + AUDIO_EXTENSIONS

    def __init__(self):
        super().__init__()
        self.setWindowTitle("音视频截取工具")
        self.resize(900, 700)

        # 状态变量
        self._file_path = ""
        self._in_point_ms = -1
        self._out_point_ms = -1

        # 初始化播放器
        self._player = PlayerController()
        self._player.set_position_callback(self._on_position_changed)
        self._player.set_duration_callback(self._on_duration_changed)
        self._player.set_error_callback(self._on_player_error)

        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # --- 文件选择区 ---
        file_layout = QHBoxLayout()
        self.file_label = QLabel("未选择文件")
        self.file_label.setWordWrap(True)
        self.open_btn = QPushButton("打开文件")
        self.open_btn.clicked.connect(self._on_open_file)
        file_layout.addWidget(self.file_label, 1)
        file_layout.addWidget(self.open_btn)
        main_layout.addLayout(file_layout)

        # --- 播放器区域 ---
        self.video_widget = QVideoWidget()
        self._player.player.setVideoOutput(self.video_widget)
        main_layout.addWidget(self.video_widget, 1)

        # --- 播放控制 ---
        control_layout = QHBoxLayout()
        self.play_btn = QPushButton("播放")
        self.play_btn.clicked.connect(self._on_toggle_play)
        self.pause_btn = QPushButton("暂停")
        self.pause_btn.clicked.connect(self._on_pause)
        self.stop_btn = QPushButton("停止")
        self.stop_btn.clicked.connect(self._on_stop)

        self.time_label = QLabel("00:00:00 / 00:00:00")
        self.progress_slider = QSlider(Qt.Orientation.Horizontal)
        self.progress_slider.setRange(0, 0)
        self.progress_slider.sliderMoved.connect(self._on_slider_moved)

        control_layout.addWidget(self.play_btn)
        control_layout.addWidget(self.pause_btn)
        control_layout.addWidget(self.stop_btn)
        control_layout.addSpacing(16)
        control_layout.addWidget(QLabel("进度:"))
        control_layout.addWidget(self.progress_slider, 1)
        control_layout.addSpacing(16)
        control_layout.addWidget(self.time_label)
        main_layout.addLayout(control_layout)

        # --- 打点区 ---
        mark_group = QGroupBox("打点设置")
        mark_layout = QHBoxLayout()
        self.set_in_btn = QPushButton("设入点")
        self.set_in_btn.clicked.connect(self._on_set_in_point)
        self.set_out_btn = QPushButton("设出点")
        self.set_out_btn.clicked.connect(self._on_set_out_point)

        self.in_point_label = QLabel("入点: 未设置")
        self.out_point_label = QLabel("出点: 未设置")

        mark_layout.addWidget(self.set_in_btn)
        mark_layout.addWidget(self.set_out_btn)
        mark_layout.addSpacing(24)
        mark_layout.addWidget(self.in_point_label)
        mark_layout.addSpacing(24)
        mark_layout.addWidget(self.out_point_label)
        mark_group.setLayout(mark_layout)
        main_layout.addWidget(mark_group)

        # --- 参数设置区 ---
        param_group = QGroupBox("参数设置")
        param_layout = QFormLayout()

        # 输出目录
        self.output_dir_edit = QLineEdit()
        self.output_dir_edit.setReadOnly(True)
        self.browse_dir_btn = QPushButton("选择输出目录")
        self.browse_dir_btn.clicked.connect(self._on_browse_output_dir)
        dir_layout = QHBoxLayout()
        dir_layout.addWidget(self.output_dir_edit, 1)
        dir_layout.addWidget(self.browse_dir_btn)
        param_layout.addRow("输出目录:", dir_layout)

        # 播出时间参数
        broadcast_layout = QHBoxLayout()
        self.broadcast_date_edit = QDateEdit()
        self.broadcast_date_edit.setCalendarPopup(True)
        self.broadcast_date_edit.setDate(datetime.now().date())
        self.broadcast_date_edit.setDisplayFormat("yyyy-MM-dd")
        self.broadcast_start_edit = QTimeEdit()
        self.broadcast_start_edit.setTime(datetime.now().time())
        self.broadcast_start_edit.setDisplayFormat("HH:mm:ss")
        self.broadcast_end_edit = QTimeEdit()
        self.broadcast_end_edit.setDisplayFormat("HH:mm:ss")
        self.broadcast_end_edit.setEnabled(False)
        broadcast_layout.addWidget(QLabel("日期"))
        broadcast_layout.addWidget(self.broadcast_date_edit)
        broadcast_layout.addWidget(QLabel("开始时间"))
        broadcast_layout.addWidget(self.broadcast_start_edit)
        broadcast_layout.addWidget(QLabel("结束时间"))
        broadcast_layout.addWidget(self.broadcast_end_edit)
        param_layout.addRow("播出时间:", broadcast_layout)

        param_group.setLayout(param_layout)
        main_layout.addWidget(param_group)

        # --- 截取按钮 ---
        self.clip_btn = QPushButton("截取")
        self.clip_btn.clicked.connect(self._on_clip)
        self.clip_btn.setFont(self.clip_btn.font())
        main_layout.addWidget(self.clip_btn)

        # --- 进度条 ---
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)

        # --- 状态栏 ---
        self.statusBar().showMessage("就绪")

    # --- 文件操作 ---

    def _on_open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择媒体文件",
            "",
            "媒体文件 ({})".format(" ".join(self.SUPPORTED_EXTENSIONS)),
        )
        if not file_path:
            return

        self._file_path = file_path
        self._in_point_ms = -1
        self._out_point_ms = -1

        self.file_label.setText(os.path.basename(file_path))
        self.in_point_label.setText("入点: 未设置")
        self.out_point_label.setText("出点: 未设置")
        self.broadcast_end_edit.setTime(QTime(0, 0, 0))

        self._player.stop()
        self._player.load_file(file_path)

        self.statusBar().showMessage(f"已加载: {os.path.basename(file_path)}")

    # --- 播放控制 ---

    def _on_toggle_play(self):
        if not self._file_path:
            QMessageBox.warning(self, "提示", "请先选择文件。")
            return
        if self._player.is_playing():
            self._player.play()  # already playing, no-op
        else:
            self._player.play()
        self.play_btn.setText("播放中" if self._player.is_playing() else "播放")

    def _on_pause(self):
        if self._player.is_playing():
            self._player.pause()
            self.play_btn.setText("继续播放")

    def _on_stop(self):
        self._player.stop()
        self.play_btn.setText("播放")

    def _on_slider_moved(self, value: int):
        self._player.seek(value)

    def _on_position_changed(self, pos: int):
        self.time_label.setText(
            f"{ms_to_human(pos)} / {ms_to_human(self._player.duration_ms)}"
        )
        if not self.progress_slider.isSliderDown():
            self.progress_slider.setValue(pos)

    def _on_duration_changed(self, dur: int):
        self.progress_slider.setRange(0, dur)

    def _on_player_error(self, error, error_string):
        QMessageBox.critical(self, "播放错误", f"播放器出错:\n{error_string}")
        self.play_btn.setText("播放")

    # --- 打点 ---

    def _on_set_in_point(self):
        if not self._file_path:
            QMessageBox.warning(self, "提示", "请先选择文件。")
            return
        pos = self._player.current_position_ms
        self._in_point_ms = pos
        self.in_point_label.setText(f"入点: {ms_to_human(pos)}")
        self._update_broadcast_segment()

    def _on_set_out_point(self):
        if not self._file_path:
            QMessageBox.warning(self, "提示", "请先选择文件。")
            return
        pos = self._player.current_position_ms
        self._out_point_ms = pos
        self.out_point_label.setText(f"出点: {ms_to_human(pos)}")
        self._update_broadcast_segment()

    # --- 输出目录 ---

    def _on_browse_output_dir(self):
        directory = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if directory:
            self.output_dir_edit.setText(directory)

    # --- 播出时间段计算 ---

    def _update_broadcast_segment(self):
        if self._in_point_ms < 0 or self._out_point_ms < 0:
            self.broadcast_end_edit.setTime(QTime(0, 0, 0))
            return

        # 根据开始时间 + 入出点自动计算结束时间
        start_time = self.broadcast_start_edit.time()
        delta_out = timedelta(milliseconds=self._out_point_ms)
        start_dt = datetime(2000, 1, 1, start_time.hour(), start_time.minute(), start_time.second())
        end_dt = start_dt + delta_out
        end_time = QTime(end_dt.hour, end_dt.minute, end_dt.second)
        self.broadcast_end_edit.setTime(end_time)

    # --- 截取 ---

    def _on_clip(self):
        # 校验
        error = self._validate_inputs()
        if error:
            QMessageBox.warning(self, "参数错误", error)
            return

        # 禁用按钮，显示进度
        self.clip_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.statusBar().showMessage("正在截取...")

        # 获取播出时间参数
        broadcast_date = self.broadcast_date_edit.date().toString("yyyy-MM-dd")
        start_time = self.broadcast_start_edit.time().toString("HH:mm:ss")
        end_time = self.broadcast_end_edit.time().toString("HH:mm:ss")

        # 执行截取
        success, message = execute_clip(
            self._file_path,
            self.output_dir_edit.text(),
            self._in_point_ms,
            self._out_point_ms,
            broadcast_date,
            start_time,
            end_time,
        )

        self.progress_bar.setVisible(False)
        self.clip_btn.setEnabled(True)

        if success:
            segment_str = f"\n播出时间段: {start_time}-{end_time}"

            QMessageBox.information(
                self,
                "截取成功",
                f"输出文件: {message}{segment_str}",
            )
            self.statusBar().showMessage(f"截取成功: {os.path.basename(message)}")
        else:
            QMessageBox.critical(self, "截取失败", message)
            self.statusBar().showMessage("截取失败")

    def _validate_inputs(self) -> str:
        """校验所有输入参数，返回错误信息（空字符串表示通过）。"""
        if not self._file_path:
            return "请先选择媒体文件。"

        output_dir = self.output_dir_edit.text().strip()
        if not output_dir:
            return "请选择输出目录。"
        if not validate_output_dir(output_dir):
            return "输出目录不存在或不可写。"

        if self._in_point_ms < 0:
            return "请设置入点。"
        if self._out_point_ms < 0:
            return "请设置出点。"
        if not validate_cuts(self._in_point_ms, self._out_point_ms):
            return "出点必须大于入点。"

        if not check_ffmpeg_available():
            return "未找到 ffmpeg 命令，请先安装 ffmpeg 并确保其在 PATH 中。"

        return ""
