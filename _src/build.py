"""Build upgraded hoc-quy-tac 5-tab PWA + offline mo-tren-may.html.

Writes:
  ../index.html          main page (inline 46 cards + card audio index; lazy loads practice.json & extras.json)
  ../practice.json       929 speaking-practice sentences (654 rules + 75 patterns + 200 collocations)
  ../extras.json         patterns, weak_pairs, collocations (+ pause_ms timestamps), dialogues, ielts_predict
  ../mo-tren-may.html    complete offline copy for double-click file:// opening
  ../packs/*.mp3         audio packs (c-*, p-*, e-*, pf-*, wp-*, col-*, dlg-*, ip-all)
  ../sw.js               PWA service worker stamped with build hash
  ../manifest.webmanifest, ../.nojekyll, ../icon.svg, ../icon-192.png, ../icon-512.png
"""
from __future__ import annotations

import hashlib
import json
import shutil
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import gen_audio
import practice_lib

# Transcriptions checked against the audio, keyed by audio file ("jon/3d08aa9ce445.mp3"):
#   {"jon/…mp3": {"h": "<KE-rə-vɪz line>", "nguon": "<who checked, when>", "ghi_chu": "<optional>"}}
# They win over the rule-based `h` in the _src JSON files, and upgrade_phonetics.py never touches this file.
DUYET_PATH = HERE / "h_da_duyet.json"
DUYET: dict[str, dict] = json.loads(DUYET_PATH.read_text(encoding="utf-8")) if DUYET_PATH.exists() else {}


def settle(o: dict, rel: str) -> dict:
    """Put the final line in o["h"] (audio-checked if there is one) and keep the pre-13/12 line `h0`
    only where it differs, so the page offers "Xem bản cũ" just on those sentences."""
    ok = DUYET.get(rel.removeprefix("audio/")) if rel else None
    if ok and ok.get("h"):
        o["h"] = ok["h"]
    if not o.get("h0") or o["h0"] in (o.get("h"), o.get("hv")):
        o.pop("h0", None)
    return o


def make_png_icon(size: int) -> bytes:
    """Pure-Python PNG icon (rounded indigo square with warm amber soundwave bars)."""
    bg = (29, 78, 216, 255)      # #1d4ed8
    fg = (255, 255, 255, 255)    # white
    acc = (251, 191, 36, 255)    # amber #fbbf24
    trans = (0, 0, 0, 0)
    r = size * 0.22
    # 5 soundwave bars centered
    bars = [
        (0.24, 0.34, 0.10, 0.32, fg),
        (0.36, 0.22, 0.10, 0.56, acc),
        (0.48, 0.16, 0.10, 0.68, fg),
        (0.60, 0.26, 0.10, 0.48, acc),
        (0.72, 0.36, 0.10, 0.28, fg),
    ]
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        ny = (y + 0.5) / size
        for x in range(size):
            nx = (x + 0.5) / size
            # rounded rect test
            dx = max(r - x, 0.0, x - (size - 1 - r))
            dy = max(r - y, 0.0, y - (size - 1 - r))
            if dx * dx + dy * dy > r * r:
                rows.extend(trans)
                continue
            px = bg
            for bx, by, bw, bh, col in bars:
                if bx <= nx <= bx + bw and by <= ny <= by + bh:
                    px = col
                    break
            rows.extend(px)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(rows), 9)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def write_pwa_assets(build_id: str, pack_names: list[str]) -> None:
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <rect width="128" height="128" rx="28" fill="#1d4ed8"/>
  <rect x="28" y="44" width="12" height="40" rx="6" fill="#fff"/>
  <rect x="44" y="28" width="12" height="72" rx="6" fill="#fbbf24"/>
  <rect x="60" y="20" width="12" height="88" rx="6" fill="#fff"/>
  <rect x="76" y="34" width="12" height="60" rx="6" fill="#fbbf24"/>
  <rect x="92" y="46" width="12" height="36" rx="6" fill="#fff"/>
