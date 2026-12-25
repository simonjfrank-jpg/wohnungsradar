"""Schreibt das Prüfprotokoll eines Laufs: python3 -I protokoll.py <lauf.json> <makler.json> <brokers-export.txt>
lauf.json: Liste, ein Eintrag je tatsächlich aufgerufener Quelle:
{"id":"graf","name":"Graf","url":"https://...","zeit":"2026-12-26T07:41:00+01:00","ergebnis":"gelesen|teilweise|keine Angebote|nicht lesbar|nicht erreichbar","gelesen":12 oder null,"treffer":1,"notiz":""}
gelesen = Zahl der Angebote, die auf der Seite standen, treffer = davon passend. Gibt den Quotensatz für die E-Mail aus. Zählt selbst, nichts schätzen."""
import json, os, sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
hier = os.path.dirname(os.path.abspath(__file__)); jetzt = datetime.now(ZoneInfo("Europe/Berlin"))
ERG = ["gelesen", "teilweise", "keine Angebote", "nicht lesbar", "nicht erreichbar"]
nachtrag = "--nachtrag" in sys.argv
arg = [a for a in sys.argv[1:] if not a.startswith("--")]
m = json.load(open(arg[1])); m = m if isinstance(m, list) else next(v for v in m.values() if isinstance(v, list))
s1 = {x["id"] for x in m if x["stufe"] == 1}
brokers = [json.loads(z) for z in open(arg[2]) if z.startswith("{")]
fehler, rein = [], {}
for e in json.load(open(arg[0])):
    try:
        z = datetime.fromisoformat(e["zeit"])
        if z > jetzt + timedelta(minutes=2) or (not nachtrag and z < jetzt - timedelta(hours=4)): raise ValueError("Zeit außerhalb des Laufs")
        if e["ergebnis"] not in ERG: raise ValueError("unbekanntes Ergebnis")
        if not e["url"].startswith(("https://", "http://")): raise ValueError("URL fehlt")
        if e["id"] in rein: raise ValueError("doppelt")
        rein[e["id"]] = {k: e.get(k) for k in ("id", "name", "url", "zeit", "ergebnis", "gelesen", "treffer", "notiz")} | {"stufe1": e["id"] in s1}
    except (KeyError, ValueError, TypeError) as f: fehler.append(f"{e.get('id')}: {f}")
if fehler or not rein: sys.exit("Abbruch, nichts geschrieben: " + "; ".join(fehler or ["leer"]))
E = sorted(rein.values(), key=lambda e: e["zeit"]); S = [e for e in E if e["stufe1"]]
aus = sum(e["ergebnis"] in ERG[3:] for e in S)
woche = {b["id"] for b in brokers if b["id"] in s1 and b["data"].get("geprueft") and datetime.fromisoformat(b["data"]["geprueft"]) > jetzt - timedelta(days=7)} | {e["id"] for e in S if datetime.fromisoformat(e["zeit"]) > jetzt - timedelta(days=7)}
je = {b["id"] for b in brokers if b["id"] in s1 and b["data"].get("geprueft")} | {e["id"] for e in S}
quote = ((f"Bisher {len(S)} von {len(s1)} wichtigen Maklern geprüft" if nachtrag else f"In diesem Lauf {len(S)} von {len(s1)} wichtigen Maklern geprüft") + f", davon {aus} nicht lesbar oder nicht erreichbar."
         + (f" Dazu {len(E)-len(S)} weitere Quellen." if len(E) > len(S) else "")
         + ("" if nachtrag else f" In den letzten 7 Tagen {len(woche)}, insgesamt schon {len(je)} von {len(s1)}."))
kopf = {"id": jetzt.strftime("%Y-%m-%d-%H%M"), "ende": jetzt.isoformat(timespec="seconds"), "nachtrag": nachtrag, "quote": quote, "quellen": len(E), "stufe1": len(S), "gesamt1": len(s1)}
os.makedirs(os.path.join(hier, "protokolle"), exist_ok=True)
json.dump({**kopf, "eintraege": E}, open(os.path.join(hier, "protokolle", kopf["id"] + ".json"), "w"), ensure_ascii=False, indent=1)
idx = os.path.join(hier, "protokoll.json"); alt = json.load(open(idx))["laeufe"] if os.path.exists(idx) else []
json.dump({"laeufe": [kopf] + [a for a in alt if a["id"] != kopf["id"]]}, open(idx, "w"), ensure_ascii=False, indent=1)
print(quote)
