"""Generate & reuse ElevenLabs audio for the upgraded hoc-quy-tac web app (5 tabs).

Usage:
  python -I gen_audio.py              # dry-run plan (counts + estimated credits + balance)
  python -I gen_audio.py --bakeoff    # synthesize 8 diverse sample clips (incl. /with-timestamps) to verify quality
  python -I gen_audio.py --yes        # generate all missing clips (needs ELEVENLABS_API_KEY env var)

Reuses existing files in hoc-quy-tac/audio and D:\\English\\typing-app\\data\\audio at zero cost.
The API key is read ONLY from ELEVENLABS_API_KEY and never printed or written.
"""
from __future__ import annotations

import base64
import concurrent.futures
import hashlib
import json
import os
import re
import shutil
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "audio"
APP = Path(r"D:\English\typing-app")

VOICES = {
    "jon": "MFZUKuGQUsGJPQjTS4wC",
    "hope": "OYTbf65OHHFELVut7v2H",
    "mark": "UgBBYS2sOqTuMpoF3BR0",
    "jessica": "g6xIsTj2HwM6VR4iXFCw",
    "archer": "Fahco4VZzobUeiPqni1S",
    "lucy": "lcMyyd2HUfFzxdCaC4Ta",
    "tom": "DYkrAHD8iwork3YSUBbs",
    "emma": "56bWURjYFHyYyVf490Dp",
    # ElevenLabs premade voice: usable on the free plan (library voices above need a paid plan, HTTP 402)
    "chris": "iP95p4xoKVk53GoZ742B",
}
APP_SLUG = {
    "jon": "el-jon",
    "hope": "el-hope",
    "mark": "el-mark",
    "jessica": "el-jessica-ab",
    "archer": "el-archer-gb",
    "lucy": "el-lucy-gb",
    "tom": "el-tom-au",
    "emma": "el-emma-au",
}
MODEL = "eleven_v4"
URL = "https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128"
URL_TS = "https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128"
MAX_CREDITS = int(os.environ.get("QTN_MAX_CREDITS", "15000"))
TS_PATH = HERE / "timestamps.json"

sys.path.insert(0, str(APP))
sys.path.insert(0, str(HERE))
from backend.audio_store import tkey  # read-only reuse of typing-app audio index
import practice_lib


def slow_text(phrase: str) -> str:
    return " ".join(w[:1].upper() + w[1:] + "." for w in phrase.split())


def pick_us_voice(say: str, pool: tuple[str, ...] = ("jon", "hope")) -> str:
    h = int(hashlib.sha1(say.encode("utf-8")).hexdigest()[:4], 16)
    return pool[h % len(pool)]


def fname(voice: str, say: str) -> str:
    return f"{voice}/{hashlib.sha1(f'{voice}|{say}'.encode('utf-8')).hexdigest()[:12]}.mp3"


def est(say: str) -> int:
    return max(1, round(0.24 * len(say)))


def card_jobs() -> dict[tuple[str, str], float]:
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    out: dict[tuple[str, str], float] = {}
    for c in data["cards"]:
        exs = list(c.get("ex", [])) + [e for cs in c.get("cases", []) for e in cs["ex"]] + list(c.get("table", []))
        for e in exs:
            out[("jon", e["say"])] = 0.45
            if e.get("slow"):
                out[("jon", slow_text(e["slow"]))] = 0.45
            if e.get("uk"):
                out[("archer", e["say"])] = 0.45
        for p in c.get("pairs", []):
            for a, b in p["items"]:
                for s in (a, b):
                    st = 0.45 if " " in s else 0.4
                    for v in ("jon", "hope"):
                        out[(v, s)] = st
    return out


def pattern_jobs() -> dict[tuple[str, str], float]:
    p = HERE / "patterns.json"
    if not p.exists():
        return {}
    pdata = json.loads(p.read_text(encoding="utf-8"))
    out: dict[tuple[str, str], float] = {}
    for fam in pdata.get("families", []):
        for it in fam.get("items", []):
            v = pick_us_voice(it["say"], ("jon", "hope"))
            out[(v, it["say"])] = 0.45
    for wp in pdata.get("weak_pairs", []):
        for a, b in wp.get("items", []):
            for s in (a, b):
                for v in ("jon", "hope"):
                    out[(v, s)] = 0.45
    return out


def collocation_voice(item: dict) -> str:
    return pick_us_voice(item["say"], ("jon", "hope", "mark", "jessica"))


def collocation_jobs() -> tuple[dict[tuple[str, str], float], dict[tuple[str, str], tuple[str, str]]]:
    """Returns (audio_jobs, ts_targets) where ts_targets maps (voice, say) -> (col_id, target_phrase)."""
    p = HERE / "collocations.json"
    if not p.exists():
        return {}, {}
    cdata = json.loads(p.read_text(encoding="utf-8"))
    out: dict[tuple[str, str], float] = {}
    ts_targets: dict[tuple[str, str], tuple[str, str]] = {}
    for it in cdata.get("items", []):
        v = collocation_voice(it)
        out[(v, it["say"])] = 0.45
        if it.get("pp") and it.get("target"):
            ts_targets[(v, it["say"])] = (it["id"], it["target"])
    return out, ts_targets


