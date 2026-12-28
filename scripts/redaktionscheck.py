#!/usr/bin/env python3
"""Redaktions-Sperre: Keine internen Arbeitsnotizen auf öffentlichen Seiten.

Aufruf:
    python scripts/redaktionscheck.py                 # alle Seiten
    python scripts/redaktionscheck.py datei.html ...  # nur diese Seiten
Exit-Code 1 = Fund, nicht veröffentlichen.

Fehlalarm? Den Satz im Artikel umformulieren oder das Muster unten anpassen.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MUSTER = [
    ("Bildbriefing", r"bild-?briefing|KI-Bildgenerierung"),
    ("Ghost-/Publikationsdaten", r"Ghost CMS|Publikationsdaten|hohe organische Reichweite"),
    ("SEO-Angaben im Text", r"\bSEO-(?:Titel|Beschreibung)\s*:"),
    ("Slug-Angabe", r"\bslug\s*:"),
    ("interne Verlinkungsnotiz", r"\bInterne (?:Verlinkung|Verknüpfung)\s*:"),
    ("nicht publizieren", r"nicht (?:publizieren|veröffentlichen)\s*\)|redaktionelle notiz|\bREDAKTION:"),
    ("offener Prüfauftrag", r"vor (?:der |einer )?(?:Veröffentlichung|Publikation|dem Push)\b[^.!?]{0,120}(?:(?<!ge)prüf|verifizier|gegenles|gegengelesen|abgleich|nötig)"),
    ("offener Prüfauftrag", r"→ PRÜFEN|bevor das auf RE|Nächster Schritt: "),
    ("KI-/Ich-Notiz", r"ich habe keine seriöse Quelle|mir vorliegender Hinweis|als (?:KI-)?Sprachmodell|contentReference|oaicite|citeturn"),
    ("Platzhalter", r"Lorem ipsum|\[(?:Quelle|Link|Bild|Datum) (?:einfügen|ergänzen|fehlt|folgt)[^\]]*\]"),
]
MUSTER = [(name, re.compile(m, re.I)) for name, m in MUSTER]


def text_von(roh):
    """Sichtbarer Text plus HTML-Kommentare (die stehen öffentlich im Quelltext)."""
    kommentare = " ".join(re.findall(r"<!--(.*?)-->", roh, re.S))
    t = re.sub(r"<!--.*?-->", " ", roh, flags=re.S)
    t = re.sub(r"<(script|style)\b.*?</\1\s*>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t) + " \n " + kommentare)


def funde_in(pfad):
    t = text_von(Path(pfad).read_text(encoding="utf-8", errors="replace"))
    return [(name, t[max(0, m.start() - 40):m.end() + 40].strip())
            for name, regel in MUSTER for m in regel.finditer(t)]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    dateien = [Path(a) for a in sys.argv[1:]] or sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
    fehler = 0
    for d in dateien:
        for name, stelle in funde_in(d):
            fehler += 1
            print(f"{d.name}: {name}\n    … {stelle} …")
    if fehler:
        print(f"\nSTOPP: {fehler} interne Notiz(en) gefunden. Erst entfernen, dann veröffentlichen.")
        return 1
    print(f"Redaktions-Check: {len(dateien)} Seiten sauber.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
