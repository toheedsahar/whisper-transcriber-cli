import os
import time
from dataclasses import dataclass
from deepgram import DeepgramClient, PrerecordedOptions, FileSource
from utils import log_info, log_success, log_error


@dataclass
class Segment:
    start: float
    end: float
    text: str


class DeepgramEngine:
    """Cloud transcription via Deepgram Nova. Mirrors the TranscriberEngine
    interface so cli.py can swap engines without branching downstream."""

    def __init__(self, model_size="nova-3", **_ignored):
        api_key = os.environ.get("DEEPGRAM_API_KEY")
        if not api_key:
            log_error("DEEPGRAM_API_KEY not set. Add it to .env or export it.")
            raise RuntimeError("Missing DEEPGRAM_API_KEY")

        self.model = model_size
        log_info(f"Using Deepgram cloud model: {model_size}")
        try:
            self.client = DeepgramClient(api_key)
            log_success("Deepgram client ready.")
        except Exception as e:
            log_error(f"Failed to initialize Deepgram client: {e}")
            raise

    def transcribe(self, file_path: str, language=None, initial_prompt=None, silent=False):
        if not os.path.exists(file_path):
            if not silent:
                log_error(f"File not found: {file_path}")
            return None, []

        if not silent:
            log_info(f"Uploading to Deepgram: {os.path.basename(file_path)}")
        start_time = time.time()

        try:
            with open(file_path, "rb") as f:
                payload: FileSource = {"buffer": f.read()}

            opts = {
                "model": self.model,
                "smart_format": True,
                "punctuate": True,
                "utterances": True,
            }
            if language:
                opts["language"] = language
            else:
                opts["detect_language"] = True

            if initial_prompt:
                # Deepgram's keyterm boosting (Nova-3) — bias recognition toward terms
                opts["keyterm"] = [w.strip() for w in initial_prompt.split(",") if w.strip()]

            options = PrerecordedOptions(**opts)

            # Long uploads need a generous timeout; ~5min covers most files
            response = self.client.listen.rest.v("1").transcribe_file(
                payload, options, timeout=300
            )

            results = response.results
            channel = results.channels[0]
            alt = channel.alternatives[0]
            transcript = (alt.transcript or "").strip()

            detected_lang = getattr(channel, "detected_language", None) or language or "?"
            if not silent:
                log_info(f"Language: '{detected_lang}'")

            segments = []
            utterances = getattr(results, "utterances", None) or []
            for u in utterances:
                text = (u.transcript or "").strip()
                if text:
                    segments.append(Segment(start=float(u.start), end=float(u.end), text=text))
                    if not silent:
                        print(f"[{_fmt(u.start)} -> {_fmt(u.end)}] {text}")

            if not transcript and segments:
                transcript = " ".join(s.text for s in segments)

            if not silent:
                log_success(f"Transcription completed in {time.time() - start_time:.2f}s")
            return transcript, segments

        except Exception as e:
            if not silent:
                log_error(f"Deepgram error: {e}")
            return None, []


def _fmt(seconds: float) -> str:
    total = int(seconds)
    h, m, s = total // 3600, (total % 3600) // 60, total % 60
    return f"{h:02}:{m:02}:{s:02}"
