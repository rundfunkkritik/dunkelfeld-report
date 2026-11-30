// Wird in die Chat-Seite eingeschleust. Liest die Nachrichten aus dem Seitentext.
// Wenn ein Anbieter sein Layout ändert, muss nur die Liste SITES unten angepasst werden.

(function () {
  const SITES = [
    {
      name: 'ChatGPT', test: /chatgpt\.com|chat\.openai\.com/,
      sel: '[data-message-author-role]',
      role: el => (el.getAttribute('data-message-author-role') === 'user' ? 'user' : 'assistant'),
    },
    {
      name: 'Claude', test: /claude\.ai/,
      sel: '[data-testid="user-message"], .font-claude-response',
      role: el => (el.matches('[data-testid="user-message"]') ? 'user' : 'assistant'),
    },
    {
      name: 'Copilot', test: /copilot\.microsoft\.com|bing\.com/,
      sel: '[data-content="user-message"], [data-content="ai-message"]',
      role: el => (el.getAttribute('data-content') === 'user-message' ? 'user' : 'assistant'),
    },
    {
      name: 'Gemini', test: /gemini\.google\.com/,
      sel: 'user-query, model-response',
      role: el => (el.tagName.toLowerCase() === 'user-query' ? 'user' : 'assistant'),
    },
    {
      name: 'Grok', test: /grok\.com|x\.com/,
      sel: '.message-bubble',
      role: el => {
        const side = el.closest('[class*="items-end"], [class*="items-start"]');
        return side && /items-end/.test(side.className) ? 'user' : 'assistant';
      },
    },
  ];

  const SKIP = new Set(['script', 'style', 'button', 'svg', 'noscript']);

  function md(node) {
    if (node.nodeType === 3) return node.textContent.replace(/\s+/g, ' ');
    if (node.nodeType !== 1) return '';
    const t = node.tagName.toLowerCase();
    if (SKIP.has(t)) return '';
    const kids = () => Array.from(node.childNodes).map(md).join('');
    switch (t) {
      case 'br': return '\n';
      case 'h1': case 'h2': case 'h3': case 'h4': case 'h5': case 'h6':
        return '\n\n' + '#'.repeat(Number(t[1])) + ' ' + kids().trim() + '\n\n';
      case 'p': return '\n\n' + kids().trim() + '\n\n';
      case 'strong': case 'b': return '**' + kids().trim() + '**';
      case 'em': case 'i': return '*' + kids().trim() + '*';
      case 'code': return '`' + node.textContent + '`';
      case 'pre': {
        const code = node.querySelector('code') || node;
        const m = /language-([\w+-]+)/.exec(code.className || '');
        return '\n\n```' + (m ? m[1] : '') + '\n' + code.textContent.replace(/\n$/, '') + '\n```\n\n';
      }
      case 'a': {
        const href = node.getAttribute('href');
        const txt = kids().trim();
        return href && txt ? '[' + txt + '](' + href + ')' : txt;
      }
      case 'ul': case 'ol': {
        let i = 0;
        const items = Array.from(node.children).filter(c => c.tagName.toLowerCase() === 'li').map(li => {
          i++;
          const body = md(li).trim().replace(/\n/g, '\n  ');
          return (t === 'ol' ? i + '. ' : '- ') + body;
        });
        return '\n\n' + items.join('\n') + '\n\n';
      }
      case 'blockquote':
        return '\n\n' + kids().trim().split('\n').map(l => '> ' + l).join('\n') + '\n\n';
      case 'hr': return '\n\n---\n\n';
      case 'table': {
        const rows = Array.from(node.querySelectorAll('tr')).map(tr =>
          '| ' + Array.from(tr.children).map(c => md(c).trim().replace(/\|/g, '\\|').replace(/\n/g, ' ')).join(' | ') + ' |');
        if (rows.length > 1) {
          const cols = (rows[0].match(/\|/g) || []).length - 1;
          rows.splice(1, 0, '|' + ' --- |'.repeat(cols));
        }
        return '\n\n' + rows.join('\n') + '\n\n';
      }
      case 'div': case 'section': case 'article': case 'li': return '\n' + kids() + '\n';
      default: return kids();
    }
  }

  function clean(markdown) {
    return markdown.replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n').trim();
  }

  function cleanHtml(el) {
    const c = el.cloneNode(true);
    c.querySelectorAll('script, style, button, svg, noscript').forEach(n => n.remove());
    return c.innerHTML;
  }

  window.__cbExtract = function () {
    const host = location.hostname;
    const site = SITES.find(s => s.test.test(host));
    const result = {
      site: site ? site.name : host,
      title: document.title.trim() || host,
      url: location.href,
      savedAt: new Date().toISOString(),
      warning: null,
      messages: [],
    };

    if (site) {
      // verschachtelte Treffer entfernen (nur äußerste Elemente behalten)
      const all = Array.from(document.querySelectorAll(site.sel));
      const els = all.filter(el => !all.some(o => o !== el && o.contains(el)));
      result.messages = els
        .map(el => ({
          role: site.role(el),
          markdown: clean(md(el)),
          html: cleanHtml(el),
        }))
        .filter(m => m.markdown);
    }

    if (!result.messages.length) {
      const main = document.querySelector('main') || document.body;
      result.warning = site
        ? 'Keine Nachrichten erkannt – das Layout hat sich vermutlich geändert. Es wurde der gesamte Seitentext gesichert.'
        : 'Diese Seite ist nicht speziell unterstützt. Es wurde der gesamte Seitentext gesichert.';
      result.messages = [{ role: 'unbekannt', markdown: clean(md(main)), html: cleanHtml(main) }];
    }
    return result;
  };

  // Lädt ältere Nachrichten nach, indem nach oben gescrollt wird (für lange Chats).
  window.__cbLoadAll = async function () {
    const first = document.querySelector('main') || document.body;
    let scroller = null;
    const probe = document.querySelector('[data-message-author-role], [data-testid="user-message"], [data-content], .message-bubble, user-query') || first;
    for (let el = probe; el; el = el.parentElement) {
      const cs = getComputedStyle(el);
      if (/(auto|scroll)/.test(cs.overflowY) && el.scrollHeight > el.clientHeight) { scroller = el; break; }
    }
    scroller = scroller || document.scrollingElement;
    let last = -1;
    for (let i = 0; i < 25; i++) {
      scroller.scrollTo(0, 0);
      await new Promise(r => setTimeout(r, 700));
      if (scroller.scrollHeight === last) break;
      last = scroller.scrollHeight;
    }
    return true;
  };
})();
