# The Last Name in the Hat — video sources

The explainer video that goes with the paper in `../paper`: the scenes, the narration script
and the assets. The rendered video, the narration audio and the intermediate renders are not
in the repository.

## Layout

- `scenes/narration.py`: the spoken script, chapter by chapter (`N[chapter][line]`).
- `scenes/chNN_*.py`: one ManimGX scene per chapter. Chapter 9 (`ch09_below.py`) is
  kept on disk but is not part of the video.
- `scenes/common.py`: shared helpers (colors, the hat, boards, rooks, the whiteboard of results).
- `scenes/voice_*.py`, `voice_select.py`: text-to-speech voices (`SS_VOICE=gemini` was used for
  the published video: Gemini TTS via OpenRouter, voice "Sulafat").
- `assets/`: the characters (`make_racers.py` builds `racers.json`).
- `recorder/`: a small local studio to record the narration yourself (`SS_VOICE=mine`).

## Rendering

Requires Python 3.14 and ManimGX 0.1.1 (`python -m venv .venv && .venv/bin/pip install manimgx==0.1.1`),
plus `ffmpeg`. The TTS voices read an OpenRouter key from `OPENROUTER_KEY` in the repository's
`.env` (never committed).

```sh
cd scenes
SS_VOICE=gemini ../.venv/bin/python pregen_audio.py                 # narration audio, cached in ../audio
SS_TEMPO=1.12 SS_ONLY_VOICE=Sulafat ../.venv/bin/python postprocess_audio.py
SS_VOICE=gemini ./render_all.sh                                     # 1080p30 chapters -> ../build/final
SS_CHAPTERS=0,1,2,3,4,5,6,7,8,10,11 ../.venv/bin/python assemble.py  # -> ../secret-santa.mp4 + .srt
```

`render_proxy.sh` makes quick 480p review renders.
