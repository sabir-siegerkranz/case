# -*- coding: utf-8 -*-
"""Builds the multi-tour guide.

  tours/<tour>/tour.json        structure: stops, hints, story groups, leg order (no language)
  tours/<tour>/route.json       legs as lists of [lat, lng]
  tours/<tour>/text/<lang>.json titles and narration text keyed by recording id
  audio/<lang>/<tour>/<id>.m4a  narration audio (not in git)

Output in $OUT (default build/site):
  $PAGE (default berlin-walk-test.html)   tour picker + player, no tour content inside
  berlin-walk-tours/<tour>.<lang>.js      data of one tour in one language, loaded after the tour is chosen
  <deployAudio>/<id>.m4a                  audio, by default berlin-walk-audio/<tour>/<lang>/

Env: OUT, PAGE, LEAFLET (path to leaflet/dist), TOURS (comma-separated ids; default all), AUDIO (root of audio/).
"""
import sys, json, subprocess, os, math, hashlib, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT", os.path.join(HERE, "build", "site"))
PAGE = os.environ.get("PAGE", "berlin-walk-test.html")
LEAFLET = os.environ.get("LEAFLET", os.path.join(HERE, "node_modules/leaflet/dist"))
AUDIO = os.environ.get("AUDIO", os.path.join(HERE, "audio"))
TOURS_DIR = os.path.join(HERE, "tours")
K = 111320


def load(*p):
    return json.load(open(os.path.join(*p), encoding="utf-8"))


def seg(a, b):
    return math.hypot((a[0] - b[0]) * K, (a[1] - b[1]) * K * math.cos(math.radians(52.51)))


def duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(out.decode().strip())


