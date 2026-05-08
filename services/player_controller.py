"""播放器控制与时间读取。"""

from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtCore import QUrl


class PlayerController:
    """封装 QMediaPlayer 提供播放控制和状态读取。"""

    def __init__(self):
        self._player = QMediaPlayer()
        self._file_path: str = ""

        # 连接信号
        self._player.positionChanged.connect(self._on_position_changed)
        self._player.durationChanged.connect(self._on_duration_changed)
        self._player.errorChanged.connect(self._on_error)

        self._position_ms = 0
        self._duration_ms = 0
        self._position_callback = None
        self._duration_callback = None
        self._error_callback = None

    @property
    def player(self) -> QMediaPlayer:
        return self._player

    @property
    def current_position_ms(self) -> int:
        return self._position_ms

    @property
    def duration_ms(self) -> int:
        return self._duration_ms

    @property
    def file_path(self) -> str:
        return self._file_path

    def set_position_callback(self, callback):
        """设置位置变化回调 (position_ms) -> None"""
        self._position_callback = callback

    def set_duration_callback(self, callback):
        """设置时长变化回调 (duration_ms) -> None"""
        self._duration_callback = callback

    def set_error_callback(self, callback):
        """设置错误回调 (error, message) -> None"""
        self._error_callback = callback

    def load_file(self, file_path: str) -> bool:
        """加载媒体文件。"""
        self._file_path = file_path
        self._player.setSource(QUrl.fromLocalFile(file_path))
        return True

    def play(self):
        self._player.play()

    def pause(self):
        self._player.pause()

    def stop(self):
        self._player.stop()

    def seek(self, ms: int):
        self._player.setPosition(ms)

    def is_playing(self) -> bool:
        return self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState

    def set_volume(self, volume: float):
        """设置音量 (0.0 ~ 1.0)。"""
        self._player.setVolume(max(0.0, min(1.0, volume)))

    def _on_position_changed(self, pos: int):
        self._position_ms = pos
        if self._position_callback:
            self._position_callback(pos)

    def _on_duration_changed(self, dur: int):
        self._duration_ms = dur
        if self._duration_callback:
            self._duration_callback(dur)

    def _on_error(self, error):
        if self._error_callback:
            self._error_callback(error, self._player.errorString())
