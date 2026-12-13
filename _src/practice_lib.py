"""Speaking-practice sentences: load practice/*.json, derive target text, id and voice.

Item fields in the source files:
  w    sentence with the page's markup: [x] highlight, {x} dropped sound, *x* stressed,
       (y) inserted glide, ‿ link, | thought-group break, ↘ ↗ intonation
  h    how to say it (Vietnamese letters), v  Vietnamese meaning
  f    group label; carried forward to the next items of the same card until changed
  say  text for TTS when it differs from the target (gonna, CAPS for stress)
  alt  other spellings Google may write that also count as right
  uk   also make a British (Archer) version
"""
import hashlib, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def fname(voice: str, say: str) -> str:
    return f"{voice}/{hashlib.sha1(f'{voice}|{say}'.encode('utf-8')).hexdigest()[:12]}.mp3"


def strip(w: str) -> str:
    s = re.sub(r"\((\w)\)", "", w).replace("‿", " ")
    s = re.sub(r"[\[\]{}*↘↗]", "", s).replace("|", ",")
    s = re.sub(r"\s+([,.?!])", r"\1", s)
    s = re.sub(r",\s*([,.?!])", r"\1", s)
    return re.sub(r"\s{2,}", " ", s).strip()


def pick_voice(say, existing):
    if ("jon", say) in existing:
        return "jon"
    if ("hope", say) in existing:
        return "hope"
    return "jon" if int(hashlib.sha1(say.encode("utf-8")).hexdigest()[:2], 16) % 2 == 0 else "hope"


def level(n_words: int) -> int:
    return 1 if n_words <= 10 else 2 if n_words <= 14 else 3


def load_echo(existing=frozenset()):
    """Long sentences for the listen-once, say-it-back drill. '|' marks the thought groups."""
    out, seen = [], set()
    for it in json.loads((HERE / "echo.json").read_text(encoding="utf-8")):
        t = strip(it["w"].replace(" |", ""))  # groups are for display; the audio stays natural
        iid = "e" + hashlib.sha1(t.encode("utf-8")).hexdigest()[:7]
        if iid in seen:
            raise SystemExit(f"duplicate echo sentence: {t}")
        seen.add(iid)
        n = len(t.split())
        out.append({"id": iid, "w": it["w"], "t": t, "v": it["v"], "n": n, "lv": level(n), "say": t,
                    "voice": pick_voice(t, existing), "alt": it.get("alt", [])})
    return out


def card_order():
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    return [c["id"] for c in data["cards"]]


def load(existing=frozenset()):
    """existing: set of (voice, say) already made for the cards, reused when possible."""
    raw = {}
    for f in sorted((HERE / "practice").glob("*.json")):
        part = json.loads(f.read_text(encoding="utf-8"))
        dup = set(raw) & set(part)
        if dup:
            raise SystemExit(f"card listed twice: {dup}")
        raw.update(part)
    order = card_order()
    unknown = set(raw) - set(order)
    if unknown:
        raise SystemExit(f"unknown card ids: {unknown}")
    items, seen = [], set()
    for cid in order:
        f = None
        for it in raw.get(cid, []):
            f = it.get("f", f)
            t = strip(it["w"])
            say = it.get("say", t)
            iid = hashlib.sha1(f"{cid}|{t}".encode("utf-8")).hexdigest()[:8]
            if iid in seen:
                raise SystemExit(f"duplicate sentence in {cid}: {t}")
            seen.add(iid)
            if ("jon", say) in existing:
                voice = "jon"
            elif ("hope", say) in existing:
                voice = "hope"
            else:
                voice = "jon" if int(hashlib.sha1(say.encode("utf-8")).hexdigest()[:2], 16) % 2 == 0 else "hope"
            items.append({"id": iid, "c": cid, "f": f or "", "w": it["w"], "t": t, "h": it["h"], "h0": it.get("h0", ""), "v": it["v"],
                          "say": say, "voice": voice, "uk": bool(it.get("uk")), "alt": it.get("alt", []),
                          "me": (f or "").startswith("Lỗi thật"), "p": (f or "").startswith("Cặp đối")})
    return items