</svg>
"""
    (ROOT / "icon.svg").write_text(svg, encoding="utf-8")
    (ROOT / "icon-192.png").write_bytes(make_png_icon(192))
    (ROOT / "icon-512.png").write_bytes(make_png_icon(512))

    manifest = {
        "name": "English Listening & Speaking Lab",
        "short_name": "Sound Lab",
        "description": "46 quy tắc nghe, 51 từ yếu, 15 họ mẫu nối âm, 200 collocations, 15 hội thoại & phòng luyện dự đoán.",
        "start_url": "./",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": "#1d4ed8",
        "icons": [
            {"src": "icon.svg", "sizes": "any", "type": "image/svg+xml"},
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    (ROOT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    sw = f"""const BUILD = {json.dumps(build_id)};
const APP_CACHE = "soundlab-app-" + BUILD;
const AUDIO_CACHE = "soundlab-audio-v1";
const APP_FILES = ["./", "./index.html", "./practice.json", "./extras.json", "./manifest.webmanifest", "./icon.svg", "./icon-192.png", "./icon-512.png"];
const PACK_FILES = {json.dumps(["./packs/" + n for n in pack_names])};

self.addEventListener("install", e => {{
  e.waitUntil(caches.open(APP_CACHE).then(c => c.addAll(APP_FILES)).then(() => self.skipWaiting()));
}});

self.addEventListener("activate", e => {{
  const keep = new Set(PACK_FILES.map(f => new URL(f, self.registration.scope).href));
  e.waitUntil(
    caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("soundlab-app-") && k !== APP_CACHE).map(k => caches.delete(k))))
      .then(() => caches.open(AUDIO_CACHE))
      .then(c => c.keys().then(rs => Promise.all(rs.filter(r => !keep.has(r.url)).map(r => c.delete(r)))))  // old copies of changed packs
      .then(() => self.clients.claim())
  );
}});

self.addEventListener("fetch", e => {{
  const req = e.request;
  if (req.method !== "GET") return;
  const u = new URL(req.url);
  if (u.origin !== location.origin) return;
  if (u.pathname.includes("/packs/")) {{
    e.respondWith(
      caches.open(AUDIO_CACHE).then(c => c.match(req).then(hit => hit || fetch(req).then(res => {{
        if (res.ok) c.put(req, res.clone());
        return res;
      }})))
    );
    return;
  }}
  e.respondWith(
    fetch(req).then(res => {{
      if (res.ok) {{
        const cp = res.clone();
        caches.open(APP_CACHE).then(c => c.put(req, cp));
      }}
      return res;
    }}).catch(() => caches.match(req))
  );
}});

