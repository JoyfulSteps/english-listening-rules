"""Step 3 helper: compare Gemini's blind listening (nghe-gemini/ra/lo-NN.json) with the rule-based lines.

For every audio file it prints one of:
  khop       same line
  noi        same sounds, only the joins differ (-, space, |)
  lech       the sounds differ: the changed pieces are listed
Writes nghe-gemini/so-sanh.tsv (key, kind, rule line, Gemini line, changed pieces, Gemini notes).

Usage: python -I _src/so_sanh_gemini.py [first_lot last_lot]
"""
from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen_audio
import practice_lib

NG = HERE / "nghe-gemini"


def rule_lines() -> dict[str, set[str]]:
    """audio key -> the rule-based h line(s) shown with that audio."""
    out: dict[str, set[str]] = {}

    def put(voice, say, h):
        if h:
            out.setdefault(practice_lib.fname(voice, say), set()).add(h)

    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    for c in data["cards"]:
        if c["id"] == "s10a":
            continue
        for e in list(c.get("ex", [])) + [e for cs in c.get("cases", []) for e in cs["ex"]] + list(c.get("table", [])):
            put("jon", e["say"], e.get("h"))
    base = frozenset(gen_audio.card_jobs())
    for it in practice_lib.load(base):
        if it["c"] != "s10a":
            put(it["voice"], it["say"], it["h"])
    echo_h = {practice_lib.strip(x["w"].replace(" |", "")): x.get("h", "") for x in json.loads((HERE / "echo.json").read_text(encoding="utf-8"))}
    for e in practice_lib.load_echo(base):
        put(e["voice"], e["say"], echo_h.get(e["t"]))
    for fam in json.loads((HERE / "patterns.json").read_text(encoding="utf-8"))["families"]:
        for it in fam["items"]:
            put(gen_audio.pick_us_voice(it["say"], ("jon", "hope")), it["say"], it.get("h"))
    for it in json.loads((HERE / "collocations.json").read_text(encoding="utf-8"))["items"]:
        put(gen_audio.collocation_voice(it), it["say"], it.get("h"))
    for d in json.loads((HERE / "dialogues.json").read_text(encoding="utf-8"))["dialogues"]:
        sp = {k: v["voice"] for k, v in d["speakers"].items()}
        for tr in d["turns"]:
            put(sp[tr["sp"]], tr["say"], tr.get("h"))
    for c in json.loads((HERE / "ielts_predict.json").read_text(encoding="utf-8"))["cards"]:
        put(c["voice"], c["script"], c.get("h"))
    return out


def toks(line: str) -> list[str]:
    return [t for t in re.split(r"[\s\-|]+", line.strip()) if t]


def pieces(a: str, b: str) -> list[str]:
    ta, tb = toks(a), toks(b)
    sm = difflib.SequenceMatcher(a=ta, b=tb, autojunk=False)
    return [f"{' '.join(ta[i1:i2]) or '∅'} → {' '.join(tb[j1:j2]) or '∅'}" for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]


def main() -> None:
    lo1, lo2 = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1, 99)
    rules = rule_lines()
    rows, kinds = [], {}
    for f in sorted((NG / "ra").glob("lo-*.json")):
        n = int(f.stem[3:])
        if not lo1 <= n <= lo2:
            continue
        vin = {x["key"]: x for x in json.loads((NG / "vao" / f.name).read_text(encoding="utf-8"))}
        for g in json.loads(f.read_text(encoding="utf-8")):
            key, heard = g["key"], (g.get("nghe") or "").strip()
            rs = sorted(rules.get(key, set()))
            if not rs:
                kind, rule, diff = "khong-luat", "", []
            else:
                rule = rs[0]
                if heard == rule:
                    kind, diff = "khop", []
                elif toks(heard) == toks(rule):
                    kind, diff = "noi", []
                else:
                    kind, diff = "lech", pieces(rule, heard)
            kinds[kind] = kinds.get(kind, 0) + 1
            note = " / ".join(x for x in (g.get("audio_loi", ""), g.get("ghi_chu", "")) if x)
            unsure = "; ".join(f"{u.get('cho')}: {' | '.join(u.get('co_the', []))}" for u in g.get("khong_chac", []))
            rows.append([f"{n:02d}", key, kind, g.get("chac", ""), vin[key]["cau"], rule, heard, " ; ".join(diff), unsure, note, " · ".join(vin[key]["dung_o"])])
    head = ["lo", "key", "kind", "chac", "cau", "luat", "gemini", "khac", "khong_chac", "ghi_chu", "dung_o"]
    (NG / "so-sanh.tsv").write_text("\n".join("\t".join(r) for r in [head] + rows) + "\n", encoding="utf-8")
    print(kinds)


if __name__ == "__main__":
    main()