def dialogue_jobs() -> dict[tuple[str, str], float]:
    p = HERE / "dialogues.json"
    if not p.exists():
        return {}
    ddata = json.loads(p.read_text(encoding="utf-8"))
    out: dict[tuple[str, str], float] = {}
    for dlg in ddata.get("dialogues", []):
        sp_map = {k: v["voice"] for k, v in dlg["speakers"].items()}
        for tr in dlg.get("turns", []):
            v = sp_map[tr["sp"]]
            out[(v, tr["say"])] = 0.45
    return out


def ielts_jobs() -> dict[tuple[str, str], float]:
    p = HERE / "ielts_predict.json"
    if not p.exists():
        return {}
    idata = json.loads(p.read_text(encoding="utf-8"))
    out: dict[tuple[str, str], float] = {}
    for card in idata.get("cards", []):
        out[(card["voice"], card["script"])] = 0.45
    return out


def jobs() -> tuple[dict[tuple[str, str], float], dict[tuple[str, str], tuple[str, str]]]:
    base = card_jobs()
    out = dict(base)
    for it in practice_lib.load(frozenset(base)):
        out.setdefault((it["voice"], it["say"]), 0.45)
        if it["uk"]:
            out.setdefault(("archer", it["say"]), 0.45)
    for it in practice_lib.load_echo(frozenset(base)):
        out.setdefault((it["voice"], it["say"]), 0.45)
    for k, st in pattern_jobs().items():
        out.setdefault(k, st)
    col_j, ts_targets = collocation_jobs()
    for k, st in col_j.items():
        out.setdefault(k, st)
    for k, st in dialogue_jobs().items():
        out.setdefault(k, st)
    for k, st in ielts_jobs().items():
        out.setdefault(k, st)
    return out, ts_targets


def api_key() -> str:
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not k:
        raise SystemExit("THIEU ELEVENLABS_API_KEY")
    return k


def remaining():
    try:
        req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": api_key()})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        return d["character_limit"] - d["character_count"]
    except Exception as e:
        return f"khong doc duoc ({type(e).__name__})"


def compute_pause_ms(alignment: dict | None, target: str) -> dict | None:
    if not alignment or not alignment.get("characters"):
        return None
    chars = alignment["characters"]
    starts = alignment.get("character_start_times_seconds") or []
    ends = alignment.get("character_end_times_seconds") or []
    if len(chars) != len(starts) or len(chars) != len(ends):
        return None
    joined = "".join(chars)
    dur_ms = int(round((ends[-1] if ends else 0.0) * 1000))
    m = re.search(re.escape(target), joined, re.I)
    if not m:
        # Try normalizing punctuation/spaces
        norm_t = re.sub(r"[^a-z0-9']+", " ", target.lower()).strip()
        words = norm_t.split()
        if words:
            pat = r"\b" + r"\W+".join(re.escape(w) for w in words) + r"\b"
            m = re.search(pat, joined, re.I)
    if not m:
        return {"pause_ms": int(dur_ms * 0.45), "end_ms": int(dur_ms * 0.8), "dur_ms": dur_ms, "approx": True}
    s_idx = m.start()
    e_idx = max(s_idx, m.end() - 1)
    pause_ms = max(250, int(round(starts[s_idx] * 1000)) - 45)
    end_ms = int(round(ends[e_idx] * 1000))
    return {"pause_ms": pause_ms, "end_ms": end_ms, "dur_ms": dur_ms}


def synth(voice: str, say: str, stability: float, *, with_ts: bool = False):
    body = json.dumps({
        "text": say,
        "model_id": MODEL,
        "language_code": "en",
        "voice_settings": {"stability": stability},
    }).encode("utf-8")
    url = (URL_TS if with_ts else URL).format(vid=VOICES[voice])
    for attempt in range(5):
        req = urllib.request.Request(
            url, data=body, method="POST",
            headers={"xi-api-key": api_key(), "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read()
                cost = int(r.headers.get("character-cost") or 0)
                if not with_ts:
                    return raw, cost, None
                doc = json.loads(raw.decode("utf-8"))
                mp3 = base64.b64decode(doc["audio_base64"])
                align = doc.get("alignment") or doc.get("normalized_alignment")
                return mp3, cost or est(say), align
        except urllib.error.HTTPError as e:
            if e.code in (409, 429, 500, 502, 503, 504) and attempt < 4:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:250]}") from None
    raise RuntimeError("ElevenLabs: max retries exceeded")


def load_ts_cache() -> dict:
    if TS_PATH.exists():
        return json.loads(TS_PATH.read_text(encoding="utf-8"))
    return {}


