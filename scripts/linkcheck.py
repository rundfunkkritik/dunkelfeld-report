"""Interne HTML-Links prüfen. Nur mit --apply auch bekannte Altlinks und Lesetipps bearbeiten."""
import html, re, sys, math
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

BASE = 'https://dunkelfeld.report/'
RK = 'https://www.rundfunkkritik.de/'
targets = {
    'artikel-08.html':'wef-macht-mitgliedschaft.html',
    'artikel-10.html':'artikel-011-divide-et-impera.html',
    'artikel-19.html':'artikel19.html',
    'linke-gewalt.html':'artikel-025-linke-gewalt.html',
    'rechte-gewalt.html':'artikel-024-rechte-gewalt-nsu-hanau.html',
    'infrastruktur-der-kontrolle.html':'artikel-018-infrastruktur-der-kontrolle.html',
    'geld-als-herrschaftsinstrument.html':'artikel-007-geld-herrschaftsinstrument.html',
    'reuss-reichsbuerger-dokumentation.html':'reuss-reichsbuerger-dokumentation-1.html',
    'flaggen-souveraenitaet.html':'flaggen-souveraenitaet-1.html',
    'artikel9.html':'artikel-021-zwei-seiten-eine-agenda.html',
    'dossier-10-faktenchecker.html':'artikel-012-faktenchecker-system.html',
    'dossier-11-divide-impera.html':'artikel-011-divide-et-impera.html',
    'dossier-15-infrastruktur.html':'artikel-018-infrastruktur-der-kontrolle.html',
    'artikel.html':'themen.html', 'dossiers.html':'index.html#dossiers',
    'ueber.html':'methodik.html', 'quellen.html':'methodik.html',
    'palantir.html':'dossier_palantir.html'
}
for name in 'oerr-klimaexperten oerr-aufreger-liste oerr-decoder klima-panik-oerr pressefreiheit-selektivitaet asymmetrie-oerr-kritik oerr-geschichte oerr-international-v2'.split():
    targets[name+'.html'] = RK+name+'.html'

def local(url):
    u = urlsplit(urljoin(BASE, html.unescape(url)))
    if u.netloc=='dunkelfeld.report' and u.path.endswith('.html'):
        return unquote(u.path[1:])

anchor = re.compile(r'(<a\b[^>]*?\shref=["\x27])([^"\x27]+)(["\x27][^>]*>)(.*?)</a>',re.S|re.I)
def repair(m):
    start,raw,end,label=m.groups()
    name=local(raw)
    if not name or Path(name).exists():
        return m[0]
    if name in ('clinton-foundation-zugang.html','pjakin-kob-desinformation.html','artikel-18.html'):
        return '<span data-offenes-ziel="'+name+'">'+label+'</span>'
    if name not in targets:
        return m[0]
    url=targets[name]
    if name=='artikel-10.html' and 'Faktenchecker' in label:
        url='artikel-012-faktenchecker-system.html'
    if name=='palantir.html':
        label=label.replace(' (in Vorbereitung)','')
    if name.startswith('artikel-') or name.startswith('dossier-') or name=='artikel9.html':
        label=re.sub(r'(?:Artikel )?#\d+\s*(?:·|—)?\s*','',label)
    return start+url+end+label+'</a>'

def words(s):
    return set(re.findall('[a-zäöüß]{5,}',html.unescape(s).lower()))-set('durch warum gegen unter nicht hinter welche einer einen einem diese seine ihrer zwischen heute wirklich wurde werden immer dossier artikel macht geschichte deutschland system analyse zeigt haben geht'.split())

def topics(pages):
    groups={}
    for cat,section in re.findall(r'<section class="cat"[^>]*data-cat="([^"]+)">(.*?)</section>',pages['themen.html'],re.S):
        if cat=='seiten': continue
        for name,title in re.findall(r'<a class="card" href="([^"]+)"[^>]*><span class="ct">([^<]+)</span>',section):
            if name in pages:
                groups[name]=(cat,html.unescape(title))
    return groups

def apply(pages):
    groups=topics(pages)
    assert len(groups)>450
    terms={}
    for name,(cat,title) in groups.items():
        h=pages[name].split('</head>')[0]
        desc=re.search(r'<meta name="description" content="([^"]+)"',h)
        terms[name]=words(title+' '+(desc[1] if desc else ''))
    counts=Counter(w for t in terms.values() for w in t)
    for name,s in pages.items():
        s=anchor.sub(repair,s)
        if name=='index.html' and 'id="dossiers"' not in s:
            s=s.replace('<div class="section-title">● Dossiers','<div class="section-title" id="dossiers">● Dossiers',1)
        if name in groups and not re.search('data-df-links|Verwandte (Artikel|Beiträge)|Weiterlesen|Weitere (Artikel|Analysen)|Lesen Sie auch',s,re.I):
            cat,title=groups[name]
            choices=[]
            for peer,(category,label) in groups.items():
                skip = ("afrika-synthese", "boeser-russe", "irlmaier.", "ki-chancen-", "eskalation-eu", "paypal-mafia", "quellen-br-", "nach-karlsruhe", "das-gesetz-", "schmutzige-", "vergiftete-", "artikel-026-", "postenpolitik", "oerr-islam-", "guatemala-")
                if peer.startswith(skip) or name.startswith(skip): continue
                if peer==name or peer in s or cat!=category or label==title: continue
                common=terms[name]&terms[peer]
                if not common or not common & words(title+' '+label): continue
                score=sum(math.log(len(groups)/counts[w]) for w in common)
                if score>=5.3 and (len(common)>=2 or common & words(title) & words(label)): choices.append((-score,peer,label))
            links=''.join('<li><a style="color:inherit;text-decoration:underline" href="'+peer+'">'+html.escape(label)+'</a></li>' for _,peer,label in sorted(choices)[:3])
            pos=s.rfind('<footer')
            if pos<0: pos=s.rfind('</body>')
            if links and pos>0:
                s=s[:pos]+'<aside data-df-links style="max-width:46rem;margin:2rem auto;padding:1rem;line-height:1.6;border-top:1px solid #ab9151"><strong>Zum Weiterlesen</strong><ul style="padding-left:1.2rem">'+links+'</ul></aside>\n'+s[pos:]
        pages[name]=s
    assert 'id="dossiers"' in pages['index.html']

def main():
    names={local(e.text) for e in ET.parse('sitemap.xml').findall('.//{*}loc')}-{None}
    names.add('index.html')
    assert all(Path(p).name==p for p in names)
    pages={p:Path(p).read_text(encoding='utf8') for p in sorted(names)}
    original=pages.copy()
    if '--apply' in sys.argv:
        apply(pages)
    errors=set()
    for p,s in pages.items():
        for m in anchor.finditer(s):
            dest=local(m[2])
            if dest and not Path(dest).is_file():
                errors.add((p,dest))
    for pair in sorted(errors): print('Fehlendes Ziel:',*pair)
    changed=[p for p in pages if original[p]!=pages[p]]
    print(len(pages),'Seiten,',len(errors),'Linkfehler,',len(changed),'Änderungen')
    if errors: return 1
    for p in changed: Path(p).write_text(pages[p],encoding='utf8')
    return 0

if __name__=='__main__':
    sys.exit(main())
