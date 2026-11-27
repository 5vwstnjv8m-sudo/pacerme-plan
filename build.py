#!/usr/bin/env python3
"""Fabrique plan.json (format lu par l'app PACERME) à partir du plan et des courses du tableau de bord.
Usage : python3 build.py <plan_dashboard.json> <courses_dashboard.json> ["mot du jour"]
Le numéro de version augmente de 1 à chaque changement de contenu."""
import json, sys, datetime, os
here = os.path.dirname(os.path.abspath(__file__))
sessions = json.load(open(sys.argv[1]))
races = json.load(open(sys.argv[2]))
note = sys.argv[3] if len(sys.argv) > 3 else None
coords = json.load(open(os.path.join(here, "coords.json")))
keep = {"date", "week", "kind", "title", "detail", "note"}
sessions = [{k: v for k, v in s.items() if k in keep} for s in sessions]
out_races = []
for r in races:
    r = {k: v for k, v in r.items() if k not in ("prediction", "weather")}
    ll = coords.get(r["id"])
    if ll and ll[0] is not None:
        r["lat"], r["lon"] = ll
    out_races.append(r)
path = os.path.join(here, "plan.json")
old = json.load(open(path)) if os.path.exists(path) else {}
body = {"sessions": sessions, "races": out_races}
# Séances de musculation, tenues à jour par Claude dans muscu.json (Antony dit quand il y va et quel programme).
mpath = os.path.join(here, "muscu.json")
if os.path.exists(mpath):
    body["strength"] = json.load(open(mpath))
if note: body["note"] = note
same = all(old.get(k) == v for k, v in body.items()) and old.get("note") == body.get("note")
if same:
    print("inchangé, version", old.get("version")); sys.exit(0)
body = {"version": int(old.get("version", 1)) + 1,
        "updated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), **body}
json.dump(body, open(path, "w"), ensure_ascii=False, indent=1)
print("plan.json écrit, version", body["version"])
