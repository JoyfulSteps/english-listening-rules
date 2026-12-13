"""Step 3: copy Gemini's blind-listening lines into h_da_duyet.json (the page then shows them, old line on tap).

Takes a line only when Gemini heard something different from the rule line and was sure ("chac": "cao").
Skips: lines the same as the rules, lines Gemini was only half sure of, and audio files in GIU_LUAT
(the audio itself is wrong for the card; it keeps the rule line until the audio is made again).
Never overwrites a line checked by measurement ("nguon" starting with "Claude").

Usage: python -I _src/ap_dung_gemini.py <first_lot> <last_lot>   (run so_sanh_gemini.py first)
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NG = HERE / "nghe-gemini"
DUYET = HERE / "h_da_duyet.json"

# Audio that does not show what its card teaches. Keep the rule line; make the audio again (see AUDIO-CAN-LAM-LAI.md).
GIU_LUAT = {
    "jon/566127f96875.mp3",  # s1c "I love CHOCOLATE." - the voice still stresses LOVE (pitch measured 13/12)
    "jon/84bd516c5bd2.mp3",  # s2b "It's FOR you, not for her." - the voice reads "for" weak
    "jon/e8ca1d6fdd0b.mp3",  # s2b practice "I *was* there, I promise." - "was" read weak (Gemini, lô 14)
    "hope/68ee35cf0590.mp3",  # s9a practice "It's a green house." - stressed GREEN, sounds like "greenhouse" (Gemini, lô 32)
}


def main() -> None:
    lo1, lo2 = int(sys.argv[1]), int(sys.argv[2])
    rows = list(csv.DictReader((NG / "so-sanh.tsv").open(encoding="utf-8"), delimiter="\t"))
    duyet = json.loads(DUYET.read_text(encoding="utf-8")) if DUYET.exists() else {}
    took = skipped = 0
    for r in rows:
        if not lo1 <= int(r["lo"]) <= lo2 or r["kind"] != "lech":
            continue
        if r["chac"] != "cao" or r["key"] in GIU_LUAT or duyet.get(r["key"], {}).get("nguon", "").startswith("Claude"):
            skipped += 1
            continue
        duyet[r["key"]] = {"h": r["gemini"], "nguon": f"Gemini nghe mù 13/12/2026, lô {r['lo']}", "ghi_chu": r["ghi_chu"]}
        took += 1
    DUYET.write_text(json.dumps(dict(sorted(duyet.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"lô {lo1}-{lo2}: took {took}, skipped {skipped}; h_da_duyet.json now has {len(duyet)} lines")


if __name__ == "__main__":
    main()
