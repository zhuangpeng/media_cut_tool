"""播出时间解析与时间段计算。"""

from datetime import datetime, timedelta


def parse_broadcast_time(time_str: str) -> datetime:
    """解析播出起始时间字符串 (YYYY-MM-DD HH:MM:SS)。

    返回 datetime 对象。
    """
    return datetime.strptime(time_str.strip(), "%Y-%m-%d %H:%M:%S")


def calc_broadcast_segment(
    base_time: datetime,
    in_point_ms: int,
    out_point_ms: int,
) -> tuple[datetime, datetime]:
    """根据基时间和入出点偏移计算播出时间段。

    Ts = T0 + Tin
    Te = T0 + Tout

    返回 (start, end) 两个 datetime 对象。
    """
    delta_in = timedelta(milliseconds=in_point_ms)
    delta_out = timedelta(milliseconds=out_point_ms)
    return base_time + delta_in, base_time + delta_out


def format_broadcast_segment(
    in_point_ms: int,
    out_point_ms: int,
) -> str:
    """生成播出时间段展示字符串 HH:MM:SS-HH:MM:SS。"""
    in_str = ms_to_hms(in_point_ms)
    out_str = ms_to_hms(out_point_ms)
    return f"{in_str}-{out_str}"


def ms_to_hms(ms: int) -> str:
    """毫秒转 HH:MM:SS 字符串。"""
    total_seconds = int(ms) // 1000
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
