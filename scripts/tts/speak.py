#!/usr/bin/env python3
"""
ElevenLabs TTS wrapper — generates voice audio as opus and sends to Telegram as a voice note.

Usage:
  python3 speak.py "Your text here"
  python3 speak.py "Text" --save /path/to/output.ogg   # save without sending
  python3 speak.py "Text" --voice <voice_id>            # override voice
  python3 speak.py --list-voices                        # show available voices

Config (persistent):
  ~/.openclaw/persistent/elevenlabs-key           API key
  ~/.openclaw/persistent/elevenlabs-settings.json Default voice/model/settings

Output: .ogg (opus codec) — Telegram treats this as a voice note when sent with asVoice=True
"""

import argparse
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

KEY_PATH = Path.home() / ".openclaw/persistent/elevenlabs-key"
SETTINGS_PATH = Path.home() / ".openclaw/persistent/elevenlabs-settings.json"
WORKSPACE = Path.home() / ".openclaw/workspace"
DEFAULT_OUT = WORKSPACE / "tmp" / "tts-output.ogg"


def load_settings():
    if SETTINGS_PATH.exists():
        return json.loads(SETTINGS_PATH.read_text())
    return {
        "voice_id": "cgSgspJ2msm6clMCkdW9",
        "voice_name": "Jessica",
        "model": "eleven_multilingual_v2",
        "settings": {"stability": 0.6, "similarity_boost": 0.75, "style": 0.3, "use_speaker_boost": True}
    }


def get_key():
    if not KEY_PATH.exists():
        print("ERROR: No ElevenLabs key at", KEY_PATH, file=sys.stderr)
        sys.exit(1)
    return KEY_PATH.read_text().strip()


def generate_audio(text, voice_id=None, model=None, settings=None):
    """Generate audio from ElevenLabs, returned as opus bytes (.ogg compatible)."""
    key = get_key()
    cfg = load_settings()
    vid = voice_id or cfg["voice_id"]
    mdl = model or cfg["model"]
    vs = settings or cfg["settings"]

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=opus_48000_128"
    payload = json.dumps({
        "text": text,
        "model_id": mdl,
        "voice_settings": vs,
    }).encode()
    req = Request(url, data=payload, headers={
        "xi-api-key": key,
        "Content-Type": "application/json",
        "Accept": "audio/ogg",
    }, method="POST")
    try:
        return urlopen(req, timeout=30).read()
    except HTTPError as e:
        print(f"ElevenLabs API error {e.code}: {e.read().decode()}", file=sys.stderr)
        sys.exit(1)


def list_voices():
    key = get_key()
    req = Request("https://api.elevenlabs.io/v1/voices", headers={"xi-api-key": key})
    data = json.loads(urlopen(req, timeout=10).read())
    cfg = load_settings()
    current_id = cfg.get("voice_id", "")
    for v in data["voices"]:
        marker = " ← current" if v["voice_id"] == current_id else ""
        labels = v.get("labels", {})
        print(f"{v['voice_id']}  {v['name']:25} {labels.get('gender','?'):6} {labels.get('accent','?'):12}{marker}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("text", nargs="?", help="Text to speak")
    parser.add_argument("--voice", help="Voice ID override")
    parser.add_argument("--save", help="Save to this path instead of default location")
    parser.add_argument("--list-voices", action="store_true")
    parser.add_argument("--model", default=None)
    args = parser.parse_args()

    if args.list_voices:
        list_voices()
        sys.exit(0)

    if not args.text:
        parser.print_help()
        sys.exit(1)

    audio = generate_audio(args.text, voice_id=args.voice, model=args.model)

    out = Path(args.save) if args.save else DEFAULT_OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(audio)
    print(str(out))
