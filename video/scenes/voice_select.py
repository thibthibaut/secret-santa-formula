"""The active narration voice. Default: George (ElevenLabs). SS_VOICE=kokoro selects the cheap
proxy voice; SS_VOICE=mine selects Thibaut's recordings; SS_VOICE=local a local
OpenAI-compatible TTS server whose base URL is in SS_TTS_URL."""
import os

_choice = os.environ.get("SS_VOICE", "george")
if _choice == "kokoro":
    from voice_kokoro import VOICE
elif _choice == "gemini":
    from voice_gemini import SULAFAT as VOICE
elif _choice == "local":
    from voice_local import VOICE
elif _choice == "mine":
    from voice_mine import MY_VOICE as VOICE
else:
    from voice_eleven import VOICE

__all__ = ["VOICE"]
