# -*- coding: utf-8 -*-
# Baut index.html neu: dead-link fix, funktionierende Suche (-> themen.html),
# Archiv-Link, sauberer Footer. Kopf/Karten byte-treu aus der Live-Seite.

RAW = r'''<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <!-- Keine externen Ressourcen / DSGVO-konform -->
  <title>dunkelfeld.report — Fakten. Quellen. Dokumentation.</title>
  <meta name="description" content="Investigative Dokumentationsplattform. Primärquellen nebeneinander. Keine Schlussfolgerungen — der Leser zieht sie selbst.">
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      background: #09090b;
      color: #d4d4d8;
      font-family: Georgia, 'Times New Roman', serif;
      font-size: 1rem;
      line-height: 1.7;
    }

    a { color: #e8c547; text-decoration: none; }
    a:hover { text-decoration: underline; }

    /* ── HEADER ── */
    .site-header {
      border-bottom: 1px solid #27272a;
      padding: 2rem 2rem 1.5rem;
      max-width: 720px;
      margin: 0 auto;
    }
    .site-dot {
      display: inline-block;
      width: 8px; height: 8px;
      background: #e8c547;
      border-radius: 50%;
      margin-right: 8px;
      vertical-align: middle;
    }
    .site-name {
      font-family: 'Courier New', monospace;
      font-size: 0.75rem;
      letter-spacing: 0.2em;
      text-transform: uppercase;
      color: #e8c547;
    }
    .site-tagline {
      font-family: 'Courier New', monospace;
      font-size: 0.65rem;
      letter-spacing: 0.1em;
      color: #52525b;
      margin-top: 4px;
    }

    /* ── HERO ── */
    .hero {
      max-width: 720px;
      margin: 0 auto;
      padding: 3rem 2rem 2rem;
      border-bottom: 1px solid #1a1a1e;
    }
    .hero h1 {
      font-size: clamp(1.8rem, 4vw, 2.4rem);
      font-weight: bold;
      color: #f4f4f5;
      line-height: 1.25;
      margin-bottom: 1rem;
    }
    .hero p {
      color: #71717a;
      font-size: 1rem;
      line-height: 1.7;
      max-width: 560px;
    }
    .hero-stat {
      display: inline-block;
      font-family: 'Courier New', monospace;
      font-size: 0.7rem;
      letter-spacing: 0.12em;
      color: #e8c547;
      background: rgba(232,197,71,0.08);
      padding: 0.25rem 0.6rem;
      margin-right: 0.5rem;
      margin-top: 1.2rem;
    }

    /* ── MAIN ── */
    .main {
      max-width: 720px;
      margin: 0 auto;
      padding: 2rem 2rem 4rem;
    }

    .section-title {
      font-family: 'Courier New', monospace;
      font-size: 0.65rem;
      letter-spacing: 0.2em;
      text-transform: uppercase;
      color: #52525b;
      margin: 3rem 0 1.5rem;
      padding-bottom: 0.5rem;
      border-bottom: 1px solid #1a1a1e;
    }

    /* ── BLOCKS ── */
    .block { margin-bottom: 2.5rem; }
    .block-label {
      font-family: 'Courier New', monospace;
      font-size: 0.62rem;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      color: #e8c547;
      margin-bottom: 0.75rem;
      padding-left: 2px;
    }

    /* ── CARDS ── */
    .card-list { display: flex; flex-direction: column; gap: 2px; }

    .article-card {
      display: flex;
      align-items: flex-start;
      gap: 1rem;
      padding: 0.85rem 1rem;
      background: #111113;
      border: 1px solid #1a1a1e;
      color: inherit;
      text-decoration: none;
      transition: border-color 0.15s, background 0.15s;
    }
    .article-card:hover {
      border-color: #e8c547;
      background: #16161a;
      text-decoration: none;
    }
    .dossier-card { background: #0e0e14; border-color: #1a1a2e; }
    .dossier-card:hover { border-color: #e8c547; background: #12121e; }

    .card-nr {
      font-family: 'Courier New', monospace;
      font-size: 0.68rem;
      color: #e8c547;
      min-width: 44px;
      padding-top: 2px;
      flex-shrink: 0;
    }
    .dossier-nr {
      font-size: 0.6rem;
      min-width: 64px;
    }
    .card-body {
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }
    .card-title {
      color: #f4f4f5;
      font-size: 0.95rem;
      font-weight: normal;
      line-height: 1.4;
    }
    .card-desc {
      color: #52525b;
      font-size: 0.78rem;
      font-family: 'Courier New', monospace;
      line-height: 1.4;
    }
    .card-arrow {
      color: #3f3f46;
      font-size: 0.85rem;
      padding-top: 2px;
      flex-shrink: 0;
      transition: color 0.15s;
    }
    .article-card:hover .card-arrow { color: #e8c547; }

    /* ── FOOTER ── */
    .site-footer {
      max-width: 720px;
      margin: 0 auto;
      padding: 2rem 2rem 4rem;
      border-top: 1px solid #1a1a1e;
      font-family: 'Courier New', monospace;
      font-size: 0.65rem;
      color: #3f3f46;
      letter-spacing: 0.08em;
    }

    @media (max-width: 600px) {
      .site-header, .hero, .main, .site-footer { padding-left: 1rem; padding-right: 1rem; }
      .card-desc { display: none; }
    }

    /* ── SUCHE ── */
    .search-bar {
      max-width: 720px;
      margin: 0 auto;
      padding: 1.25rem 2rem;
      border-bottom: 1px solid #1a1a1e;
      display: flex;
      gap: 0;
    }
    .search-bar input {
      flex: 1;
      background: #111113;
      border: 1px solid #27272a;
      border-right: none;
      border-radius: 3px 0 0 3px;
      padding: 0.65rem 1rem;
      font-family: 'Courier New', monospace;
      font-size: 0.82rem;
      color: #d4d4d8;
      outline: none;
      letter-spacing: 0.05em;
    }
    .search-bar input::placeholder { color: #3f3f46; }
    .search-bar input:focus { border-color: #e8c547; }
    .search-bar button {
      background: #e8c547;
      color: #09090b;
      border: none;
      border-radius: 0 3px 3px 0;
      padding: 0.65rem 1.25rem;
      font-family: 'Courier New', monospace;
      font-size: 0.72rem;
      font-weight: bold;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      cursor: pointer;
    }
    .search-bar button:hover { background: #b89a2f; }
    /* Archiv-Hinweis unter der Suche */
    .archive-cta {
      max-width: 720px;
      margin: 0 auto;
      padding: 0.9rem 2rem 1.1rem;
      border-bottom: 1px solid #1a1a1e;
    }
    .archive-cta a {
      font-family: 'Courier New', monospace;
      font-size: 0.7rem;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: #e8c547;
    }
  </style>
</head>
<body>

  <header class="site-header">
    <div><span class="site-dot"></span><span class="site-name">dunkelfeld.report</span></div>
    <div class="site-tagline">Fakten · Quellen · Dokumentation — keine Schlussfolgerungen</div>
  </header>
  <div class="search-bar">
    <input type="text" id="q" placeholder="Volltext durchsuchen … (z.B. Palantir, WHO, BlackRock)" onkeydown="if(event.key==='Enter')doSearch()">
    <button onclick="doSearch()">Suchen</button>
  </div>
  <div class="archive-cta">
    <a href="themen.html">→ Alle 168 Beiträge im Themen-Archiv durchsuchen</a>
  </div>

  <section class="hero">
    <h1>Was öffentlich belegt ist —<br>aber selten nebeneinandersteht.</h1>
    <p>dunkelfeld.report dokumentiert auf Basis von Primärquellen: Gerichtsurteile, Parlamentsprotokolle,
    Behördenberichte, peer-reviewte Studien. Keine Motive, keine Spekulation.
    Der Leser zieht die Schlussfolgerungen selbst.</p>
    <div>
      <span class="hero-stat">168 Beiträge im Archiv</span>
      <span class="hero-stat">Stand: Juli 2026</span>
    </div>
  </section>

  <main class="main">

    <div class="section-title">● Artikel — Analyse &amp; Dokumentation</div>

    <div class="block">
      <div class="block-label">Geldsystem & Wirtschaftsmacht</div>
      <div class="card-list">
      <a href="artikel-007-geld-herrschaftsinstrument.html" class="article-card">
        <span class="card-nr">#007</span>
        <span class="card-body">
          <span class="card-title">Geld als Herrschaftsinstrument</span>
          <span class="card-desc">Wie das globale Schuldensystem funktioniert — und wer davon profitiert</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-009-great-taking-wem-gehoert-depot.html" class="article-card">
        <span class="card-nr">#009</span>
        <span class="card-body">
          <span class="card-title">Wem gehört dein Depot?</span>
          <span class="card-desc">The Great Taking, Derivate-Blase und Repo-Markt: Drei Mechanismen, die zusammen ein System ergeben</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-010-reich-zu-bund.html" class="article-card">
        <span class="card-nr">#010</span>
        <span class="card-body">
          <span class="card-title">Reich zu Bund</span>
          <span class="card-desc">Was 1949 wirklich neu begann — und was nicht</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      </div>
    </div>

    <div class="block">
      <div class="block-label">Medien & Narrative</div>
      <div class="card-list">
      <a href="artikel-011-divide-et-impera.html" class="article-card">
        <span class="card-nr">#011</span>
        <span class="card-body">
          <span class="card-title">Divide et Impera 2.0</span>
          <span class="card-desc">Warum die Welt trotz mehr Information gespaltener ist als je zuvor — und wer davon profitiert</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-012-faktenchecker-system.html" class="article-card">
        <span class="card-nr">#012</span>
        <span class="card-body">
          <span class="card-title">Das Faktenchecker-System</span>
          <span class="card-desc">CeMAS, Correctiv, NewsGuard, IFCN — Wer bezahlt, wer profitiert, wer kontrolliert</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-013-empoerung-auf-bestellung.html" class="article-card">
        <span class="card-nr">#013</span>
        <span class="card-body">
          <span class="card-title">Empörung auf Bestellung</span>
          <span class="card-desc">Wie ein Fall die Nation mobilisiert — und 250.000 Kinder niemanden interessieren</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-014-drehbuch-auf-bestellung.html" class="article-card">
        <span class="card-nr">#014</span>
        <span class="card-body">
          <span class="card-title">Drehbuch auf Bestellung</span>
          <span class="card-desc">Narrative, Timing und die Frage: Wer schreibt die Agenda?</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-015-sprache-sichtbarkeit-struktur.html" class="article-card">
        <span class="card-nr">#015</span>
        <span class="card-body">
          <span class="card-title">Sprache, Sichtbarkeit, Struktur</span>
          <span class="card-desc">Wie Begriffe Debatten formen — und was unsichtbar bleibt</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-016-lamberty-wef-quellennotiz.html" class="article-card">
        <span class="card-nr">#016</span>
        <span class="card-body">
          <span class="card-title">Quellennotiz: Lamberty / WEF</span>
          <span class="card-desc">Primärquellen-Dokumentation zur Kritik an Verschwörungstheorie-Narrativen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      </div>
    </div>

    <div class="block">
      <div class="block-label">Kontrolle & Infrastruktur</div>
      <div class="card-list">
      <a href="artikel-017-bezmenov-stille-zerstoerung.html" class="article-card">
        <span class="card-nr">#017</span>
        <span class="card-body">
          <span class="card-title">Der Mann, der es vorausgesagt hat</span>
          <span class="card-desc">Yuri Bezmenov und die Methodik der stillen Zerstörung</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-018-infrastruktur-der-kontrolle.html" class="article-card">
        <span class="card-nr">#018</span>
        <span class="card-body">
          <span class="card-title">Infrastruktur der Kontrolle</span>
          <span class="card-desc">1933 · 2020 · 2025 — Was möglich wird, wenn die Werkzeuge bereitstehen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-019-who-privatisierte-weltgesundheit.html" class="article-card">
        <span class="card-nr">#019</span>
        <span class="card-body">
          <span class="card-title">Die privatisierte Weltgesundheit</span>
          <span class="card-desc">Wer entscheidet, wenn die nächste Pandemie ausgerufen wird?</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-020-ukraine-medien.html" class="article-card">
        <span class="card-nr">#020</span>
        <span class="card-body">
          <span class="card-title">Was wir über die Ukraine wussten</span>
          <span class="card-desc">Und wann wir aufhörten, es zu sagen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-021-zwei-seiten-eine-agenda.html" class="article-card">
        <span class="card-nr">#021</span>
        <span class="card-body">
          <span class="card-title">Zwei Seiten, eine Agenda?</span>
          <span class="card-desc">Russland, die Ukraine und das WEF: Was dokumentiert ist — und was nicht</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      </div>
    </div>

    <div class="block">
      <div class="block-label">Deutschland & Innenpolitik</div>
      <div class="card-list">
      <a href="artikel-022-sbgg-zwei-geschlechter.html" class="article-card">
        <span class="card-nr">#022</span>
        <span class="card-body">
          <span class="card-title">Zwei Geschlechter unter Polizeischutz</span>
          <span class="card-desc">Wie biologische Grundlagen zur Meinungsfrage wurden — und welche Folgen das SBGG hat</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-023-wie-viele-nuernbergs.html" class="article-card">
        <span class="card-nr">#023</span>
        <span class="card-body">
          <span class="card-title">Wie viele Nürnbergs?</span>
          <span class="card-desc">Über Verantwortung, Aufarbeitung und die Frage, wer entscheidet</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-024-rechte-gewalt-nsu-hanau.html" class="article-card">
        <span class="card-nr">#024</span>
        <span class="card-body">
          <span class="card-title">NSU, Hanau, V-Männer</span>
          <span class="card-desc">Was der Staat wusste — und wann</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-025-linke-gewalt.html" class="article-card">
        <span class="card-nr">#025</span>
        <span class="card-body">
          <span class="card-title">Das linke Gewaltproblem</span>
          <span class="card-desc">Dokumentation politisch motivierter Gewalt von links: Zahlen, Fälle, Reaktionen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-026-demokratie.html" class="article-card">
        <span class="card-nr">#026</span>
        <span class="card-body">
          <span class="card-title">»Unsere Demokratie«</span>
          <span class="card-desc">Was der Begriff verbirgt — und was er offenbart</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      </div>
    </div>

    <div class="block">
      <div class="block-label">Geopolitik & Ressourcen</div>
      <div class="card-list">
      <a href="artikel-027-ressourcenkriege.html" class="article-card">
        <span class="card-nr">#027</span>
        <span class="card-body">
          <span class="card-title">Ressourcenkriege</span>
          <span class="card-desc">Der ehrliche Name für das, was wir »Friedensmissionen« nennen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-028-migration-governance.html" class="article-card">
        <span class="card-nr">#028</span>
        <span class="card-body">
          <span class="card-title">Wer steuert die Ströme?</span>
          <span class="card-desc">Migration, Governance und die Frage der Alternativen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-029-unsichtbares-netzwerk.html" class="article-card">
        <span class="card-nr">#029</span>
        <span class="card-body">
          <span class="card-title">Das unsichtbare Netzwerk</span>
          <span class="card-desc">PayPal-Mafia, Dialog Society und ein deutscher Politiker — was ein Datenleck über Macht ohne Mandat zeigt</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      </div>
    </div>

    <div class="block">
      <div class="block-label">Gesellschaft & Religion</div>
      <div class="card-list">
      <a href="artikel-030-neue-hirten.html" class="article-card">
        <span class="card-nr">#030</span>
        <span class="card-body">
          <span class="card-title">Neue Hirten</span>
          <span class="card-desc">Wie religiöse Institutionen zur Agenda-Plattform wurden</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="artikel-031-fabrik-der-traumata.html" class="article-card">
        <span class="card-nr">#031</span>
        <span class="card-body">
          <span class="card-title">Fabrik der Traumata</span>
          <span class="card-desc">Strukturelle Gewalt, institutionelles Versagen und die Frage der Verantwortung</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      </div>
    </div>


    <div class="section-title">● Dossiers — Primärquellen-Sammlungen</div>
    <div class="block">
      <div class="card-list">
      <a href="dossier-002.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER 002</span>
        <span class="card-body">
          <span class="card-title">Wer schweigen durfte und wer schweigen sollte</span>
          <span class="card-desc">Strukturen, Akteure, Dokumente</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dossier-001-grooming-uk.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER 001</span>
        <span class="card-body">
          <span class="card-title">Grooming Gangs: Der Skandal und die Antwort des Staates</span>
          <span class="card-desc">Grooming Gangs, Staatsreaktion, Medienversagen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dossier-003-uk-grooming-gangs.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER 003</span>
        <span class="card-body">
          <span class="card-title">Grooming Gangs: Die Chronologie mit Quellen</span>
          <span class="card-desc">Täterstrukturen, Opferzahlen, parlamentarische Aufarbeitung</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dossier-004-westminster-establishment.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER 004</span>
        <span class="card-body">
          <span class="card-title">Westminster & Establishment</span>
          <span class="card-desc">Macht, Schweigen und der britische Tiefen­staat</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dossier-006-dynastien.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER 006</span>
        <span class="card-body">
          <span class="card-title">Die Dynastien</span>
          <span class="card-desc">Dynastischer Reichtum: Aufstieg, Macht, Investitionen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dossier-005-post-office-horizon.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER 005b</span>
        <span class="card-body">
          <span class="card-title">Post Office / Horizon</span>
          <span class="card-desc">Wie ein Staatsunternehmen mehr als 900 Unschuldige zerstörte</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dossier-boehmermann-huber.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER —</span>
        <span class="card-body">
          <span class="card-title">Böhmermann gegen Michaela Huber</span>
          <span class="card-desc">Wie ein Satiriker eine Traumatherapeutin diskreditierte — und sein Sender die Sendung löschte</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dossier-kentler.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER —</span>
        <span class="card-body">
          <span class="card-title">Das Kentler-Netzwerk</span>
          <span class="card-desc">Berliner Senat, Pädophilie und institutionelles Versagen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dossier-uap-priming.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER —</span>
        <span class="card-body">
          <span class="card-title">Das UAP-Narrativ</span>
          <span class="card-desc">Wie ein Randthema zum Kongressthema wurde</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dossier-xxx-paragraph188.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER —</span>
        <span class="card-body">
          <span class="card-title">Der Staat klagt — § 188</span>
          <span class="card-desc">Und ist nicht dein Freund</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dossier_palantir.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER —</span>
        <span class="card-body">
          <span class="card-title">Palantir</span>
          <span class="card-desc">Infrastruktur, Manifest, Geopolitik</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="dunkelfeld_dossier_unterhaltungsindustrie.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER —</span>
        <span class="card-body">
          <span class="card-title">Machtmissbrauch in der Unterhaltungsindustrie</span>
          <span class="card-desc">Strukturen, Täter, Schweigen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="gruene-teil1.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER —</span>
        <span class="card-body">
          <span class="card-title">Die dunkle Seite der Grünen — Teil 1</span>
          <span class="card-desc">Dokumentation von Widersprüchen und Verstrickungen</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      <a href="gruene-teil2.html" class="article-card dossier-card">
        <span class="card-nr dossier-nr">DOSSIER —</span>
        <span class="card-body">
          <span class="card-title">Die dunkle Seite der Grünen — Teil 2</span>
          <span class="card-desc">Fortsetzung der Dokumentation</span>
        </span>
        <span class="card-arrow">→</span>
      </a>
      </div>
    </div>

  </main>'''

