"""
utils/analyzer.py
Sends audio to Claude (via base64) and parses instrument + timestamp data.
"""

import anthropic
import base64
import json
import re
import math
import tempfile
import os
from pathlib import Path

# ── Instrument emoji map ────────────────────────────────────────────────────────
EMOJI_MAP = {
    "guitar":        "🎸",
    "electric guitar":"🎸",
    "acoustic guitar":"🎸",
    "bass guitar":   "🎸",
    "bass":          "🎸",
    "piano":         "🎹",
    "keyboard":      "🎹",
    "synthesizer":   "🎹",
    "synth":         "🎹",
    "drums":         "🥁",
    "drum kit":      "🥁",
    "percussion":    "🥁",
    "violin":        "🎻",
    "viola":         "🎻",
    "cello":         "🎻",
    "strings":       "🎻",
    "trumpet":       "🎺",
    "trombone":      "🎺",
    "horn":          "🎺",
    "brass":         "🎺",
    "saxophone":     "🎷",
    "sax":           "🎷",
    "clarinet":      "🎷",
    "flute":         "🪈",
    "oboe":          "🪈",
    "woodwind":      "🪈",
    "vocals":        "🎤",
    "voice":         "🎤",
    "singing":       "🎤",
    "choir":         "🎤",
    "banjo":         "🪕",
    "ukulele":       "🪕",
    "mandolin":      "🪕",
    "harp":          "🎵",
    "organ":         "🎹",
    "accordion":     "🪗",
    "harmonica":     "🎵",
    "xylophone":     "🎵",
    "marimba":       "🎵",
    "tambourine":    "🪘",
    "congas":        "🪘",
    "bongos":        "🪘",
    "turntable":     "💿",
    "dj":            "💿",
}

def get_emoji(name: str) -> str:
    lower = name.lower()
    for key, emoji in EMOJI_MAP.items():
        if key in lower:
            return emoji
    return "🎵"


def analyze_audio(audio_bytes: bytes, filename: str) -> dict:
    """
    Analyze audio bytes using the Claude API.
    Returns a dict: { duration, instruments: [{name, emoji, confidence, segments:[{start,end}]}] }
    """
    client = anthropic.Anthropic()

    # Determine media type
    ext = Path(filename).suffix.lower()
    media_map = {
        ".mp3":  "audio/mpeg",
        ".wav":  "audio/wav",
        ".ogg":  "audio/ogg",
        ".flac": "audio/flac",
        ".m4a":  "audio/mp4",
        ".aac":  "audio/aac",
        ".webm": "audio/webm",
    }
    media_type = media_map.get(ext, "audio/mpeg")

    # Estimate duration from file size (rough heuristic for fallback)
    size_kb = len(audio_bytes) / 1024
    estimated_duration = max(30, min(int(size_kb / 16), 600))  # ~128kbps mp3

    b64_audio = base64.standard_b64encode(audio_bytes).decode("utf-8")

    prompt = f"""You are an expert musicologist and audio analyst.
Listen to this audio track carefully and identify ALL instruments present.

For each instrument:
1. Name it precisely (e.g., "Electric Guitar", "Kick Drum", "Lead Vocals")
2. List every time segment where it appears (in seconds)
3. Give a confidence score between 0.0 and 1.0
4. Keep segments that are at least 2 seconds long

The audio is approximately {estimated_duration} seconds long.

Respond ONLY with a valid JSON object — no markdown, no explanation:
{{
  "duration": <total_seconds_float>,
  "instruments": [
    {{
      "name": "Instrument Name",
      "confidence": 0.95,
      "segments": [
        {{"start": 0.0, "end": 12.5}},
        {{"start": 24.0, "end": 38.0}}
      ]
    }}
  ]
}}

Be thorough. Most songs have 4–12 distinct instruments/sound sources."""

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "document",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": b64_audio,
                        },
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
    )

    raw = message.content[0].text.strip()
    # Strip ```json fences if present
    raw = re.sub(r"^```[a-z]*\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)

    data = json.loads(raw)

    # Enrich with emoji
    for inst in data.get("instruments", []):
        inst["emoji"] = get_emoji(inst.get("name", ""))

    # Ensure duration is set
    if not data.get("duration"):
        data["duration"] = float(estimated_duration)

    return data
