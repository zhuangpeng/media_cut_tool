"""ffmpeg 命令组装与执行。"""

import os
import shutil
import subprocess

from utils.file_naming import generate_output_filename, get_output_extension


def check_ffmpeg_available() -> bool:
    """检查 ffmpeg 命令是否可用。"""
    return shutil.which("ffmpeg") is not None


def ms_to_timecode(ms: int) -> str:
    """毫秒转 ffmpeg 时间格式 HH:MM:SS.xxx（3位毫秒）。"""
    total_seconds = ms / 1000.0
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:06.3f}"


def build_video_command(
    input_path: str,
    output_path: str,
    in_point_ms: int,
    out_point_ms: int,
) -> list[str]:
    """组装视频截取命令（输出 mp4, libx264 + aac + faststart）。"""
    ss = ms_to_timecode(in_point_ms)
    duration = ms_to_timecode(out_point_ms - in_point_ms)

    return [
        "ffmpeg",
        "-y",
        "-ss", ss,
        "-i", input_path,
        "-t", duration,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        output_path,
    ]


def build_audio_command(
    input_path: str,
    output_path: str,
    in_point_ms: int,
    out_point_ms: int,
) -> list[str]:
    """组装音频截取命令（输出 mp3, libmp3lame）。"""
    ss = ms_to_timecode(in_point_ms)
    duration = ms_to_timecode(out_point_ms - in_point_ms)

    return [
        "ffmpeg",
        "-y",
        "-ss", ss,
        "-i", input_path,
        "-t", duration,
        "-vn",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        output_path,
    ]


def execute_clip(
    input_path: str,
    output_dir: str,
    in_point_ms: int,
    out_point_ms: int,
    broadcast_date: str = "",
    start_time: str = "",
    end_time: str = "",
) -> tuple[bool, str]:
    """执行截取操作。

    返回 (success, message):
    - success: True 表示成功，message 为输出文件绝对路径
    - success: False 表示失败，message 为错误信息
    """
    if not check_ffmpeg_available():
        return False, "未找到 ffmpeg 命令，请先安装 ffmpeg 并确保其在 PATH 中。"

    ext = get_output_extension(input_path)
    filename = generate_output_filename(input_path, broadcast_date, start_time, end_time) + ext
    output_path = os.path.join(output_dir, filename)

    is_audio = ext == ".mp3"
    cmd = build_audio_command(input_path, output_path, in_point_ms, out_point_ms) if is_audio else build_video_command(input_path, output_path, in_point_ms, out_point_ms)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600,
        )
        if result.returncode == 0:
            return True, os.path.abspath(output_path)
        else:
            # 提取 ffmpeg 错误摘要
            stderr_lines = result.stderr.strip().split("\n")
            # ffmpeg 错误通常在最后几行
            error_summary = "\n".join(stderr_lines[-5:]) if len(stderr_lines) > 5 else result.stderr
            return False, f"ffmpeg 执行失败:\n{error_summary}"
    except FileNotFoundError:
        return False, "未找到 ffmpeg 命令，请先安装 ffmpeg。"
    except subprocess.TimeoutExpired:
        return False, "ffmpeg 执行超时（超过 1 小时），请检查文件是否过大。"
    except Exception as e:
        return False, f"执行失败: {str(e)}"
