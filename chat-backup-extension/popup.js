const statusEl = document.getElementById('status');
const buttons = document.querySelectorAll('button');

function say(msg, isErr) {
  statusEl.textContent = msg;
  statusEl.className = isErr ? 'err' : '';
}

const slug = s => s.toLowerCase().normalize('NFKD').replace(/[^\w]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 50) || 'chat';
const ROLE = { user: 'Du', assistant: 'KI', unbekannt: 'Text' };

function toMarkdown(c) {
  const head = `# ${c.title}\n\n- Quelle: ${c.site}\n- Link: ${c.url}\n- Gesichert am: ${c.savedAt}\n` +
    (c.warning ? `- ⚠️ ${c.warning}\n` : '') + '\n---\n\n';
  return head + c.messages.map(m => `## ${ROLE[m.role] || m.role}\n\n${m.markdown}\n`).join('\n---\n\n');
}

function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

function toHtml(c) {
  const msgs = c.messages.map(m =>
    `<section class="${m.role}"><h2>${ROLE[m.role] || m.role}</h2>${m.html}</section>`).join('\n');
  return `<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>${esc(c.title)}</title>
<style>body{font:16px/1.55 system-ui,sans-serif;max-width:800px;margin:2rem auto;padding:0 1rem;color:#1a1a1a}
section{padding:.4rem 1rem;margin:1rem 0;border-radius:8px;background:#f5f7fa}section.user{background:#e6f0ff}
h2{font-size:.85rem;text-transform:uppercase;color:#555}pre{background:#1e1e1e;color:#eee;padding:.8rem;overflow:auto;border-radius:6px}
table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:4px 8px}.meta{color:#666;font-size:.85rem}</style></head><body>
<h1>${esc(c.title)}</h1><p class="meta">Quelle: ${esc(c.site)} · <a href="${esc(c.url)}">${esc(c.url)}</a> · gesichert am ${esc(c.savedAt)}</p>
${c.warning ? `<p><strong>⚠️ ${esc(c.warning)}</strong></p>` : ''}
${msgs}</body></html>`;
}

function toJson(c) {
  const { site, title, url, savedAt, warning, messages } = c;
  return JSON.stringify({ site, title, url, savedAt, warning, messages: messages.map(m => ({ role: m.role, text: m.markdown })) }, null, 2);
}

const FORMATS = {
  md: { ext: 'md', mime: 'text/markdown', build: toMarkdown },
  html: { ext: 'html', mime: 'text/html', build: toHtml },
  json: { ext: 'json', mime: 'application/json', build: toJson },
};

function download(name, mime, content) {
  const url = URL.createObjectURL(new Blob([content], { type: mime + ';charset=utf-8' }));
  const a = document.createElement('a');
  a.href = url; a.download = name;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}

async function run(formats) {
  buttons.forEach(b => (b.disabled = true));
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab || !/^https?:/.test(tab.url || '')) throw new Error('Bitte öffne zuerst einen Chat in diesem Tab.');
    await chrome.scripting.executeScript({ target: { tabId: tab.id }, files: ['extractor.js'] });
    if (document.getElementById('scroll').checked) {
      say('Lade ältere Nachrichten nach …');
      await chrome.scripting.executeScript({ target: { tabId: tab.id }, func: () => window.__cbLoadAll() });
    }
    say('Lese Chat …');
    const [{ result }] = await chrome.scripting.executeScript({ target: { tabId: tab.id }, func: () => window.__cbExtract() });
    const base = `${slug(result.site)}_${slug(result.title)}_${result.savedAt.slice(0, 10)}`;
    formats.forEach(f => download(`${base}.${FORMATS[f].ext}`, FORMATS[f].mime, FORMATS[f].build(result)));
    say(`✅ ${result.messages.length} Nachrichten gesichert (${result.site}).` + (result.warning ? `\n⚠️ ${result.warning}` : ''), !!result.warning);
  } catch (e) {
    say('Fehler: ' + e.message, true);
  } finally {
    buttons.forEach(b => (b.disabled = false));
  }
}

document.getElementById('all').addEventListener('click', () => run(['md', 'html', 'json']));
document.querySelectorAll('button[data-fmt]').forEach(b => b.addEventListener('click', () => run([b.dataset.fmt])));
