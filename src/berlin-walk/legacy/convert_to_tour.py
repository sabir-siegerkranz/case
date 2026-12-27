# -*- coding: utf-8 -*-
"""One-off: turned the original single-tour modules (content.py, walk_content.py, stories.py, route.json)
into tours/classic-ru/. Kept for the record; the tour folder is now the source of truth."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content import INTRO, STOPS
from walk_content import WALK, WALK_META, ORDER, ARRIVE
import stories

SHORT = {1: "Алекс", 2: "Остров музеев", 3: "Бебельплац", 4: "Жандарменмаркт", 5: "Чекпойнт Чарли", 6: "Топография террора"}
LEG_ORDER = ["alex_tower", "tower_rathaus", "rathaus_lustgarten", "lustgarten_forum", "forum_bebel", "bebel_hedwig",
             "hedwig_gendarm", "gendarm_dom", "dom_charlie", "charlie_topo", "topo_finish"]
out = os.path.join(ROOT, "tours", "classic-ru"); os.makedirs(os.path.join(out, "text"), exist_ok=True)

tour = {
    "id": "classic-ru", "langs": ["ru"],
    "heardKey": "berlin-walk-heard",            # saved "heard" marks of the original page keep loading
    "deployAudio": {"ru": "berlin-walk-audio"},  # folder next to the page where this tour's audio is published
    "intro": INTRO["id"], "legOrder": LEG_ORDER,
    "stops": [{"n": s["n"], "lat": s["lat"], "lng": s["lng"],
               "chapters": [{"id": c["id"], "lat": c["lat"], "lng": c["lng"]} for c in s["chapters"]]} for s in STOPS],
    "arrive": ARRIVE,
    "hints": {k: {"leg": m["leg"], "at": m["at"], "radius": m["radius"], "depart": m["depart"]} for k, m in WALK_META.items()},
    "order": ORDER,
    "stories": {},
    "finish": {"badge": "U2"},
}
text = {
    "tour": {"title": "Классический маршрут", "theme": "От Александерплац до Потсдамской площади: весь исторический центр за одну прогулку",
             "start": "Александерплац, Часы мира", "end": "Потсдамская площадь",
             "finishTitle": "Финиш: Potsdamer Platz", "finishSub": "Станции U2 Potsdamer Platz и U6 Kochstraße рядом",
             "finishName": "Потсдамская площадь",
             "credit": 'Озвучка: <a href="https://github.com/snakers4/silero-models" target="_blank" rel="noopener">Silero TTS</a>, голос «Айдар». Только некоммерческое использование, <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ru" target="_blank" rel="noopener">CC BY-NC-SA 4.0</a>.'},
    "stops": {str(s["n"]): {"title": s["title"], "sub": s["sub"], "short": SHORT[s["n"]], "walk": s["walk"]} for s in STOPS},
    "rec": {INTRO["id"]: {"title": INTRO["title"], "text": INTRO["text"]}},
}
for s in STOPS:
    for c in s["chapters"]:
        text["rec"][c["id"]] = {"title": c["title"], "text": c["text"]}
for k, m in WALK_META.items():
    text["rec"][k] = {"title": m["title"], "hint": m["hint"], "text": WALK[k]}
for sid, leg, title, body in stories.items():
    tour["stories"].setdefault(leg, []).append(sid)
    text["rec"][sid] = {"title": title, "text": body}

json.dump(tour, open(os.path.join(out, "tour.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(text, open(os.path.join(out, "text", "ru.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(json.load(open(os.path.join(HERE, "route.json"))), open(os.path.join(out, "route.json"), "w"))
print("recordings", len(text["rec"]), "stories", sum(map(len, tour["stories"].values())))
