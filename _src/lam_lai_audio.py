"""Remake one audio file that does not show what its card teaches (see nghe-gemini/AUDIO-CAN-LAM-LAI.md).

  python -I _src/lam_lai_audio.py thu  jon/566127f96875.mp3 [stability] [voice] [text]   # new take -> audio/_thu/, original untouched
  python -I _src/lam_lai_audio.py chon audio/_thu/jon-566127f96875-1.mp3   # put that take in place; old file -> audio/_cu/

Same text as before, so the file name (and every link to it) stays the same. [voice] reads it with another voice
(e.g. chris, a premade voice the free plan allows); the file keeps its old name.
Needs ELEVENLABS_API_KEY (read from the environment only, never printed). Then run build.py.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import gen_audio


def text_of(key: str) -> tuple[str, str]:
    for f in sorted((HERE / "nghe-gemini" / "vao").glob("lo-*.json")):
        for x in json.loads(f.read_text(encoding="utf-8")):
            if x["key"] == key:
                return x["giong"], x["cau"]
    raise SystemExit(f"không thấy {key} trong nghe-gemini/vao")


def main() -> None:
    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == "thu":
        voice, say = text_of(arg) if len(sys.argv) <= 5 else (arg.split("/")[0], sys.argv[5])  # [text]: a file not in the lists yet
        st = float(sys.argv[3]) if len(sys.argv) > 3 else 0.45
        voice = sys.argv[4] if len(sys.argv) > 4 else voice
        out_dir = ROOT / "audio" / "_thu"
        out_dir.mkdir(parents=True, exist_ok=True)
        n = 1 + len(list(out_dir.glob(arg.replace("/", "-").replace(".mp3", "-*.mp3"))))
        dst = out_dir / arg.replace("/", "-").replace(".mp3", f"-{n}.mp3")
        mp3, cost, _ = gen_audio.synth(voice, say, st)
        dst.write_bytes(mp3)
        print(f"{dst.relative_to(ROOT)}  ({voice}, stability {st}, cost {cost}) | {say}")
    elif cmd == "chon":
        src = ROOT / arg
        stem = src.stem.rsplit("-", 1)[0]          # jon-566127f96875
        voice, h = stem.split("-", 1)
        dst = ROOT / "audio" / voice / f"{h}.mp3"
        old = ROOT / "audio" / "_cu" / f"{voice}-{h}.mp3"
        old.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists() and not old.exists():
            shutil.copyfile(dst, old)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        print(f"{dst.relative_to(ROOT)} <- {src.name} (bản cũ ở {old.relative_to(ROOT)})")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
