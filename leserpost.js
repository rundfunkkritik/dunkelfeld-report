/* Leserpost-Hinweis am Ende jedes Artikels. Rueckbau: diese Datei leeren.
   Die Adresse wird wie in mail.js erst im Browser zusammengesetzt. */
(function () {
  function los() {
    if (document.getElementById('df-leserpost')) { return; }
    var adr = 'kontakt' + String.fromCharCode(64) + 'dunkelfeld.report';
    var box = document.createElement('aside');
    box.id = 'df-leserpost';
    box.style.cssText = 'box-sizing:border-box;max-width:720px;margin:2.5rem auto;padding:1.2rem 1.4rem;border:1px solid #2a2a2e;border-left:4px solid #e8c547;background:#141417;color:#d8d8de;font-family:Georgia,"Times New Roman",serif;font-size:1rem;line-height:1.6;text-align:left;';
    var p = document.createElement('p');
    p.style.cssText = 'margin:0 0 0.9rem;padding:0;color:#d8d8de;';
    p.innerHTML = '<strong style="color:#fff">Fehler gefunden?</strong> Sag es uns. Dir hat etwas gefallen? Über Lob freuen wir uns genauso.';
    var a = document.createElement('a');
    a.href = 'mailto:' + adr + '?subject=' + encodeURIComponent('Leserpost Dunkelfeld');
    a.textContent = 'Schreib uns';
    a.style.cssText = 'display:inline-block;background:#e8c547;color:#111;font-weight:700;text-decoration:none;border:0;padding:0.55rem 1.1rem;border-radius:4px;';
    var s = document.createElement('span');
    s.textContent = adr;
    s.style.cssText = 'display:inline-block;margin-left:0.8rem;font-size:0.85rem;color:#a0a0a8;word-break:break-all;';
    box.appendChild(p); box.appendChild(a); box.appendChild(s);
    var legal = document.querySelector('body > div > a[href="impressum.html"]');
    var ziel = legal ? legal.parentNode : document.getElementById('next-unread-box');
    if (ziel) { ziel.parentNode.insertBefore(box, ziel); } else { document.body.appendChild(box); }
  }
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', los); } else { los(); }
})();
