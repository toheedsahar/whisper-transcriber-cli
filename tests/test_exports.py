from types import SimpleNamespace

from exports import (
    format_srt_timestamp,
    format_vtt_timestamp,
    segments_to_srt,
    segments_to_vtt,
)

SEGS = [
    SimpleNamespace(start=0.0, end=2.5, text=" Hello there "),
    SimpleNamespace(start=3661.007, end=3662.9996, text="Second line"),
]


def test_srt_timestamp_uses_comma():
    assert format_srt_timestamp(3661.007) == "01:01:01,007"


def test_vtt_timestamp_uses_dot():
    assert format_vtt_timestamp(3661.007) == "01:01:01.007"


def test_rounding_does_not_show_1000_ms():
    assert format_srt_timestamp(1.9996) == "00:00:02,000"


def test_srt_blocks():
    out = segments_to_srt(SEGS)
    assert out.startswith("1\n00:00:00,000 --> 00:00:02,500\nHello there\n")
    assert "\n2\n01:01:01,007 --> 01:01:03,000\nSecond line\n" in out


def test_vtt_has_header_and_no_numbers():
    out = segments_to_vtt(SEGS)
    assert out.startswith("WEBVTT\n")
    assert "00:00:00.000 --> 00:00:02.500\nHello there\n" in out
    assert "\n1\n" not in out