def build_tour(tid, lang):
    """Returns (data, audio_files) where audio_files maps recording id -> source path."""
    tour = load(TOURS_DIR, tid, "tour.json"); legs = load(TOURS_DIR, tid, "route.json")
    text = load(TOURS_DIR, tid, "text", lang + ".json"); rec = text["rec"]
    adir = os.path.join(AUDIO, lang, tid)
    files = {}

    def dur(i):
        files[i] = os.path.join(adir, i + ".m4a")
        return duration(files[i])

    def point(leg, at):
        g = legs[leg]
        if at < 0: at = max(0, sum(seg(a, b) for a, b in zip(g, g[1:])) + at)
        for a, b in zip(g, g[1:]):
            s = seg(a, b)
            if at <= s:
                t = at / s if s else 0
                return [round(a[0] + (b[0] - a[0]) * t, 5), round(a[1] + (b[1] - a[1]) * t, 5)]
            at -= s
        return g[-1]

    # pictures shown while a recording plays: "slides" in the text file, each tied to a phrase of the narration
    img_dir = os.path.join(TOURS_DIR, tid, "images"); pics = {}
    credits = {m["file"]: m for m in (load(img_dir, "manifest.json") if os.path.exists(os.path.join(img_dir, "manifest.json")) else [])}

    def slides(rid, d):
        out = []; body = rec[rid]["text"]
        marks_path = os.path.join(adir, rid + ".marks.json")
        marks = json.load(open(marks_path, encoding="utf-8")) if os.path.exists(marks_path) else None
        for s in rec[rid].get("slides", []):
            pos = body.find(s["at"]); assert pos >= 0, "slide phrase not in text of %s: %s" % (rid, s["at"])
            t = None
            if marks:      # start of the sentence that contains the phrase, as measured at synthesis
                for start, sent in marks:
                    if s["at"][:25] in sent: t = start; break
            if t is None: t = d * pos / max(1, len(body))      # fallback: position in the text
            if not s.get("img"):      # a slide without a picture takes the picture away
                out.append({"t": round(max(0, t - 0.4), 1), "hide": True}); continue
            src = os.path.join(img_dir, s["img"]); raw = open(src, "rb").read()
            pics[s["img"]] = src; m = credits.get(s["img"], {})
            out.append({"t": round(max(0, t - 0.4), 1), "src": "berlin-walk-img/%s/%s?v=%s" % (tid, s["img"], hashlib.sha1(raw).hexdigest()[:8]),
                        "cap": s.get("caption", ""), "credit": m.get("credit", "")})
        return sorted(out, key=lambda x: x["t"])

    iid = tour["intro"]
    intro = {"id": iid, "title": rec[iid]["title"], "dur": dur(iid)}
    stops = []
    for s in tour["stops"]:
        st = text["stops"][str(s["n"])]
        chs = [{"id": c["id"], "title": rec[c["id"]]["title"], "lat": c["lat"], "lng": c["lng"], "dur": dur(c["id"])} for c in s["chapters"]]
        for c in chs:
            sl = slides(c["id"], c["dur"])
            if sl: c["slides"] = sl
        stops.append({"n": s["n"], "title": st["title"], "sub": st.get("sub", ""), "lat": s["lat"], "lng": s["lng"],
                      "walk": st.get("walk", ""), "chapters": chs, "short": st["short"]})
    byid = {c["id"]: (st, c) for st in stops for c in st["chapters"]}
    # a stop chapter starts where its leg ends
    for cid, leg in tour["arrive"].items():
        byid[cid][1]["lat"], byid[cid][1]["lng"] = legs[leg][-1]
    order = tour["order"]; hints = tour["hints"]
    for wid in order:
        if wid not in hints: continue
        m = hints[wid]; prev = order[order.index(wid) - 1]; st, _ = byid[prev]
        la, lo = point(m["leg"], m["at"])
        c = {"id": wid, "title": rec[wid]["title"], "lat": la, "lng": lo, "radius": m["radius"], "walk": True,
             "depart": m["depart"], "hint": rec[wid].get("hint", ""), "dur": dur(wid)}
        sl = slides(wid, c["dur"])
        if sl: c["slides"] = sl
        st["chapters"].insert([x["id"] for x in st["chapters"]].index(prev) + 1, c); byid[wid] = (st, c)
    assert [c["id"] for st in stops for c in st["chapters"]] == order, "order does not match stops + hints"
    for cid, (st, c) in byid.items():
        leg = hints[cid]["leg"] if cid in hints else tour["arrive"].get(cid)
        if leg: c["leg"] = leg
    # stories in transit: not in the chapter list, played in the silences on their leg
    road = {}
    for leg, ids in tour["stories"].items():
        assert leg in legs, leg
        road[leg] = [{"id": i, "title": rec[i]["title"], "dur": dur(i)} for i in ids]
    leg_order = tour["legOrder"]
    guided = [p for leg in leg_order for p in legs[leg]]
    # position of each chapter on the path: metres from the start (the page computes the same from the same points)
    cum = [0.0]
    for a, b in zip(guided, guided[1:]): cum.append(cum[-1] + seg(a, b))
    start = {}; i = 0
    for leg in leg_order: start[leg] = (i, len(legs[leg])); i += len(legs[leg])

    def end(leg): i, n = start[leg]; return cum[i + n - 1]

    def at(leg, a):
        i, n = start[leg]; L = cum[i + n - 1] - cum[i]
        return cum[i] + (a if a >= 0 else max(0, L + a))

    first = order[0]
    for cid, (st, c) in byid.items():
        if cid in hints: c["s"] = round(at(hints[cid]["leg"], hints[cid]["at"]), 1)
        elif cid in tour["arrive"]: c["s"] = round(end(tour["arrive"][cid]), 1)
        elif cid == first: c["s"] = 0
    t = text["tour"]
    data = {"intro": intro, "stops": stops, "route": guided, "homeRoute": [],
            "legs": {l: [round(cum[start[l][0]], 1), round(end(l), 1)] for l in leg_order},
            "start": {"lat": guided[0][0], "lng": guided[0][1]}, "guided": guided, "stories": road,
            "finish": {"title": t["finishTitle"], "sub": t["finishSub"], "lat": guided[-1][0], "lng": guided[-1][1],
                       "name": t["finishName"], "badge": tour.get("finish", {}).get("badge", "🏁")},
            "title": t["title"], "km": round(cum[-1] / 1000, 1), "credit": t.get("credit", ""),
            "heardKey": tour.get("heardKey", "berlin-walk-heard:" + tid), "introAtStart": bool(tour.get("introAtStart"))}
    total = intro["dur"] + sum(c["dur"] for s in stops for c in s["chapters"]) + sum(x["dur"] for v in road.values() for x in v)
    card = {"id": tid, "lang": lang, "title": t["title"], "theme": t.get("theme", ""), "start": t.get("start", ""), "end": t.get("end", ""),
            "min": int(round(total / 60)), "km": data["km"], "stops": len(stops), "lat": guided[0][0], "lng": guided[0][1]}
    deploy = tour.get("deployAudio", {}).get(lang, "berlin-walk-audio/%s/%s" % (tid, lang))
    return data, files, card, deploy, pics


