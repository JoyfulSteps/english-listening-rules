"""Make the "blind listening" batch files for Gemini (step 2).

Writes _src/nghe-gemini/vao/lo-NN.json: one entry per audio file, with the text the voice read,
the accent and where the sentence is used. It never writes the current transcription (h / hv),
so the listener cannot be steered by it.

Usage: python -I _src/nghe_gemini_lists.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import gen_audio
import practice_lib

OUT = HERE / "nghe-gemini" / "vao"
LOT = 25
ACCENT = {"archer": "uk", "lucy": "uk", "tom": "au", "emma": "au"}

clips: dict[str, dict] = {}  # audio rel path -> entry (insertion order = listening order)


def add(voice: str, say: str, where: str, accent: str | None = None) -> None:
    rel = practice_lib.fname(voice, say)
    if not (ROOT / "audio" / rel).exists():
        print("  no audio, skipped:", voice, say[:60])
        return
    e = clips.setdefault(rel, {
        "key": rel,
        "file": str((ROOT / "audio" / rel).resolve()),
        "cau": say,
        "giong": voice,
        "accent": accent or ACCENT.get(voice, "us"),
        "dung_o": [],
    })
    if where not in e["dung_o"]:
        e["dung_o"].append(where)


def main() -> None:
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    # Tab 1: rule cards (examples, cases, weak-form table)
    for c in data["cards"]:
        cid = c["id"]
        exs = list(c.get("ex", [])) + [e for cs in c.get("cases", []) for e in cs["ex"]]
        for e in exs:
            add("jon", e["say"], f"Tab 1 · thẻ {cid} · câu mẫu")
            if cid == "s10a" and e.get("uk"):
                add("archer", e["say"], f"Tab 1 · thẻ {cid} · câu mẫu (giọng Anh)")
        for r in c.get("table", []):
            add("jon", r["say"], f"Tab 1 · thẻ {cid} · bảng từ yếu ({r['word']})")
    # Tab 5A: speaking practice
    base = frozenset(gen_audio.card_jobs())
    for it in practice_lib.load(base):
        add(it["voice"], it["say"], f"Tab 5 · luyện nói · thẻ {it['c']}")
        if it["c"] == "s10a" and it["uk"]:
            add("archer", it["say"], f"Tab 5 · luyện nói · thẻ {it['c']} (giọng Anh)")
    # Tab 5B: echo
    for e in practice_lib.load_echo(base):
        add(e["voice"], e["say"], f"Tab 5 · câu dài Echo (mức {e['lv']})")
    # Tab 2: pattern families
    pdata = json.loads((HERE / "patterns.json").read_text(encoding="utf-8"))
    for fam in pdata["families"]:
        for it in fam["items"]:
            add(gen_audio.pick_us_voice(it["say"], ("jon", "hope")), it["say"], f"Tab 2 · họ mẫu {fam['id']}")
    # Tab 3: collocations, dialogues
    cdata = json.loads((HERE / "collocations.json").read_text(encoding="utf-8"))
    for it in cdata["items"]:
        add(gen_audio.collocation_voice(it), it["say"], f"Tab 3 · collocation {it['id']} ({it['phrase']})")
    ddata = json.loads((HERE / "dialogues.json").read_text(encoding="utf-8"))
    for d in ddata["dialogues"]:
        sp = {k: v["voice"] for k, v in d["speakers"].items()}
        for i, tr in enumerate(d["turns"], 1):
            add(sp[tr["sp"]], tr["say"], f"Tab 3 · hội thoại {d['id']} lượt {i}", d.get("accent", "us"))
    # Tab 4C: IELTS
    idata = json.loads((HERE / "ielts_predict.json").read_text(encoding="utf-8"))
    for c in idata["cards"]:
        add(c["voice"], c["script"], f"Tab 4 · thẻ IELTS {c['id']}", c.get("accent", "us"))

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("lo-*.json"):
        old.unlink()
    items = list(clips.values())
    lots = [items[i:i + LOT] for i in range(0, len(items), LOT)]
    index = []
    for n, lot in enumerate(lots, 1):
        name = f"lo-{n:02d}.json"
        (OUT / name).write_text(json.dumps(lot, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        index.append(f"{name}: {len(lot)} câu · {lot[0]['dung_o'][0]} → {lot[-1]['dung_o'][0]}")
    (OUT / "MUC-LUC.txt").write_text("\n".join(index) + "\n", encoding="utf-8")
    print(f"{len(items)} audio files in {len(lots)} lots of up to {LOT}")
    print("\n".join(index))


if __name__ == "__main__":
    main()
