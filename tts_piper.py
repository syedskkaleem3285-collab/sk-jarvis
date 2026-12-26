"""
SK Jarvis - Piper TTS helper.

This script is executed by the Python inside piper-env (where the
piper-tts package is installed), NOT by the main project Python.

Usage:
    python tts_piper.py "<text>" "<output.wav>" "<voice_model.onnx>"
"""

import sys
import wave

from piper import PiperVoice


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: tts_piper.py <text> <output.wav> <voice.onnx>")
        return 2
    text, out_path, model_path = sys.argv[1], sys.argv[2], sys.argv[3]
    voice = PiperVoice.load(model_path)
    # piper-tts 1.9.2: synthesize_wav() writes straight into an open
    # wave file object (plain synthesize() has a different signature).
    with wave.open(out_path, "wb") as wav_file:
        voice.synthesize_wav(text, wav_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
