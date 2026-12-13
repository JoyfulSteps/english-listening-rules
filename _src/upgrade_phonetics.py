"""Upgrade all hoc-quy-tac JSON datasets to Hybrid IPA (KE-rə-vɪz) using typing-app's patched connected.py,
and expand s2a weak-forms table to all 50+ function words + add summary card s2h (15 pattern families).

Idempotent: preserves original Vietnamese hints in `hv` on first run; re-running regenerates `h` cleanly.
The line shown before 13/12/2026 stays frozen in `h0`. Lines checked against the audio are NOT written here:
they live in h_da_duyet.json and build.py puts them on the page, so re-running this script never erases them.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP = Path(r"D:\English\typing-app")
sys.path.insert(0, str(APP))
sys.path.insert(0, str(HERE))

from backend import connected
import practice_lib

EXTRA_WEAK_FORMS = [
    {"word": "am", "strong": "ÆM", "weak": "əm, m", "strong_vi": "em", "weak_vi": "ơm, m", "say": "Am I late for the meeting?"},
    {"word": "there", "strong": "ðER", "weak": "ðər", "strong_vi": "đe", "weak_vi": "đơ", "say": "There are two messages for you."},
    {"word": "be", "strong": "BEE", "weak": "bi", "strong_vi": "bi", "weak_vi": "bi (ngắn)", "say": "It will be fine tomorrow."},
    {"word": "shall", "strong": "SHÆL", "weak": "shəl", "strong_vi": "shel", "weak_vi": "shơl", "say": "We shall see what happens."},
    {"word": "she", "strong": "SHEE", "weak": "shi", "strong_vi": "shi", "weak_vi": "shi (ngắn)", "say": "Did she call you back?"},
    {"word": "we", "strong": "WEE", "weak": "wi", "strong_vi": "wi", "weak_vi": "wi (ngắn)", "say": "We can leave whenever you're ready."},
    {"word": "me", "strong": "MEE", "weak": "mi", "strong_vi": "mi", "weak_vi": "mi (ngắn)", "say": "Give me a second to check."},
    {"word": "my", "strong": "MAɪ", "weak": "mə, maɪ", "strong_vi": "mai", "weak_vi": "mơ, mai", "say": "My friend lives near the station."},
    {"word": "their", "strong": "ðER", "weak": "ðər", "strong_vi": "đe", "weak_vi": "đơ", "say": "They parked their car outside."},
    {"word": "who", "strong": "HOO", "weak": "hu", "strong_vi": "hu", "weak_vi": "hu (ngắn)", "say": "Who is waiting at the door?"},
    {"word": "because", "strong": "bɪ-KAWZ", "weak": "bɪ-kəz, kəz", "strong_vi": "bi-côz", "weak_vi": "bi-cơz, cơz", "say": "I stayed home because it rained."},
    {"word": "if", "strong": "IF", "weak": "əf", "strong_vi": "if", "weak_vi": "ơf", "say": "Let me know if you're free."},
]

# Hybrid IPA clean equivalents for the existing 39 s2a rows (strong / weak)
WF_HYBRID = {
    "a, an": ("AY, ÆN", "ə, ən"),
    "the": ("ðEE", "ðə (trước nguyên âm: ði)"),
    "and": ("ÆND", "ən, n"),
    "but": ("BʌT", "bəʔ, bət"),
    "or": ("OR", "ər"),
    "as": ("ÆZ", "əz"),
    "than": ("ðÆN", "ðən"),
    "that (liên từ)": ("ðÆT", "ðəʔ, ðət"),
    "at": ("ÆT", "əʔ, ət"),
    "for": ("FOR", "fər"),
    "from": ("FRʌM", "frəm"),
    "of": ("ʌV", "əv, ə"),
    "to": ("TOO", "tə (trước nguyên âm: tu)"),
    "some": ("SʌM", "səm"),
    "just": ("JʌST", "jəs"),
    "are": ("AR", "ər"),
    "was": ("WAAZ", "wəz"),
    "were": ("WER", "wər"),
    "been": ("BEEN", "bɪn, bən"),
    "can": ("KÆN", "kən"),
    "could": ("KʊD", "kəd"),
    "should": ("SHʊD", "shəd"),
    "would": ("WʊD", "wəd, əd"),
    "must": ("MʌST", "məs"),
    "do": ("DOO", "də (trước nguyên âm: du)"),
    "does": ("DʌZ", "dəz"),
    "have (trợ động từ)": ("HÆV", "həv, əv, v"),
    "has": ("HÆZ", "həz, əz, z"),
    "had": ("HÆD", "həd, əd, d"),
    "will": ("WIL", "wəl, əl, l"),
    "he": ("HEE", "hi, i"),
    "him": ("HIM", "ɪm"),
    "her": ("HER", "ər"),
    "his": ("HIZ", "ɪz"),
    "us": ("ʌS", "əs"),
    "them": ("ðEM", "ðəm, əm"),
    "you": ("YOO", "yə"),
    "your": ("YOR", "yər"),
    "our (bổ sung)": ("OW-ər", "ar"),
}

S2H_CARD = {
    "id": "s2h",
    "stage": "s2",
    "ref": "bổ sung",
    "short": "15 họ đuôi",
    "sym": "-əv",
    "star": True,
    "my": [4, 7, 18],
    "title": "15 họ mẫu đuôi nối âm khái quát (quen 1 đuôi → tách trăm cụm)",
    "rule": "Thay vì học thuộc từng cụm rời, hãy nạp ~15 đuôi biến âm lặp đi lặp lại (-ə-vɪz = of his, -ə-vər = of her, -ə-vəm = of them, -ow-ɾə = out of, SHʊ-ɾəv = should have, -chə/-jə = t/d + you…). Khi đã quen đuôi -ə-vɪz ở care of his, lần đầu nghe out of his, part of his, friend of his tai vẫn tự tách được ngay.",
    "ex": [
        {"w": "takes good [care of his] car", "say": "Yes, he takes good care of his car.", "h": ""},
        {"w": "got [out of his] car", "say": "He got out of his car.", "h": ""},
        {"w": "I [should have] taken a cab", "say": "I should have taken a cab!", "h": ""},
        {"w": "I'll [tell them] about it", "say": "I'll tell them about it.", "h": ""},
        {"w": "a [do-it-yourself] kit", "say": "A do-it-yourself kit.", "h": ""},
    ],
    "tip": "Mở sang Tab 2 (15 Họ mẫu nối âm) để luyện đủ 75 câu mẫu + YouGlish, và luyện audio người thật trong typing-app (PF01–PF15).",
    "yg": ["care of his", "out of his", "should have", "tell them"],
}


WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?(?:-[A-Za-z]+)*")  # same tokens as connected.split_thought_groups
MARK_RE = re.compile(r"(?<![A-Za-z])\*([A-Za-z]+(?:'[A-Za-z]+)?)\*(?![A-Za-z])")  # *word* = whole word stressed
CAPS_NOT_STRESS = {"I", "OK", "TV", "US", "UK", "AU", "IELTS", "BBC", "AI", "USA", "DIY", "CEO", "PM", "AM", "ID", "IT"}
END_STILL_WEAK = {"it", "me", "you", "him", "her", "them", "us", "be"}  # connected.py keeps these weak even at the end


def _stressed_marks(say: str | None, w: str | None) -> list[tuple[str, int]]:
    """Words the source marks as stressed, as (word, nth time it appears): ALL CAPS in `say`, *word* in `w`."""
    out = []
    if say:
        toks = WORD_RE.findall(say)
        for i, t in enumerate(toks):
            if len(t) >= 2 and t.isupper() and t not in CAPS_NOT_STRESS:
                lw = t.lower()
                out.append((lw, sum(1 for x in toks[:i] if x.lower() == lw)))
    if w:
        for m in MARK_RE.finditer(w):
            lw = m.group(1).lower()
            before = WORD_RE.findall(practice_lib.strip(w[:m.start()]))
            out.append((lw, sum(1 for x in before if x.lower() == lw)))
    return out


def clean_pron(text: str, lex: dict, wf: dict, *, accent: str = "us", say: str | None = None, w: str | None = None) -> str:
    """Rule-based transcription. A function word the source marks as stressed (CAPS in `say`, *word* in `w`)
    is read strong in its own thought group, instead of being reduced (I DO like…, It's FOR you…, been)."""
    groups = connected.split_thought_groups(connected.expand_spoken_text(text))
    flat = [(gi, wi, t.lower()) for gi, g in enumerate(groups) for wi, t in enumerate(g)]
    strong: dict[int, set[str]] = {}
    for lw, nth in _stressed_marks(say, w):
        if lw not in connected.FUNCTION_WORDS:
            continue
        hits = [(gi, wi) for gi, wi, t in flat if t == lw]
        if nth >= len(hits):
            continue
        gi, wi = hits[nth]
        if wi == len(groups[gi]) - 1 and lw not in END_STILL_WEAK:
            continue  # last word of its group is read strong already
        strong.setdefault(gi, set()).add(lw)
    if not strong:
        pron, _ = connected.transcribe_sentence(text, lex, wf, accent=accent)
        return pron
    base, tags, rendered = connected.FUNCTION_WORDS, set(), []
    try:  # same steps as connected.transcribe_sentence, with the stressed words taken out of FUNCTION_WORDS per group
        for gi, g in enumerate(groups):
            connected.FUNCTION_WORDS = base - strong.get(gi, set())
            wps = connected._apply_lexical_reductions(g, lex, wf, tags, accent=accent)
            connected._apply_boundary_rules(wps, tags, accent=accent)
            if accent in ("uk", "au"):
                connected._apply_non_rhotic(wps)
            line = connected._render_group(wps)
            if line:
                rendered.append(line)
    finally:
        connected.FUNCTION_WORDS = base
    return " | ".join(rendered)


def keep_old(it: dict) -> None:
    """Freeze the line shown before 13/12/2026 as `h0` (the page shows it on tap when the new line differs),
    and drop a Vietnamese-hint copy that only repeats `h`."""
    if it.get("hv") and it["hv"] == it.get("h"):
        del it["hv"]
    if "h0" not in it and it.get("h"):
        it["h0"] = it["h"]


def upgrade_data_json(lex: dict, wf: dict) -> None:
    p = HERE / "data.json"
    data = json.loads(p.read_text(encoding="utf-8"))

    # Add s2h right after s2g if not present
    if not any(c["id"] == "s2h" for c in data["cards"]):
        idx = next((i for i, c in enumerate(data["cards"]) if c["id"] == "s2g"), 6)
        data["cards"].insert(idx + 1, json.loads(json.dumps(S2H_CARD)))

    for c in data["cards"]:
        cid = c["id"]
        if cid == "s2a":
            existing_words = {r["word"].strip().lower() for r in c["table"]}
            extra_vi = {x["word"]: x for x in EXTRA_WEAK_FORMS}
            for r in c["table"]:
                if r["word"] in WF_HYBRID:
                    r.setdefault("strong_vi", r["strong"])
                    r.setdefault("weak_vi", r["weak"])
                    r["strong"], r["weak"] = WF_HYBRID[r["word"]]
                if r["word"] in extra_vi:
                    r.setdefault("strong_vi", extra_vi[r["word"]]["strong_vi"])
                    r.setdefault("weak_vi", extra_vi[r["word"]]["weak_vi"])
                keep_old(r)
                r["h"] = clean_pron(r["say"], lex, wf, say=r["say"])
            for extra in EXTRA_WEAK_FORMS:
                if extra["word"].lower() not in existing_words:
                    row = dict(extra)
                    row["h"] = clean_pron(row["say"], lex, wf)
                    c["table"].append(row)
                    existing_words.add(extra["word"].lower())
        # (Old Vietnamese hints were moved to `hv` on the first run, 10/12/2026; do not copy `h` there again.)
        for ex in c.get("ex", []):
            if cid == "s10a":
                # Keep the hand-written US/UK label: KE-rə-vɪz has no symbol for the British /ɒ/ (hot, lot) and
                # connected.py's "uk" mode prints the US vowel there, which would teach the opposite of this card.
                continue
            keep_old(ex)
            ex["h"] = clean_pron(ex["say"], lex, wf, say=ex["say"], w=ex.get("w"))
        for cs in c.get("cases", []):
            for ex in cs.get("ex", []):
                keep_old(ex)
                ex["h"] = clean_pron(ex["say"], lex, wf, say=ex["say"], w=ex.get("w"))

    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    s2a_n = len(next(c for c in data["cards"] if c["id"] == "s2a")["table"])
    print(f"Upgraded data.json: {len(data['cards'])} cards, s2a table = {s2a_n} function words")


def upgrade_practice_files(lex: dict, wf: dict) -> None:
    total = 0
    for f in sorted((HERE / "practice").glob("*.json")):
        part = json.loads(f.read_text(encoding="utf-8"))
        for cid, items in part.items():
            for it in items:
                keep_old(it)
                target_txt = practice_lib.strip(it["w"])
                it["h"] = clean_pron(target_txt, lex, wf, say=it.get("say"), w=it["w"])  # s10a: US line; US/UK label stays in hv
                total += 1
        f.write_text(json.dumps(part, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Upgraded practice/*.json: {total} sentences -> KE-rə-vɪz")


def upgrade_echo(lex: dict, wf: dict) -> None:
    p = HERE / "echo.json"
    items = json.loads(p.read_text(encoding="utf-8"))
    for it in items:
        t = practice_lib.strip(it["w"].replace(" |", ""))
        keep_old(it)
        it["h"] = clean_pron(t, lex, wf, w=it["w"])
    p.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Upgraded echo.json: {len(items)} sentences -> KE-rə-vɪz")


def upgrade_new_datasets(lex: dict, wf: dict) -> None:
    # patterns.json
    pp = HERE / "patterns.json"
    pdata = json.loads(pp.read_text(encoding="utf-8"))
    for fam in pdata["families"]:
        for it in fam["items"]:
            keep_old(it)
            it["h"] = clean_pron(it["say"], lex, wf, say=it["say"], w=it.get("w"))
    for wp in pdata["weak_pairs"]:
        wp["hs"] = [[clean_pron(a, lex, wf), clean_pron(b, lex, wf)] for a, b in wp["items"]]
    pp.write_text(json.dumps(pdata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Upgraded patterns.json: {len(pdata['families'])} families, {len(pdata['weak_pairs'])} weak_pair sets")

    # collocations.json
    cp = HERE / "collocations.json"
    cdata = json.loads(cp.read_text(encoding="utf-8"))
    for it in cdata["items"]:
        keep_old(it)
        it["h"] = clean_pron(it["say"], lex, wf, say=it["say"])
    cp.write_text(json.dumps(cdata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Upgraded collocations.json: {len(cdata['items'])} items")

    # dialogues.json (respect dialogue accent: us / uk / au)
    dp = HERE / "dialogues.json"
    ddata = json.loads(dp.read_text(encoding="utf-8"))
    turns_n = 0
    for dlg in ddata["dialogues"]:
        acc = dlg.get("accent", "us")
        for tr in dlg["turns"]:
            keep_old(tr)
            tr["h"] = clean_pron(tr["say"], lex, wf, accent=acc, say=tr["say"])
            turns_n += 1
    dp.write_text(json.dumps(ddata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Upgraded dialogues.json: {len(ddata['dialogues'])} dialogues, {turns_n} turns")

    # ielts_predict.json (respect card accent: us / uk / au)
    ip = HERE / "ielts_predict.json"
    idata = json.loads(ip.read_text(encoding="utf-8"))
    for card in idata["cards"]:
        acc = card.get("accent", "us")
        keep_old(card)
        card["h"] = clean_pron(card["script"], lex, wf, accent=acc, say=card["script"])
    ip.write_text(json.dumps(idata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Upgraded ielts_predict.json: {len(idata['cards'])} cards")


def main() -> None:
    lex = connected.load_lexicon()
    wf = connected.load_weak_forms()
    upgrade_data_json(lex, wf)
    upgrade_practice_files(lex, wf)
    upgrade_echo(lex, wf)
    upgrade_new_datasets(lex, wf)


if __name__ == "__main__":
    main()
