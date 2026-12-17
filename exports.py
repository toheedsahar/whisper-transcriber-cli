"""Subtitle text builders. No audio or model imports, so they are easy to test."""


def _split(seconds: float):
    millis = int(round(seconds * 1000))
    hours, rest = divmod(millis, 3600 * 1000)
    minutes, rest = divmod(rest, 60 * 1000)
    secs, millis = divmod(rest, 1000)
    return hours, minutes, secs, millis


def format_srt_timestamp(seconds: float) -> str:
    h, m, s, ms = _split(seconds)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def format_vtt_timestamp(seconds: float) -> str:
    h, m, s, ms = _split(seconds)
    return f"{h:02}:{m:02}:{s:02}.{ms:03}"


def segments_to_srt(segments) -> str:
    blocks = []
    for i, seg in enumerate(segments, 1):
        start = format_srt_timestamp(seg.start)
        end = format_srt_timestamp(seg.end)
        blocks.append(f"{i}\n{start} --> {end}\n{seg.text.strip()}\n")
    return "\n".join(blocks)


def segments_to_vtt(segments) -> str:
    blocks = ["WEBVTT\n"]
    for seg in segments:
        start = format_vtt_timestamp(seg.start)
        end = format_vtt_timestamp(seg.end)
        blocks.append(f"{start} --> {end}\n{seg.text.strip()}\n")
    return "\n".join(blocks)