def save_ts_cache(ts_cache: dict) -> None:
    tmp = TS_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(ts_cache, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(TS_PATH)


def main() -> None:
    go = "--yes" in sys.argv
    bakeoff = "--bakeoff" in sys.argv
    idx_path = APP / "data/audio/index.json"
    index = json.loads(idx_path.read_text(encoding="utf-8"))["files"] if idx_path.exists() else {}
    ts_cache = load_ts_cache()

    all_jobs, ts_targets = jobs()
    amap: dict[str, dict[str, str]] = {}
    todo: list[tuple[str, str, float, Path, tuple[str, str] | None]] = []
    reuse: list[tuple[Path, Path]] = []

    for (voice, say), st in sorted(all_jobs.items()):
        rel = fname(voice, say)
        amap.setdefault(voice, {})[say] = "audio/" + rel
        dst = OUT / rel
        ts_info = ts_targets.get((voice, say))
        need_ts = bool(ts_info and ts_info[0] not in ts_cache)

        if dst.exists() and not need_ts:
            continue
        if not dst.exists() and not need_ts:
            src_rel = index.get(tkey(say), {}).get(APP_SLUG[voice])
            if src_rel and (APP / "data/audio" / src_rel).exists():
                reuse.append((APP / "data/audio" / src_rel, dst))
                continue
        todo.append((voice, say, st, dst, ts_info if need_ts else None))

    credits = sum(est(s) for _, s, _, _, _ in todo)
    ts_n = sum(1 for *_, ti in todo if ti is not None)
    print(f"files total {sum(len(v) for v in amap.values())}; reuse from app {len(reuse)}; to generate {len(todo)} (with-timestamps: {ts_n}); est credits {credits}")
    print("credits remaining:", remaining())

    for src, dst in reuse:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    (HERE / "audio_map.json").write_text(json.dumps(amap, ensure_ascii=False, indent=1), encoding="utf-8")

    if not go and not bakeoff:
        by_v: dict[str, int] = {}
        for v, *_ in todo:
            by_v[v] = by_v.get(v, 0) + 1
        print("by voice:", by_v)
        for v, s, _, _, ti in todo[:12]:
            print("  todo:", v, "[TS]" if ti else "    ", s[:70])
        return

    if bakeoff:
        # Pick 8 diverse samples: 2 TS pause-predict, 1 UK, 1 AU, 2 jon/hope, 2 mark/jessica
        picked = []
        picked += [x for x in todo if x[4] is not None][:2]
        picked += [x for x in todo if x[0] in ("archer", "lucy") and x not in picked][:2]
        picked += [x for x in todo if x[0] in ("tom", "emma") and x not in picked][:2]
        picked += [x for x in todo if x[0] in ("mark", "jessica") and x not in picked][:2]
        todo = picked[:8]
        print(f"=== BAKE-OFF: generating {len(todo)} representative clips ===")

    if credits > MAX_CREDITS and not bakeoff:
        raise SystemExit(f"estimate {credits} > cap {MAX_CREDITS}")

    # 1 lock per voice so concurrent threads NEVER hit the same voice simultaneously (prevents HTTP 409)
    voice_locks = {v: threading.Lock() for v in VOICES}
    state_lock = threading.Lock()
    used = 0
    done = 0
    errors: list[tuple[str, str, str]] = []
    stop_flag = False

    def run_one(item):
        nonlocal used, done, stop_flag
        voice, say, st, dst, ts_info = item
        with state_lock:
            if stop_flag:
                return
        with voice_locks[voice]:
            with state_lock:
                if stop_flag:
                    return
            try:
                mp3, cost, align = synth(voice, say, st, with_ts=(ts_info is not None))
            except Exception as e:
                with state_lock:
                    errors.append((voice, say, str(e)))
                return
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_suffix(".tmp")
        tmp.write_bytes(mp3)
        tmp.replace(dst)
        with state_lock:
            used += cost
            done += 1
            if ts_info is not None:
                cid, target = ts_info
                ts_rec = compute_pause_ms(align, target)
                if ts_rec:
                    ts_cache[cid] = ts_rec
                    save_ts_cache(ts_cache)
                if bakeoff:
                    print(f"  [BAKE-TS] {cid} ({voice}) cost={cost} size={len(mp3)}B ts={ts_rec} | {say}")
            elif bakeoff:
                print(f"  [BAKE] ({voice}) cost={cost} size={len(mp3)}B | {say}")
            if not bakeoff and done % 25 == 0:
                print(f"  {done}/{len(todo)} done, credits {used}, errors {len(errors)}")
            if not bakeoff and used > MAX_CREDITS:
                print("stop: credit cap reached")
                stop_flag = True

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        ex.map(run_one, todo)

    save_ts_cache(ts_cache)
    print(f"generated {done}; credits used {used}; errors {len(errors)}; timestamps saved {len(ts_cache)}")
    for e in errors[:15]:
        print("  ERR", e)
    print("credits remaining:", remaining())


if __name__ == "__main__":
    main()
