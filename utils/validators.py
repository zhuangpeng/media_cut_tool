"""输入校验工具。"""

import os
from datetime import datetime


def validate_date_format(date_str: str) -> bool:
    """校验日期格式 YYYY-MM-DD。"""
    try:
        datetime.strptime(date_str.strip(), "%Y-%m-%d")
        return True
    except (ValueError, AttributeError):
        return False


def validate_time_format(time_str: str) -> bool:
    """校验时间格式 HH:MM:SS。"""
    try:
        datetime.strptime(time_str.strip(), "%H:%M:%S")
        return True
    except (ValueError, AttributeError):
        return False


def validate_output_dir(path: str) -> bool:
    """校验输出目录是否存在且可写。"""
    return os.path.isdir(path) and os.access(path, os.W_OK)


def validate_cuts(in_point_ms: int, out_point_ms: int) -> bool:
    """校验入点 < 出点且均已设置（大于等于 0）。"""
    return in_point_ms >= 0 and out_point_ms >= 0 and out_point_ms > in_point_ms