FOOTER = '''

  <footer class="site-footer">
    dunkelfeld.report &nbsp;·&nbsp; Keine Cookies · Kein Tracking · DSGVO-konform &nbsp;·&nbsp;
    Alle Angaben quellenbasiert — Unschuldsvermutung gilt bei laufenden Verfahren &nbsp;·&nbsp;
    Stand: Juli 2026 &nbsp;·&nbsp;
    <a href="themen.html">Themen &amp; Archiv</a> · <a href="impressum.html">Impressum</a> · <a href="datenschutz.html">Datenschutz</a>
  </footer>

  <script>
    function goSearch(){
      var v = document.getElementById('q').value.trim();
      window.location.href = 'themen.html' + (v ? ('?q=' + encodeURIComponent(v)) : '');
    }
  </script>

</body>
</html>
'''

html = RAW.replace("doSearch()", "goSearch()") + FOOTER

# ---- Verify ----
import re
hrefs = re.findall(r'href="([^"]+)"', html)
allowed = set(open("themen.html").read().count("x") and [] or [])  # placeholder
# build allowed set from gen_themen data
import importlib.util
spec = importlib.util.spec_from_file_location("g", "gen_themen.py")
# can't import easily (it writes file); instead read ALLFILES from repo scan list
REPO = set()
for line in open("gen_themen.py", encoding="utf-8"):
    pass
# Simpler: hardcode allowed = repo files + known pages
import json
repo = json.load(open("repo_files.json")) if False else None

problems = []
assert "dossier-002-jahrzehnte-des-schweigens.html" not in html, "dead link still present"
assert "doSearch" not in html, "doSearch still present"
assert html.count("goSearch") >= 3, "goSearch missing"
print("hrefs found:", len(hrefs))
print("unique targets:", sorted(set(hrefs)))
open("index.html", "w", encoding="utf-8").write(html)
print("WROTE index.html", len(html), "bytes")