self.addEventListener("message", e => {{
  if (e.data && e.data.type === "SAVE_ALL_AUDIO") {{
    e.waitUntil((async () => {{
      const cache = await caches.open(AUDIO_CACHE);
      let done = 0;
      const total = PACK_FILES.length;
      for (const f of PACK_FILES) {{
        try {{
          if (!(await cache.match(f))) {{
            const res = await fetch(f);
            if (res.ok) await cache.put(f, res);
          }}
        }} catch (_err) {{}}
        done++;
        const cs = await self.clients.matchAll();
        cs.forEach(cl => cl.postMessage({{ type: "SAVE_PROGRESS", done, total }}));
      }}
    }})());
  }}
}});
"""
    (ROOT / "sw.js").write_text(sw, encoding="utf-8", newline="\n")


def main() -> None:
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    pdata = json.loads((HERE / "patterns.json").read_text(encoding="utf-8"))
    cdata = json.loads((HERE / "collocations.json").read_text(encoding="utf-8"))
    ddata = json.loads((HERE / "dialogues.json").read_text(encoding="utf-8"))
    idata = json.loads((HERE / "ielts_predict.json").read_text(encoding="utf-8"))
    ts_cache = json.loads((HERE / "timestamps.json").read_text(encoding="utf-8")) if (HERE / "timestamps.json").exists() else {}
    for c in data["cards"]:
        for e in list(c.get("ex", [])) + [e for cs in c.get("cases", []) for e in cs["ex"]] + list(c.get("table", [])):
            settle(e, "" if c["id"] == "s10a" else "audio/" + practice_lib.fname("jon", e["say"]))

    PACKS = ROOT / "packs"
    if PACKS.exists():
        shutil.rmtree(PACKS)
    PACKS.mkdir()

    ref_of: dict[str, str] = {}

    # Phones keep packs in a cache that never expires. A pack whose bytes differ from pack_v0.json (13/12/2026)
    # is asked for as "name?v=<hash>", so the phone fetches the new copy; unchanged packs keep their old address.
    pack_v0 = json.loads((HERE / "pack_v0.json").read_text(encoding="utf-8")) if (HERE / "pack_v0.json").exists() else {}
    pack_url: dict[str, str] = {}

    def make_pack(name: str, paths: list[str]) -> int:
        parts, seen, out = [], set(), bytearray()
        for p in paths:
            if p in ref_of or p in seen or not (ROOT / p).exists():
                continue
            seen.add(p)
            b = (ROOT / p).read_bytes()
            parts.append((p, len(out), len(b)))
            out += b
        if not out:
            return 0
        h = hashlib.sha1(bytes(out)).hexdigest()[:8]
        url = name if pack_v0.get(name) == h else f"{name}?v={h}"
        pack_url[name] = url
        for p, off, n in parts:
            ref_of[p] = f"{url}|{off}|{n}"
        (PACKS / name).write_bytes(bytes(out))
        return len(out)

    def card_keys(c: dict) -> list[tuple[str, str]]:
        keys = []
        exs = list(c.get("ex", [])) + [e for cs in c.get("cases", []) for e in cs["ex"]] + list(c.get("table", []))
        for e in exs:
            keys.append(("jon", e["say"]))
            if e.get("slow"):
                keys.append(("jon", gen_audio.slow_text(e["slow"])))
            if e.get("uk"):
                keys.append(("archer", e["say"]))
        for p in c.get("pairs", []):
            for a, b in p["items"]:
                for s in (a, b):
                    keys += [("jon", s), ("hope", s)]
        return keys

    # 1. Card packs
    aud: dict[str, dict[str, str]] = {}
    for c in data["cards"]:
        keys = card_keys(c)
        make_pack(f"c-{c['id']}.mp3", ["audio/" + practice_lib.fname(v, s) for v, s in keys])
        for v, s in keys:
            r = ref_of.get("audio/" + practice_lib.fname(v, s))
            if r:
                aud.setdefault(v, {})[s] = r

    # 2. Speaking practice packs (654 rule sentences)
    base_jobs = frozenset(gen_audio.card_jobs())
    items = practice_lib.load(base_jobs)
    by_card: dict[str, list[dict]] = {}
    for it in items:
        it["pa"] = "audio/" + practice_lib.fname(it["voice"], it["say"])
        it["pu"] = "audio/" + practice_lib.fname("archer", it["say"]) if it["uk"] else ""
        by_card.setdefault(it["c"], []).append(it)
    for cid, its in by_card.items():
        make_pack(f"p-{cid}.mp3", [p for it in its for p in (it["pa"], it["pu"]) if p])

    # 3. Echo packs (75 long sentences)
    echo = practice_lib.load_echo(base_jobs)
    echo_raw = json.loads((HERE / "echo.json").read_text(encoding="utf-8"))
    echo_h_map = {practice_lib.strip(x["w"].replace(" |", "")): x.get("h", "") for x in echo_raw}
    echo_h0_map = {practice_lib.strip(x["w"].replace(" |", "")): x.get("h0", "") for x in echo_raw}
    for lv in (1, 2, 3):
        make_pack(f"e-{lv}.mp3", ["audio/" + practice_lib.fname(e["voice"], e["say"]) for e in echo if e["lv"] == lv])
    data["echo"] = [
        settle({
            "id": e["id"], "w": e["w"], "t": e["t"], "h": echo_h_map.get(e["t"], ""), "h0": echo_h0_map.get(e["t"], ""),
            "v": e["v"], "n": e["n"], "lv": e["lv"], "vo": e["voice"],
            "a": ref_of.get("audio/" + practice_lib.fname(e["voice"], e["say"]), ""),
            **({"alt": e["alt"]} if e["alt"] else {}),
        }, "audio/" + practice_lib.fname(e["voice"], e["say"]))
        for e in echo
    ]

    # 4. Pattern family packs (pf-01..pf-15) & Weak-chunk HVPT packs (wp-01..wp-06)
    pf_out = []
    pf_off = []
    pf_practice_rows = []
    pf_practice_off = []
    for fam in pdata["families"]:
        paths = []
        fam_items = []
        fam_items_off = []
        for idx, it in enumerate(fam["items"], 1):
            v = gen_audio.pick_us_voice(it["say"], ("jon", "hope"))
            rel = "audio/" + practice_lib.fname(v, it["say"])
            paths.append(rel)
            fam_items.append((idx, v, rel, it))
        make_pack(f"{fam['id']}.mp3", paths)
        built_items = []
        for idx, v, rel, it in fam_items:
            ref = ref_of.get(rel, "")
            hh = settle({"h": it.get("h", ""), "h0": it.get("h0", "")}, rel)
            built_items.append({"w": it["w"], "say": it["say"], **hh, "v": it["v"], "vo": v, "a": ref})
            fam_items_off.append({"w": it["w"], "say": it["say"], **hh, "v": it["v"], "vo": v, "a": rel if (ROOT / rel).exists() else ""})
            pid = f"{fam['id']}-{idx}"
            prow = {"id": pid, "c": "_pf", "f": f"{fam['tail']} · {fam['name']}", "w": it["w"], "t": it["say"], **hh, "v": it["v"], "a": ref, "vo": v}
            pf_practice_rows.append(prow)
            pf_practice_off.append({**prow, "a": rel if (ROOT / rel).exists() else ""})
        pf_out.append({**{k: fam[k] for k in ("id", "tail", "name", "rule", "yg")}, "items": built_items})
        pf_off.append({**{k: fam[k] for k in ("id", "tail", "name", "rule", "yg")}, "items": fam_items_off})

    wp_out = []
    wp_off = []
    for wp in pdata["weak_pairs"]:
        paths = []
        for a, b in wp["items"]:
            for s in (a, b):
                for v in ("jon", "hope"):
                    paths.append("audio/" + practice_lib.fname(v, s))
        make_pack(f"{wp['id']}.mp3", paths)
        aud_wp = {}
        aud_wp_off = {}
        for a, b in wp["items"]:
            for s in (a, b):
                for v in ("jon", "hope"):
                    rel = "audio/" + practice_lib.fname(v, s)
                    if rel in ref_of:
                        aud_wp.setdefault(v, {})[s] = ref_of[rel]
                    if (ROOT / rel).exists():
                        aud_wp_off.setdefault(v, {})[s] = rel
        wp_out.append({**wp, "aud": aud_wp})
        wp_off.append({**wp, "aud": aud_wp_off})

    # 5. Collocation packs (col-<grp>.mp3) + timestamps
    col_by_grp: dict[str, list[dict]] = {}
    for it in cdata["items"]:
        col_by_grp.setdefault(it["grp"], []).append(it)
    col_out = []
    col_off = []
    col_practice_rows = []
    col_practice_off = []
    grp_names = {g["id"]: g["name"] for g in cdata["groups"]}
    for gid, grp_items in col_by_grp.items():
        paths = ["audio/" + practice_lib.fname(gen_audio.collocation_voice(it), it["say"]) for it in grp_items]
        make_pack(f"col-{gid}.mp3", paths)
    for it in cdata["items"]:
        v = gen_audio.collocation_voice(it)
        rel = "audio/" + practice_lib.fname(v, it["say"])
        ref = ref_of.get(rel, "")
        ts = ts_cache.get(it["id"])
        hh = settle({"h": it.get("h", ""), "h0": it.get("h0", "")}, rel)
        rec = {
            "id": it["id"], "grp": it["grp"], "phrase": it["phrase"], "say": it["say"],
            "target": it["target"], **hh, "v": it["v"], "tip": it.get("tip", ""),
            "yg": it.get("yg", it["phrase"]), "vo": v, "a": ref,
            **({"pp": 1, "ts": ts} if it.get("pp") else {}),
        }
        col_out.append(rec)
        col_off.append({**rec, "a": rel if (ROOT / rel).exists() else ""})
        prow = {
            "id": it["id"], "c": "_col", "f": f"Collocation · {grp_names.get(it['grp'], it['grp'])} ({it['phrase']})",
            "w": it["say"].replace(it["target"], f"[{it['target']}]", 1) if it["target"] in it["say"] else it["say"],
            "t": it["say"], **hh, "v": f"{it['phrase']} — {it['v']}", "a": ref, "vo": v,
        }
        col_practice_rows.append(prow)
        col_practice_off.append({**prow, "a": rel if (ROOT / rel).exists() else ""})

    # 6. Dialogue packs (dlg-d01.mp3..dlg-d15.mp3)
    dlg_out = []
    dlg_off = []
    for dlg in ddata["dialogues"]:
        sp_map = {k: v["voice"] for k, v in dlg["speakers"].items()}
        paths = ["audio/" + practice_lib.fname(sp_map[tr["sp"]], tr["say"]) for tr in dlg["turns"]]
        make_pack(f"dlg-{dlg['id']}.mp3", paths)
        turns_b, turns_o = [], []
        for tr in dlg["turns"]:
            v = sp_map[tr["sp"]]
            rel = "audio/" + practice_lib.fname(v, tr["say"])
            turns_b.append(settle({**tr, "vo": v, "a": ref_of.get(rel, "")}, rel))
            turns_o.append(settle({**tr, "vo": v, "a": rel if (ROOT / rel).exists() else ""}, rel))
        dlg_out.append({**dlg, "turns": turns_b})
        dlg_off.append({**dlg, "turns": turns_o})

    # 7. IELTS 30s prediction pack (ip-all.mp3)
    ip_paths = ["audio/" + practice_lib.fname(c["voice"], c["script"]) for c in idata["cards"]]
    make_pack("ip-all.mp3", ip_paths)
    ip_out, ip_off = [], []
    for c in idata["cards"]:
        rel = "audio/" + practice_lib.fname(c["voice"], c["script"])
        ip_out.append(settle({**c, "a": ref_of.get(rel, "")}, rel))
        ip_off.append(settle({**c, "a": rel if (ROOT / rel).exists() else ""}, rel))

    # Build practice.json (654 rules + 75 patterns + 200 collocations = 929)
    raw_hv_map = {}
    for pf in sorted((HERE / "practice").glob("*.json")):
        part = json.loads(pf.read_text(encoding="utf-8"))
        for cid, lst in part.items():
            for it in lst:
                t = practice_lib.strip(it["w"])
                iid = hashlib.sha1(f"{cid}|{t}".encode("utf-8")).hexdigest()[:8]
                if it.get("hv"):
                    raw_hv_map[iid] = it["hv"]

    rows, rows_off, missing, counts = [], [], 0, {}
    exists = lambda p: bool(p) and (ROOT / p).exists()
    for it in items:
        row = {
            "id": it["id"], "c": it["c"], "f": it["f"], "w": it["w"], "t": it["t"],
            "h": it["h"], "v": it["v"], "a": ref_of.get(it["pa"], ""), "vo": it["voice"],
        }
        if it["id"] in raw_hv_map:
            row["hv"] = raw_hv_map[it["id"]]
        row["h0"] = it["h0"]
        settle(row, it["pa"])
        if not row["a"]:
            missing += 1
        if it["pu"] and it["pu"] in ref_of:
            row["u"] = ref_of[it["pu"]]
        if it["alt"]:
            row["alt"] = it["alt"]
        if it["me"]:
            row["me"] = 1
        if it["p"]:
            row["p"] = 1
        rows.append(row)
        rows_off.append({
            **row,
            "a": it["pa"] if exists(it["pa"]) else "",
            **({"u": it["pu"]} if exists(it["pu"]) else {}),
        })
        counts[it["c"]] = counts.get(it["c"], 0) + 1

    all_practice = rows + pf_practice_rows + col_practice_rows
    all_practice_off = rows_off + pf_practice_off + col_practice_off
    for c in data["cards"]:
        c["np"] = counts.get(c["id"], 0)

    extras = {
        "patterns": pf_out,
        "weak_pairs": wp_out,
        "col_groups": cdata["groups"],
        "collocations": col_out,
        "dialogues": dlg_out,
        "ielts": ip_out,
    }
    extras_off = {
        "patterns": pf_off,
        "weak_pairs": wp_off,
        "col_groups": cdata["groups"],
        "collocations": col_off,
        "dialogues": dlg_off,
        "ielts": ip_off,
    }

    line = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    (ROOT / "practice.json").write_text("[\n" + ",\n".join(line(r) for r in all_practice) + "\n]\n", encoding="utf-8", newline="\n")
    (ROOT / "extras.json").write_text(json.dumps(extras, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")

    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tpl = (HERE / "template.html").read_text(encoding="utf-8")
    html = tpl.replace("__DATA__", js(data)).replace("__AUD__", js(aud)).replace("__EXTRAS__", "null")
    (ROOT / "index.html").write_text(html, encoding="utf-8", newline="\n")

    # Offline double-click copy (mo-tren-may.html)
    off = json.loads(json.dumps(data))
    for e in off["echo"]:
        e["a"] = next(("audio/" + practice_lib.fname(x["voice"], x["say"]) for x in echo if x["id"] == e["id"]), "")
    off["practice"] = all_practice_off
    aud_off: dict[str, dict[str, str]] = {}
    for c in data["cards"]:
        for v, s in card_keys(c):
            p = "audio/" + practice_lib.fname(v, s)
            if exists(p):
                aud_off.setdefault(v, {})[s] = p
    off_html = tpl.replace("__DATA__", js(off)).replace("__AUD__", js(aud_off)).replace("__EXTRAS__", js(extras_off))
    (ROOT / "mo-tren-may.html").write_text(off_html, encoding="utf-8", newline="\n")

    packs = sorted(p.name for p in PACKS.iterdir())
    build_hash = hashlib.sha1((html + str(len(packs))).encode("utf-8")).hexdigest()[:8]
    write_pwa_assets(build_hash, [pack_url.get(n, n) for n in packs])
    changed = [u for u in pack_url.values() if "?v=" in u]
    if changed:
        print("packs with new bytes (phones fetch them again):", ", ".join(changed))

    miss_pf = sum(1 for f in pf_out for x in f["items"] if not x["a"])
    miss_col = sum(1 for x in col_out if not x["a"])
    miss_dlg = sum(1 for d in dlg_out for x in d["turns"] if not x["a"])
    miss_ip = sum(1 for x in ip_out if not x["a"])
    ts_ready = sum(1 for x in col_out if x.get("pp") and x.get("ts"))
    print(f"build {build_hash}: index.html {len(html)//1024} KB · extras.json {(ROOT/'extras.json').stat().st_size//1024} KB · mo-tren-may.html {len(off_html.encode('utf-8'))//1024} KB")
    print(f"practice.json: {len(all_practice)} sentences (654 rules + {len(pf_practice_rows)} pf + {len(col_practice_rows)} col); missing rules audio: {missing}")
    print(f"missing new audio: pf={miss_pf}, col={miss_col}, dlg={miss_dlg}, ip={miss_ip}; pause-predict timestamps ready: {ts_ready}/60")
    print(f"packs: {len(packs)} files, {sum((PACKS/n).stat().st_size for n in packs)//1024} KB")


if __name__ == "__main__":
    main()
