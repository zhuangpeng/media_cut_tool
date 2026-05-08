"""输出文件名规范化。"""

import os
import re


def sanitize_filename(name: str) -> str:
    """移除文件名中可能非法的字符（Windows/macOS/Linux 通用）。"""
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = name.strip()
    return name if name else "unnamed"


def format_time_for_filename(ms: int) -> str:
    """将毫秒时间格式化为 HHMMSS 用于文件名。"""
    total_seconds = int(ms) // 1000
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours:02d}{minutes:02d}{seconds:02d}"


def generate_output_filename(
    input_path: str,
    broadcast_date: str,
    start_time: str,
    end_time: str,
) -> str:
    """根据输入文件名和播出时间生成输出文件名。

    命名规则: 原文件名_播出日期_开始时间_结束时间.扩展名
    时间中的冒号替换为点号以保证文件名安全。
    """
    base, _ = os.path.splitext(os.path.basename(input_path))
    base = sanitize_filename(base)

    # 替换时间中的冒号为点号（冒号在 macOS/Windows 文件名中非法）
    start_safe = start_time.replace(":", ".")
    end_safe = end_time.replace(":", ".")

    return f"{base}_{broadcast_date}_{start_safe}_{end_safe}"


def get_output_extension(input_path: str) -> str:
    """根据输入文件扩展名决定输出扩展名。"""
    audio_extensions = {".acc", ".s48", ".mp3"}
    ext = os.path.splitext(input_path)[1].lower()
    if ext in audio_extensions:
        return ".mp3"
    return ".mp4"