def copy_if_changed(src, dst):
    if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src) and open(dst, "rb").read() == open(src, "rb").read(): return
    shutil.copyfile(src, dst)


def main():
    want = [x for x in os.environ.get("TOURS", "").split(",") if x]
    ids = want or sorted(d for d in os.listdir(TOURS_DIR) if os.path.exists(os.path.join(TOURS_DIR, d, "tour.json")))
    os.makedirs(os.path.join(OUT, "berlin-walk-tours"), exist_ok=True)
    cards = []
    for tid in ids:
        tour = load(TOURS_DIR, tid, "tour.json")
        for lang in tour["langs"]:
            data, files, card, deploy, pics = build_tour(tid, lang)
            if pics:
                os.makedirs(os.path.join(OUT, "berlin-walk-img", tid), exist_ok=True)
                for name, src in pics.items(): copy_if_changed(src, os.path.join(OUT, "berlin-walk-img", tid, name))
            os.makedirs(os.path.join(OUT, deploy), exist_ok=True)
            audio = {}
            for rid, src in files.items():
                raw = open(src, "rb").read()
                copy_if_changed(src, os.path.join(OUT, deploy, rid + ".m4a"))
                audio[rid] = "%s/%s.m4a?v=%s" % (deploy, rid, hashlib.sha1(raw).hexdigest()[:8])
            js = "window.BW_TOUR=" + json.dumps({"id": tid, "lang": lang, "audio": audio, "data": data}, ensure_ascii=False) + ";\n"
            name = "berlin-walk-tours/%s.%s.js" % (tid, lang)
            open(os.path.join(OUT, name), "w", encoding="utf-8").write(js)
            card["file"] = name + "?v=" + hashlib.sha1(js.encode()).hexdigest()[:8]
            card["order"] = tour.get("pickerOrder", 100)
            cards.append(card)
            print("%-16s %s  %3d recordings  %3d min  %.1f km  -> %s" % (tid, lang, len(files), card["min"], card["km"], deploy))
    cards.sort(key=lambda c: (c["order"], c["id"], c["lang"]))
    t = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    t = t.replace("__LEAFLET_CSS__", open(LEAFLET + "/leaflet.css", encoding="utf-8").read())
    t = t.replace("__LEAFLET_JS__", open(LEAFLET + "/leaflet.js", encoding="utf-8").read().replace("</script", "<\\/script"))
    t = t.replace("__TOURS__", json.dumps(cards, ensure_ascii=False).replace("</", "<\\/"))
    open(os.path.join(OUT, PAGE), "w", encoding="utf-8").write(t)
    print("page %s  %.2f MB  tours: %d" % (PAGE, len(t.encode()) / 1e6, len(cards)))


if __name__ == "__main__":
    main()
