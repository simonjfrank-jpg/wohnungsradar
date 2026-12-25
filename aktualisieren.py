"""Baut angebote.json neu: python3 -I aktualisieren.py <listings-export.txt> [fotos-neu.json]
Export: ein JSON-Objekt pro Zeile mit id und data. fotos-neu.json: {"<id>": ["https://...", ...]} oder {"<id>": {"fotos": [...], "hinweis": "..."}}.
Vorhandene Fotos bleiben erhalten, neue Angaben ersetzen sie."""
import json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo
ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "angebote.json")
FELDER = ["titel","viertel","kind","zimmer","qm","preis","balkon","balkonText","makler","url","status","gefunden","erstbestand","hinweis"]
LAGE = ["lat","lng"]  # für die Karte, nur wenn im Exposé genannt
alt = {a["id"]: a for a in json.load(open(ziel))["angebote"]}
neu = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}
out = []
for z in open(sys.argv[1]):
    if not z.strip(): continue
    d = json.loads(z)
    if d["data"].get("status") == "weg": continue
    a = {"id": d["id"], **{k: d["data"].get(k) for k in FELDER}, **{k: d["data"][k] for k in LAGE if d["data"].get(k) is not None}}
    v = alt.get(d["id"], {}); n = neu.get(d["id"])
    a["fotos"], h = v.get("fotos", []), v.get("fotoHinweis")
    if isinstance(n, dict): a["fotos"], h = n["fotos"], n.get("hinweis")
    elif n: a["fotos"], h = n, None
    a["fotos"] = [u for u in a["fotos"] if u.startswith("https://")][:10]
    if h: a["fotoHinweis"] = h
    out.append(a)
if len(out) < len(alt) * 0.7: sys.exit(f"Abbruch: nur {len(out)} statt {len(alt)} Angebote, Export unvollständig?")
out.sort(key=lambda a: a["id"])
json.dump({"stand": datetime.now(ZoneInfo("Europe/Berlin")).isoformat(timespec="seconds"), "angebote": out}, open(ziel, "w"), ensure_ascii=False, indent=1)
print(len(out), "Angebote,", sum(bool(a["fotos"]) for a in out), "mit Fotos. Ohne:", [a["id"] for a in out if not a["fotos"]])
