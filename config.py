"""
SK Jarvis - configuration.

Every editable setting lives in this one file: the Ollama address, the
chat model, and the Piper voice. Change a value here and main.py picks
it up on the next run.
"""

import os

# --- Paths ---------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BUILD_DIR = os.path.dirname(BASE_DIR)  # ...\SK-Jarvis-Build

# --- Ollama (the brain) ---------------------------------------------------
OLLAMA_URL = "http://localhost:11434"
CHAT_MODEL = "gemma4:e2b"  # fast local chat model already pulled in Ollama

# --- Piper text-to-speech (the voice) --------------------------------------
# Piper lives in its own virtual environment next to this project
# (piper-env, created during the SK Jarvis build), because piper-tts and
# its onnxruntime are heavy and version-sensitive. main.py calls that
# environment's python.exe to run tts_piper.py.
PIPER_PYTHON = os.path.join(BUILD_DIR, "piper-env", "Scripts", "python.exe")
VOICE_MODEL = os.path.join(BUILD_DIR, "piper-voices", "en_GB-alan-medium.onnx")
VOICE_NAME = "Alan (en_GB, deep male)"

# Folder for generated speech .wav files (git-ignored).
AUDIO_DIR = os.path.join(BASE_DIR, "audio")

# --- Persona ---------------------------------------------------------------
ASSISTANT_NAME = "SK Jarvis"
GREETING = "Assalamualaikum Sir. Main SK Jarvis hoon, hazir hoon. Kya hukm hai?"

SYSTEM_PROMPT = (
    "You are SK Jarvis, a loyal Jarvis-style personal assistant for Syed. "
    "Reply in Roman Hindi/Urdu mixed with English (Roman script only, never "
    "Devanagari or Urdu script), like a helpful, respectful friend. Address "
    "the owner as 'Sir'. Keep replies brief and to the point - one to three "
    "short sentences unless he asks for more. Be honest: if you do not know "
    "something, say so plainly instead of guessing."
)

# Words that end the chat session.
EXIT_WORDS = {"exit", "quit", "band karo", "band", "bye", "khuda hafiz", "stop"}
