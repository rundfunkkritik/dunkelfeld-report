#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
seo_normalisieren.py — bringt alle Seiten auf einen einheitlichen SEO-Stand.

Aufruf (aus dem Repo-Verzeichnis):
    python3 scripts/seo_normalisieren.py --trocken     # nur melden, nichts schreiben
    python3 scripts/seo_normalisieren.py               # ausfuehren

Das Skript ist idempotent: ein zweiter Lauf aendert nichts mehr.
Nur der <head> wird angefasst, der Seiteninhalt bleibt unveraendert.

Pro indexierbarer Seite (ohne noindex):
  1. viewport-Meta ergaenzen (Mobile-First-Indexierung)
  2. canonical ergaenzen bzw. falsches Ziel auf die eigene Adresse setzen
  3. Meta-Description: fehlende aus dem Einleitungsabsatz bauen, kaputte
     (durch ein unmaskiertes " abgeschnittene) reparieren, zu lange kuerzen
  4. Titel: Marken-Suffix entfernen, wenn der Titel laenger als 60 Zeichen ist
  5. Open-Graph- und Twitter-Tags ergaenzen, wo sie fehlen
  6. JSON-LD (Article) ergaenzen, wo es fehlt; Startseite: WebSite + Organization
Danach: sitemap.xml bereinigen (keine noindex-Seiten, keine toten Dateien,
fehlende indexierbare Seiten ergaenzen).
"""
import os, re, sys, json, html, datetime

BASE = "https://dunkelfeld.report"
OG_IMAGE = BASE + "/og-image.png"
TITLE_MAX = 60
DESC_MAX = 160
DESC_ZIEL = 155
SKIP_PREFIX = ("_",)
HILFSSEITEN = {"themen_preview.html", "index_170626.html", "nav-hamburger-snippet.html",
               "suche-share-snippet.html", "index-dunkelfeld-info.html"}
HEUTE = datetime.date.today().isoformat()

RE_TITLE = re.compile(r'<title>(.*?)</title>', re.I | re.S)
RE_CHARSET = re.compile(r'<meta\s+charset=[^>]*>', re.I)
RE_H1 = re.compile(r'<h1[^>]*>(.*?)</h1>', re.I | re.S)


def tag(head, name, attr, val):
    """Erstes <name ...>-Tag, dessen Attribut attr den Wert val hat (Attribut-Reihenfolge egal)."""
    for m in re.finditer(r'<%s\b[^>]*>' % name, head, re.I):
        if re.search(r'\b%s\s*=\s*["\']%s["\']' % (attr, re.escape(val)), m.group(0), re.I):
            return m
    return None


def wert(t, attr):
    """Attributwert; ein unmaskiertes " im Text ist erlaubt (Ende = Anfuehrungszeichen vor naechstem Attribut oder >)."""
    m = re.search(r'\b%s\s*=\s*(["\'])(.*?)\1(?=\s+[\w:-]+\s*=|\s*/?>)' % attr, t, re.S | re.I)
    return m.group(2) if m else ""


def lies(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def schreibe(p, s):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)


def text(h):
    h = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", h, flags=re.I)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def kuerzen(t, limit=DESC_ZIEL):
    t = t.strip().rstrip("…").strip()
    if len(t) <= limit:
        return t
    cut = t[:limit]
    # bevorzugt am Satzende schneiden
    m = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    if m >= 80:
        return cut[:m + 1]
    sp = cut.rfind(" ")
    cut = cut[:sp] if sp > 60 else cut
    return cut.rstrip(" ,;:–—-(") + "…"


def beschreibung_aus_inhalt(rest):
    for pat in (r'<p[^>]*class="[^"]*(?:subtitle|deck|lead|untertitel)[^"]*"[^>]*>(.*?)</p>',
                r'<div[^>]*class="[^"]*(?:subtitle|deck|lead)[^"]*"[^>]*>(.*?)</div>'):
        for m in re.finditer(pat, rest, re.I | re.S):
            t = text(m.group(1))
            if len(t) >= 60:
                return t
    for m in re.finditer(r"<p[^>]*>(.*?)</p>", rest, re.I | re.S):
        t = text(m.group(1))
        if len(t) >= 100:
            return t
    return ""


def sitemap_lastmods():
    lm = {}
    if os.path.exists("sitemap.xml"):
        for m in re.finditer(r"<loc>([^<]+)</loc>(?:<lastmod>([^<]+)</lastmod>)?", lies("sitemap.xml")):
            lm[m.group(1).replace(BASE + "/", "")] = m.group(2)
    return lm


def doppelte_descriptions():
    """Descriptions, die auf mehreren indexierbaren Seiten identisch vorkommen (Kopierfehler)."""
    z = {}
    for fn in os.listdir("."):
        if not fn.endswith(".html") or fn.startswith(SKIP_PREFIX):
            continue
        h = lies(fn)
        h = h[:re.search(r"</head>", h, re.I).start()] if re.search(r"</head>", h, re.I) else h
        mr = tag(h, "meta", "name", "robots")
        if mr and "noindex" in wert(mr.group(0), "content").lower():
            continue
        md = tag(h, "meta", "name", "description")
        if md:
            z.setdefault(html.unescape(wert(md.group(0), "content")).strip(), set()).add(fn)
    return {d for d, f in z.items() if len(f) > 1}


def verarbeite(fn, lastmods, dry, doppelt=frozenset()):
    s = lies(fn)
    pos = re.search(r"</head>", s, re.I)
    if not pos:
        return None, ["kein </head>"], {}
    head, rest = s[:pos.start()], s[pos.start():]
    nl = "\r\n" if "\r\n" in head else "\n"
    mr = tag(head, "meta", "name", "robots")
    info = {"noindex": bool(mr and "noindex" in wert(mr.group(0), "content").lower())}
    if info["noindex"]:
        return None, [], info
    url = BASE + "/" if fn == "index.html" else f"{BASE}/{fn}"
    log = []
    neu = []  # Zeilen, die vor </head> kommen

    # --- Titel
    mt = RE_TITLE.search(head)
    titel_raw = mt.group(1).strip() if mt else ""
    titel = html.unescape(titel_raw)
    if len(titel) > TITLE_MAX:
        kurz = re.sub(r"\s*[|—–\-]\s*dunkelfeld\.report\s*$", "", titel, flags=re.I)
        if kurz != titel and len(kurz) >= 20:
            head = head.replace(mt.group(0), f"<title>{esc(kurz)}</title>", 1)
            log.append(f"Titel gekuerzt {len(titel)}->{len(kurz)}")
            titel = kurz
    info["titel"] = titel

    # --- Description
    md = tag(head, "meta", "name", "description")
    roh = wert(md.group(0), "content") if md else ""
    desc = html.unescape(roh).strip()
    desc_neu = desc
    if not desc or desc in doppelt:
        desc_neu = kuerzen(beschreibung_aus_inhalt(rest)) or desc
        if desc_neu and desc_neu != desc:
            log.append("Description ergaenzt" if not desc else "Description (Kopierfehler) neu gebaut")
    elif len(desc) > DESC_MAX:
        desc_neu = kuerzen(desc)
        log.append(f"Description gekuerzt {len(desc)}->{len(desc_neu)}")
    if md:
        kaputt = '"' in roh
        if desc_neu != desc or kaputt:
            head = head.replace(md.group(0), f'<meta name="description" content="{esc(desc_neu)}">', 1)
            if kaputt and desc_neu == desc:
                log.append("Description-Anfuehrungszeichen repariert")
    elif desc_neu:
        neu.append(f'<meta name="description" content="{esc(desc_neu)}">')
    if not desc_neu:
        info["ohne_description"] = True
    if desc_neu != desc:
        mo = tag(head, "meta", "property", "og:description")
        if mo and html.unescape(wert(mo.group(0), "content")).strip() in (desc, ""):
            head = head.replace(mo.group(0), f'<meta property="og:description" content="{esc(desc_neu)}">', 1)
    desc = desc_neu

    # --- viewport
    if not tag(head, "meta", "name", "viewport"):
        vp_tag = '<meta name="viewport" content="width=device-width, initial-scale=1">'
        mc = RE_CHARSET.search(head)
        if mc:
            head = head[:mc.end()] + nl + vp_tag + head[mc.end():]
        else:
            head = re.sub(r"(<head[^>]*>)", r"\1" + nl + vp_tag, head, count=1, flags=re.I)
        log.append("viewport ergaenzt")

    # --- canonical
    mc = None
    for m in re.finditer(r'<link\b[^>]*>', head, re.I):
        if re.search(r'\brel\s*=\s*["\']canonical["\']', m.group(0), re.I):
            mc = m
            break
    if not mc:
        neu.append(f'<link rel="canonical" href="{url}">')
        log.append("canonical ergaenzt")
    else:
        ziel = wert(mc.group(0), "href")
        if ziel.rstrip("/") != url.rstrip("/"):
            head = head.replace(mc.group(0), f'<link rel="canonical" href="{url}">', 1)
            log.append(f"canonical korrigiert ({ziel} -> {url})")

    # --- Open Graph / Twitter
    ist_start = fn == "index.html"
    og = [("og:type", "website" if ist_start else "article"), ("og:title", titel or fn),
          ("og:url", url), ("og:description", desc),
          ("og:image", OG_IMAGE), ("og:image:width", "1200"), ("og:image:height", "630")]
    fehlt = []
    for k, v in og:
        if not v:
            continue
        if not tag(head, "meta", "property", k):
            neu.append(f'<meta property="{k}" content="{esc(v)}">')
            fehlt.append(k)
    if not tag(head, "meta", "name", "twitter:card"):
        neu.append('<meta name="twitter:card" content="summary_large_image">')
        fehlt.append("twitter:card")
    if fehlt:
        log.append("OG/Twitter ergaenzt: " + ", ".join(fehlt))
    mu = tag(head, "meta", "property", "og:url")
    if mu and wert(mu.group(0), "content").rstrip("/") != url.rstrip("/"):
        head = head.replace(mu.group(0), f'<meta property="og:url" content="{url}">', 1)
        log.append("og:url korrigiert")
    mo = tag(head, "meta", "property", "og:type")
    if ist_start and mo and wert(mo.group(0), "content") == "article":
        head = head.replace(mo.group(0), '<meta property="og:type" content="website">', 1)
        log.append("og:type -> website")

    # --- JSON-LD
    for ld in list(re.finditer(r'<script type="application/ld\+json">(.*?)</script>\s*', head + rest, re.S)):
        try:
            j = json.loads(ld.group(1))
        except ValueError:
            continue
        u = j.get("url") if isinstance(j, dict) else None
        if u and u.rstrip("/") != url.rstrip("/") and ld.group(0) in head:
            head = head.replace(ld.group(0), "", 1)
            s = head + rest
            log.append("falsches JSON-LD entfernt")
    if "application/ld+json" not in head + rest:
        if ist_start:
            data = {"@context": "https://schema.org", "@graph": [
                {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": "dunkelfeld.report",
                 "description": desc or "Investigative Dokumentationsplattform", "inLanguage": "de",
                 "publisher": {"@id": BASE + "/#org"}},
                {"@type": "Organization", "@id": BASE + "/#org", "name": "dunkelfeld.report", "url": BASE + "/",
                 "logo": OG_IMAGE}]}
        else:
            mh = RE_H1.search(rest)
            kopf = text(mh.group(1)) if mh else titel
            typ = "CollectionPage" if fn == "themen.html" else "Article"
            data = {"@context": "https://schema.org", "@type": typ, "headline": kopf[:110],
                    "description": desc, "inLanguage": "de", "url": url, "mainEntityOfPage": url,
                    "image": OG_IMAGE,
                    "publisher": {"@type": "Organization", "name": "dunkelfeld.report", "url": BASE}}
            if typ == "Article" and lastmods.get(fn):
                data["dateModified"] = lastmods[fn]
            if not desc:
                data.pop("description")
        neu.append('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>")
        log.append("JSON-LD ergaenzt")

    if neu:
        if not head.endswith(("\n", "\r")):
            head += nl
        head += nl.join(neu) + nl
    out = head + rest
    if out != s and not dry:
        schreibe(fn, out)
    return (out != s), log, info


def sitemap_bereinigen(noindex, indexierbar, dry):
    s = lies("sitemap.xml")
    nl = "\r\n" if "\r\n" in s else "\n"
    zeilen = s.split(nl)
    behalten, entfernt, gesehen = [], [], set()
    for z in zeilen:
        m = re.search(r"<loc>([^<]+)</loc>", z)
        if not m:
            behalten.append(z)
            continue
        fn = m.group(1).replace(BASE + "/", "") or "index.html"
        gesehen.add(fn)
        if fn.endswith(".html") and (not os.path.exists(fn) or fn in noindex):
            entfernt.append(fn)
            continue
        if fn == "":
            fn = "index.html"
        behalten.append(z)
    # Startseite: lastmod ergaenzen
    for i, z in enumerate(behalten):
        if z.strip().startswith(f"<url><loc>{BASE}/</loc>") and "<lastmod>" not in z:
            behalten[i] = z.replace(f"<loc>{BASE}/</loc>", f"<loc>{BASE}/</loc><lastmod>{HEUTE}</lastmod>")
    neu = []
    for fn in sorted(indexierbar):
        if fn not in gesehen and fn != "index.html":
            neu.append(f"  <url><loc>{BASE}/{fn}</loc><lastmod>{HEUTE}</lastmod>"
                       f"<changefreq>monthly</changefreq><priority>0.7</priority></url>")
    ende = next(i for i in range(len(behalten) - 1, -1, -1) if "</urlset>" in behalten[i])
    behalten[ende:ende] = neu
    if not dry and (entfernt or neu or behalten != zeilen):
        schreibe("sitemap.xml", nl.join(behalten))
    return entfernt, neu


def main():
    dry = "--trocken" in sys.argv
    if not os.path.exists("CNAME") or "dunkelfeld.report" not in lies("CNAME"):
        sys.exit("Bitte aus dem Repo-Verzeichnis von dunkelfeld.report aufrufen.")
    lastmods = sitemap_lastmods()
    doppelt = doppelte_descriptions()
    dateien = sorted(f for f in os.listdir(".") if f.endswith(".html") and not f.startswith(SKIP_PREFIX))
    geaendert, noindex, indexierbar, ohne_desc, lange_titel = 0, set(), [], [], []
    zaehler = {}
    for fn in dateien:
        ch, log, info = verarbeite(fn, lastmods, dry, doppelt)
        if info.get("noindex"):
            noindex.add(fn)
            continue
        if ch is None:
            print(f"! {fn}: {'; '.join(log)}")
            continue
        indexierbar.append(fn)
        if ch:
            geaendert += 1
        for l in log:
            k = "OG/Twitter ergaenzt" if l.startswith("OG/Twitter") else re.sub(r"[\d>\-\(\)].*", "", l).strip(" :")
            zaehler[k] = zaehler.get(k, 0) + 1
        if info.get("ohne_description"):
            ohne_desc.append(fn)
        if len(info.get("titel", "")) > 70:
            lange_titel.append((fn, len(info["titel"]), info["titel"]))
        if log and "--verbose" in sys.argv:
            print(f"{fn}: " + "; ".join(log))
    # Seiten, die nicht in die Sitemap duerfen: noindex + Hilfsseiten
    entfernt, neu = sitemap_bereinigen(noindex | HILFSSEITEN, [f for f in indexierbar if f not in HILFSSEITEN], dry)
    print(("TROCKENLAUF — " if dry else "") + f"{geaendert} Seiten geaendert, {len(noindex)} noindex-Seiten uebersprungen")
    for k, v in sorted(zaehler.items(), key=lambda x: -x[1]):
        print(f"  {v:4d}  {k}")
    print(f"Sitemap: {len(entfernt)} Eintraege entfernt: {', '.join(entfernt)}")
    print(f"Sitemap: {len(neu)} Eintraege ergaenzt")
    for l in neu:
        print("   +", re.search(r"<loc>([^<]+)", l).group(1))
    print(f"Ohne Description (kein Text gefunden): {len(ohne_desc)} {ohne_desc[:10]}")
    print(f"Titel > 70 Zeichen (manuell kuerzen): {len(lange_titel)}")
    if "--titel-liste" in sys.argv:
        for fn, n, t in sorted(lange_titel, key=lambda x: -x[1]):
            print(f"   {n:3d}  {fn}: {t}")


if __name__ == "__main__":
    main()
