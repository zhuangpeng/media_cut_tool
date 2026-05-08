"""时间计算单元测试。"""

import pytest
from datetime import datetime, timedelta

from services.time_service import (
    parse_broadcast_time,
    calc_broadcast_segment,
    format_broadcast_segment,
    ms_to_hms,
)
from utils.validators import (
    validate_date_format,
    validate_time_format,
    validate_cuts,
)
from utils.file_naming import (
    format_time_for_filename,
    generate_output_filename,
    get_output_extension,
    sanitize_filename,
)


class TestMsToHms:
    def test_zero(self):
        assert ms_to_hms(0) == "00:00:00"

    def test_one_hour(self):
        assert ms_to_hms(3600_000) == "01:00:00"

    def test_with_seconds(self):
        assert ms_to_hms(3661_500) == "01:01:01"

    def test_rounds_down_ms(self):
        assert ms_to_hms(999) == "00:00:00"


class TestParseBroadcastTime:
    def test_valid_time(self):
        dt = parse_broadcast_time("2026-05-08 14:30:00")
        assert dt == datetime(2026, 5, 8, 14, 30, 0)

    def test_with_spaces(self):
        dt = parse_broadcast_time("  2026-05-08 14:30:00  ")
        assert dt == datetime(2026, 5, 8, 14, 30, 0)


class TestCalcBroadcastSegment:
    def test_basic(self):
        base = datetime(2026, 5, 8, 10, 0, 0)
        ts, te = calc_broadcast_segment(base, 60_000, 120_000)
        assert ts == datetime(2026, 5, 8, 10, 1, 0)
        assert te == datetime(2026, 5, 8, 10, 2, 0)

    def test_zero_in_point(self):
        base = datetime(2026, 5, 8, 10, 0, 0)
        ts, te = calc_broadcast_segment(base, 0, 30_000)
        assert ts == base
        assert te == datetime(2026, 5, 8, 10, 0, 30)

    def test_crosses_hour(self):
        base = datetime(2026, 5, 8, 10, 0, 0)
        ts, te = calc_broadcast_segment(base, 3500_000, 3700_000)
        assert ts == datetime(2026, 5, 8, 10, 58, 20)
        assert te == datetime(2026, 5, 8, 11, 1, 40)


class TestFormatBroadcastSegment:
    def test_format(self):
        result = format_broadcast_segment(60_000, 120_000)
        assert result == "00:01:00-00:02:00"

    def test_format_with_hours(self):
        result = format_broadcast_segment(3661_000, 7200_000)
        assert result == "01:01:01-02:00:00"


class TestValidateTimeFormat:
    def test_valid(self):
        assert validate_time_format("14:30:00") is True

    def test_invalid_no_colon(self):
        assert validate_time_format("14300") is False

    def test_invalid_short(self):
        assert validate_time_format("14:30") is False

    def test_empty(self):
        assert validate_time_format("") is False


class TestValidateDateFormat:
    def test_valid(self):
        assert validate_date_format("2026-05-08") is True

    def test_invalid_no_dash(self):
        assert validate_date_format("20260508") is False

    def test_invalid_short(self):
        assert validate_date_format("05-08") is False

    def test_empty(self):
        assert validate_date_format("") is False


class TestValidateCuts:
    def test_valid(self):
        assert validate_cuts(0, 1000) is True

    def test_equal_points(self):
        assert validate_cuts(1000, 1000) is False

    def test_out_before_in(self):
        assert validate_cuts(2000, 1000) is False

    def test_negative(self):
        assert validate_cuts(-1, 1000) is False


class TestFormatTimeForFilename:
    def test_zero(self):
        assert format_time_for_filename(0) == "000000"

    def test_one_hour(self):
        assert format_time_for_filename(3600_000) == "010000"


class TestGenerateOutputFilename:
    def test_video(self):
        name = generate_output_filename("/path/to/video.ts", "2026-05-08", "00:00:00", "00:01:00")
        assert name == "video_2026-05-08_00.00.00_00.01.00"

    def test_special_chars(self):
        name = generate_output_filename('file<test>.mp4', "2026-05-08", "10:00:00", "11:00:00")
        assert "<" not in name
        assert ">" not in name
        assert ":" not in name  # colons replaced with dots


class TestGetOutputExtension:
    def test_video_ts(self):
        assert get_output_extension("file.ts") == ".mp4"

    def test_video_mp4(self):
        assert get_output_extension("file.mp4") == ".mp4"

    def test_audio_mp3(self):
        assert get_output_extension("file.mp3") == ".mp3"

    def test_audio_acc(self):
        assert get_output_extension("file.acc") == ".mp3"

    def test_audio_s48(self):
        assert get_output_extension("file.s48") == ".mp3"


class TestSanitizeFilename:
    def test_removes_special_chars(self):
        assert sanitize_filename('file<>:"/\\|?*name') == "filename"

    def test_normal_name(self):
        assert sanitize_filename("normal_file") == "normal_file"
