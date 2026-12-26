"""
SK Jarvis - a personal voice assistant built from scratch.

Pipeline (v1):
    typed input -> Ollama (gemma4:e2b, local) -> printed reply
                -> Piper TTS (Alan, deep male voice) -> speaker

Everything runs locally on this laptop. No cloud, no API keys.

Run:
    python main.py            interactive chat (type, Jarvis speaks back)
    python main.py --selftest headless brain + voice check, then exit
"""

import argparse
import json
import os
import subprocess
import sys
import urllib.request

import config


# ------------------------------------------------------------------ brain
def think(history):
    """Send the conversation history to Ollama and return the reply text.

    Uses only the standard library (urllib) so the core has zero
    third-party dependencies.
    """
    payload = {
        "model": config.CHAT_MODEL,
        "messages": history,
        "stream": False,
    }
    request = urllib.request.Request(
        config.OLLAMA_URL + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data["message"]["content"].strip()


# ------------------------------------------------------------------ voice
def speak(text, play=True):
    """Speak `text` with the Piper Alan voice; return the .wav path.

    Piper runs inside its own venv (piper-env), so we call that venv's
    python.exe with tts_piper.py. Playback uses winsound, the Windows
    standard-library sound player - simple and dependency-free.
    """
    os.makedirs(config.AUDIO_DIR, exist_ok=True)
    out_path = os.path.join(config.AUDIO_DIR, "reply.wav")
    helper = os.path.join(config.BASE_DIR, "tts_piper.py")
    subprocess.run(
        [config.PIPER_PYTHON, helper, text, out_path, config.VOICE_MODEL],
        check=True,
    )
    if play:
        try:
            import winsound

            winsound.PlaySound(out_path, winsound.SND_FILENAME)
        except Exception:
            pass  # playback is best-effort; the text reply is already shown
    return out_path


# ------------------------------------------------------------------- ears
def listen_placeholder():
    """Return one line of user input.

    v1 is typed input. Voice input (Whisper speech-to-text) is the top
    item on the roadmap - this function is where it will plug in.
    """
    return input("Syed: ").strip()


def is_exit(text):
    """True if the user asked to end the session."""
    return text.lower().strip(" .!") in config.EXIT_WORDS


# ------------------------------------------------------------------ modes
def _say(text):
    """Print a Jarvis line and speak it, never crashing on voice errors."""
    print(f"{config.ASSISTANT_NAME}: {text}")
    try:
        speak(text)
    except Exception as exc:  # Piper missing etc. - chat must go on
        print(f"(voice unavailable: {exc})")


def chat_loop():
    """Interactive loop: greet, then read -> think -> print + speak."""
    _say(config.GREETING)
    history = [{"role": "system", "content": config.SYSTEM_PROMPT}]
    while True:
        try:
            user_text = listen_placeholder()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user_text:
            continue
        if is_exit(user_text):
            _say("Khuda Hafiz Sir. Jab zaroorat ho, bula lijiye ga.")
            break
        history.append({"role": "user", "content": user_text})
        try:
            reply = think(history)
        except Exception as exc:
            print(f"{config.ASSISTANT_NAME}: (Ollama se jawab nahi aya: {exc})")
            history.pop()
            continue
        history.append({"role": "assistant", "content": reply})
        _say(reply)


def selftest():
    """Headless verification: one Ollama question + one Piper .wav.

    Sends a fixed greeting question through the same think() path the
    chat loop uses, prints the model's reply, synthesises it to a .wav
    (no playback - safe to run over SSH) and checks the file is real.
    """
    prompt = "Assalamualaikum, tum kaun ho?"
    history = [
        {"role": "system", "content": config.SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]
    reply = think(history)
    print(f"Q: {prompt}")
    print(f"A: {reply}")
    wav_path = speak(reply, play=False)
    size = os.path.getsize(wav_path)
    print(f"WAV: {wav_path} ({size} bytes)")
    if size <= 1000:
        print("SELFTEST FAILED: generated wav is suspiciously small")
        return 1
    print("SELFTEST OK")
    return 0


def main():
    parser = argparse.ArgumentParser(description="SK Jarvis - personal voice assistant")
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="run one headless brain + voice check and exit",
    )
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    chat_loop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
