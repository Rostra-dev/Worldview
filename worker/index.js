// Worldview server: serves the site, runs product lookups through Claude with web search,
// and keeps every lookup in a review queue until the owner approves it.
//
// Secrets (set in the Cloudflare dashboard, never in this repository):
//   ANTHROPIC_API_KEY  - Anthropic API key used for lookups
//   ADMIN_TOKEN        - password for the review page at /admin
// Optional plain variables:
//   DAILY_LIMIT  - lookups allowed per day across all visitors (default 40)
//   IP_LIMIT     - lookups allowed per visitor per day (default 3)
//   MODEL        - Claude model for lookups (default claude-sonnet-5-5)

const json = (data, status = 200, extra = {}) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...extra } });

const norm = (x) => String(x || '').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
  .replace(/&/g, ' and ').replace(/[’'`.,()®™]/g, '')
  .replace(/\b(the|inc|incorporated|corp|corporation|co|company|plc|llc|ltd|limited|sa|ag|nv|se|holdings?)\b/g, ' ')
  .replace(/[^a-z0-9]+/g, ' ').trim();
const slug = (x) => norm(x).replace(/ /g, '-').slice(0, 48) || 'item';
const today = () => new Date().toISOString().slice(0, 10);

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function timingSafeEqual(a, b) {
  const x = new TextEncoder().encode(String(a)), y = new TextEncoder().encode(String(b));
  if (x.length !== y.length) return false;
  let d = 0;
  for (let i = 0; i < x.length; i++) d |= x[i] ^ y[i];
  return d === 0;
}

function isAdmin(request, env) {
  if (!env.ADMIN_TOKEN) return false;
  const h = request.headers.get('authorization') || '';
  const tok = h.startsWith('Bearer ') ? h.slice(7) : '';
  return tok && timingSafeEqual(tok, env.ADMIN_TOKEN);
}

async function knownList(env, request) {
  const r = await env.ASSETS.fetch(new URL('/data.json', request.url));
  const d = await r.json();
  return d.entities.filter((e) => e.type !== 'person' && e.type !== 'brand' && !e.id.startsWith('o-')).map((e) => e.id + ': ' + e.name).join('\n');
}

function prompt(text, known) {
  return `You research corporate ownership for Worldview, a website that traces who ultimately owns the companies behind everyday products.

A visitor searched for: "${text.replace(/"/g, "'")}"

1. Work out what this is: a product, brand or company. If several things share the name, pick the best-known one sold in the United States and say which in the summary.
2. Find the company that owns that brand or product, then walk up the ownership chain. At each company: if one holder has more than 25% of the votes or shares, that holder controls it, so follow it upward. Otherwise give up to 3 holders with 5% or more, from the most recent filing you can find, and stop there.
3. Stop at a person, a family, a government, a widely held company, or a private company that doesn't publish its owners.

Use web search. Prefer primary sources: SEC filings (10-K, proxy statements, Schedule 13D/13G), annual reports, company websites and official acquisition announcements. Every link must have a source URL you actually found. Never guess a percentage. For a private company owned by a family, use pct 100 only if a source says the family wholly owns it; otherwise leave that link out and explain in the summary.

These organisations are already on the site. If the chain reaches one of them, use its id exactly, add the link to it, and don't research above it:
${known}

Reply with only this JSON:
{"found": true, "product": "<key of the searched item>", "summary": "<one or two plain sentences: what it is and who ultimately controls it>",
 "entities": [{"key": "<short unique key>", "id": "<existing id, only if it is one of the listed organisations>", "name": "<official name>", "type": "brand|company|financial|person|family|state", "note": "<optional one line>"}],
 "links": [{"from": "<owner key or id>", "to": "<owned key or id>", "kind": "brand|shares|votes", "pct": <number; omit for brand>, "note": "<what the figure is>", "asOf": "<date of the figure>", "sourceUrl": "https://...", "sourceTitle": "<title of the page or filing>"}]}
Use kind "brand" when a company owns a brand or product line (no pct), "shares" or "votes" with pct for ownership stakes. At most 12 entities and 16 links. Put the searched item first in entities.
If you can't identify it, reply {"found": false, "reason": "<short reason>"}.`;
}

// Keep only the fields the site reads, with length caps. The page validates again before showing anything.
function trimRaw(raw) {
  const s = (v, n) => String(v ?? '').slice(0, n);
  return {
    found: true,
    product: s(raw.product, 80),
    entities: (Array.isArray(raw.entities) ? raw.entities : []).slice(0, 16).map((x) => ({ key: s(x?.key, 60), id: s(x?.id, 60), name: s(x?.name, 80), type: s(x?.type, 12), note: s(x?.note, 240) })),
    links: (Array.isArray(raw.links) ? raw.links : []).slice(0, 24).map((l) => ({
      from: s(l?.from, 80), to: s(l?.to, 80), kind: s(l?.kind, 8), pct: l?.pct == null ? null : Number(l.pct),
      note: s(l?.note, 200), asOf: s(l?.asOf, 40), sourceUrl: s(l?.sourceUrl, 600), sourceTitle: s(l?.sourceTitle, 120),
    })),
  };
}

function extractJson(text) {
  const a = text.indexOf('{'), b = text.lastIndexOf('}');
  if (a < 0 || b <= a) return null;
  try { return JSON.parse(text.slice(a, b + 1)); } catch { return null; }
}

async function askClaude(env, content) {
  const messages = [{ role: 'user', content }];
  let text = '';
  for (let turn = 0; turn < 4; turn++) {
    const r = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: { 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
      body: JSON.stringify({
        model: env.MODEL || 'claude-sonnet-5-5',
        max_tokens: 4000,
        tools: [{ type: 'web_search_20250305', name: 'web_search', max_uses: 8 }],
        messages,
      }),
    });
    if (!r.ok) throw new Error('anthropic ' + r.status + ' ' + (await r.text()).slice(0, 300));
    const m = await r.json();
    text += (m.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('');
    if (m.stop_reason !== 'pause_turn') break;
    messages.push({ role: 'assistant', content: m.content });
  }
  return text;
}

async function lookup(request, env, ctx) {
  if (!env.ANTHROPIC_API_KEY) return json({ error: 'not_configured' }, 503);
  let body;
  try { body = await request.json(); } catch { return json({ error: 'bad_request' }, 400); }
  const q = String(body?.q || '').trim().slice(0, 80);
  if (q.length < 2) return json({ error: 'bad_request' }, 400);
  const qn = norm(q);

  // Already looked up? Return that instead of paying for a new search.
  const prior = await env.DB.prepare("SELECT rid,q,at,summary,raw,status FROM lookups WHERE qn=? AND status!='rejected' ORDER BY at DESC LIMIT 1").bind(qn).first();
  if (prior) return json({ rid: prior.rid, q: prior.q, at: prior.at, summary: prior.summary, raw: JSON.parse(prior.raw), status: prior.status, reused: true });

  const ip = request.headers.get('cf-connecting-ip') || 'unknown';
  const day = today();
  const all = await env.DB.prepare('SELECT COALESCE(SUM(n),0) AS n FROM usage WHERE day=?').bind(day).first();
  const mine = await env.DB.prepare('SELECT n FROM usage WHERE day=? AND ip=?').bind(day, ip).first();
  if ((all?.n || 0) >= Number(env.DAILY_LIMIT || 40)) return json({ error: 'daily_limit' }, 429);
  if ((mine?.n || 0) >= Number(env.IP_LIMIT || 3)) return json({ error: 'visitor_limit' }, 429);
  await env.DB.prepare('INSERT INTO usage(day,ip,n) VALUES(?,?,1) ON CONFLICT(day,ip) DO UPDATE SET n=n+1').bind(day, ip).run();

  let raw;
  try {
    raw = extractJson(await askClaude(env, prompt(q, await knownList(env, request))));
  } catch (e) {
    console.error(e);
    return json({ error: 'upstream_error' }, 502);
  }
  if (!raw || raw.found !== true) return json({ found: false, reason: String(raw?.reason || '').slice(0, 200) });

  const rec = { rid: (slug(q) + '-' + Date.now().toString(36)).slice(0, 90), q, at: new Date().toISOString(), summary: String(raw.summary || '').slice(0, 300), raw: trimRaw(raw), status: 'pending' };
  await env.DB.prepare('INSERT INTO lookups(rid,q,qn,at,summary,raw,status,ip) VALUES(?,?,?,?,?,?,?,?)')
    .bind(rec.rid, rec.q, qn, rec.at, rec.summary, JSON.stringify(rec.raw), 'pending', ip).run();
  return json(rec);
}

async function approved(env) {
  const { results } = await env.DB.prepare("SELECT rid,q,at,summary,raw FROM lookups WHERE status='approved' ORDER BY at DESC LIMIT 300").all();
  return json(results.map((r) => ({ ...r, raw: JSON.parse(r.raw) })), 200, { 'cache-control': 'public, max-age=60' });
}

async function adminList(request, env) {
  if (!isAdmin(request, env)) return json({ error: 'unauthorized' }, 401);
  const { results } = await env.DB.prepare('SELECT rid,q,at,summary,raw,status FROM lookups ORDER BY at DESC LIMIT 200').all();
  return json(results.map((r) => ({ ...r, raw: JSON.parse(r.raw) })));
}

async function adminSet(request, env, status) {
  if (!isAdmin(request, env)) return json({ error: 'unauthorized' }, 401);
  const { rid } = await request.json().catch(() => ({}));
  if (!rid) return json({ error: 'bad_request' }, 400);
  await env.DB.prepare('UPDATE lookups SET status=? WHERE rid=?').bind(status, String(rid)).run();
  return json({ ok: true });
}

const ADMIN_PAGE = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Worldview review queue</title><meta name="robots" content="noindex">
<style>:root{color-scheme:light dark;--bg:light-dark(#dff1f7,#06222e);--ink:light-dark(#06222e,#e6f4f9);--card:light-dark(#fff,#0c3242);--mute:light-dark(#4b6b78,#9fbfcc);--acc:#ff2e7e}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;padding:24px max(5vw,16px)}
h1{font-size:28px;margin:0 0 6px}p{margin:0 0 12px}.m{color:var(--mute);font-size:14px}
.c{background:var(--card);border-radius:14px;padding:16px;margin:12px 0}.c h2{font-size:19px;margin:0 0 4px}
ul{margin:8px 0;padding-left:18px}a{color:inherit}button,input{font:inherit;min-height:44px;border-radius:22px;padding:0 16px;border:1.5px solid var(--ink);background:transparent;color:var(--ink)}
button.ok{background:var(--ink);color:var(--bg)}input{border-radius:10px;width:min(100%,360px)}.st{font-size:13px;padding:2px 8px;border-radius:99px;border:1px solid var(--mute);margin-left:6px}
</style></head><body><h1>Lookups waiting for review</h1><p class="m">Approve a lookup to show it on Worldview for everyone. Reject it to hide it. Check each source link first.</p>
<form id="f"><input id="t" type="password" placeholder="Admin password" autocomplete="current-password"> <button>Open</button></form><div id="list"></div>
<script>{
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let tok='';try{tok=sessionStorage.getItem('wvtok')||''}catch(e){}
const L=document.getElementById('list');
async function load(){if(!tok)return;const r=await fetch('/api/admin/lookups',{headers:{authorization:'Bearer '+tok}});if(r.status===401){L.innerHTML='<p>Wrong password.</p>';return}
 const xs=await r.json();document.getElementById('f').hidden=true;
 L.innerHTML=xs.length?xs.map(x=>{const ents=Object.fromEntries((x.raw.entities||[]).map(e=>[e.key||e.id||e.name,e.name]));return '<div class="c"><h2>'+esc(x.q)+'<span class="st">'+esc(x.status)+'</span></h2><p class="m">'+esc(new Date(x.at).toLocaleString())+'</p><p>'+esc(x.summary)+'</p><ul>'+(x.raw.links||[]).map(l=>'<li>'+esc(ents[l.from]||l.from)+' → '+esc(ents[l.to]||l.to)+' ('+esc(l.kind)+(l.pct!=null?' '+esc(l.pct)+'%':'')+') '+(/^https:\\/\\//.test(l.sourceUrl)?'<a href="'+esc(l.sourceUrl)+'" target="_blank" rel="noopener">'+esc(l.sourceTitle||'source')+'</a>':'no source')+'</li>').join('')+'</ul>'+(x.status!=='approved'?'<button class="ok" data-a="approve" data-r="'+esc(x.rid)+'">Approve</button> ':'')+(x.status!=='rejected'?'<button data-a="reject" data-r="'+esc(x.rid)+'">Reject</button>':'')+'</div>'}).join(''):'<p>Nothing to review yet.</p>'}
document.getElementById('f').addEventListener('submit',e=>{e.preventDefault();tok=document.getElementById('t').value;try{sessionStorage.setItem('wvtok',tok)}catch(e){}load()});
L.addEventListener('click',async e=>{const b=e.target.closest('[data-a]');if(!b)return;b.disabled=true;await fetch('/api/admin/'+b.dataset.a,{method:'POST',headers:{authorization:'Bearer '+tok,'content-type':'application/json'},body:JSON.stringify({rid:b.dataset.r})});load()});
load()}</script></body></html>`;

let DATA = null;
const attr = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const SPECIAL = {
  council: ['The council · Worldview', 'If everyone who sits on the boards of two or more of the world’s biggest companies met in one room.', 'council'],
  map: ['The map · Worldview', 'Every company, owner and board tie in one moving picture, including the ownership nobody has named.', 'home'],
  about: ['How Worldview works', 'What control means, where every figure comes from, and what the labels mean.', 'home'],
  owners: ['Ownership · Worldview', 'The families, governments, founders and foundations at the top of every chain, how they keep control, and the index funds that own a little of everything.', 'home'],
  lobbying: ['How Washington lobbying works · Worldview', 'Who lobbies for the companies on Worldview, the laws that govern lobbying, the grey areas, and the Third House of lobbyists.', 'home'],
  pro: ['Worldview Pro · Worldview', 'Watchlists, change alerts, bulk lookups, dossiers and exports for journalists, researchers and due-diligence teams. Join the waitlist.', 'home'],
  money: ['Follow the money · Worldview', 'Company lobbying, PAC donations to Congress, and the revolving door between government and business, from official filings.', 'home'],
};
async function data(env, base) {
  if (!DATA) DATA = await (await env.ASSETS.fetch(new URL('/data.json', base))).json();
  return DATA;
}
function describe(e) {
  if (e.type === 'politician') return [`${e.name} · Worldview`, `Which company PACs gave to ${e.name}’s campaign, from Federal Election Commission filings.`];
  if (e.type === 'person') return [`${e.name} · Worldview`, `${e.name}’s board seats and roles, and the companies they connect.`];
  if (['family', 'state', 'trust', 'crowd'].includes(e.type) || e.type === 'financial') return [`What does ${e.name} own? · Worldview`, `Everything ${e.name} owns or controls, traced through filings.`];
  return [`Who owns ${e.name}? · Worldview`, `Follow ${e.name} up the chain to whoever is really in charge, with the filing behind every step.`];
}
async function page(request, env, id) {
  const base = new URL('/', request.url);
  const page = await env.ASSETS.fetch(new Request(base.href));
  let title = 'Worldview · See who owns your world', desc = null, img = 'home', canon = base.href;
  if (id) {
    const d = await data(env, base);
    const sp = SPECIAL[id];
    const e = sp ? null : (d.entities.find((x) => x.s === id) || d.entities.find((x) => x.id === id));
    if (!sp && !e) return Response.redirect(base.href, 302);
    if (e && e.s && e.s !== id) return Response.redirect(new URL('/' + encodeURIComponent(e.s), base).href, 301);
    if (sp) [title, desc, img] = sp;
    else { [title, desc] = describe(e); img = e.id; }
    canon = new URL('/' + encodeURIComponent(id), base).href;
  }
  let imgUrl = new URL('/og/' + encodeURIComponent(img) + '.jpg', base).href;
  if (img !== 'home') {
    const head = await env.ASSETS.fetch(new Request(imgUrl, { method: 'HEAD' }));
    if (!head.ok) imgUrl = new URL('/og/home.jpg', base).href;
  }
  const tags = `<link rel="canonical" href="${attr(canon)}"><meta property="og:url" content="${attr(canon)}"><meta property="og:title" content="${attr(title)}">${desc ? `<meta property="og:description" content="${attr(desc)}"><meta name="description" content="${attr(desc)}"><meta name="twitter:description" content="${attr(desc)}">` : ''}<meta property="og:image" content="${attr(imgUrl)}"><meta name="twitter:title" content="${attr(title)}"><meta name="twitter:image" content="${attr(imgUrl)}">`;
  const drop = desc ? 'meta[property="og:title"],meta[property="og:image"],meta[property="og:url"],meta[name="twitter:title"],meta[name="twitter:image"],meta[property="og:description"],meta[name="description"],meta[name="twitter:description"],link[rel="canonical"]' : 'meta[property="og:title"],meta[property="og:image"],meta[property="og:url"],meta[name="twitter:title"],meta[name="twitter:image"],link[rel="canonical"]';
  const out = new HTMLRewriter()
    .on('title', { element(el) { el.setInnerContent(title); } })
    .on(drop, { element(el) { el.remove(); } })
    .on('head', { element(el) { el.append(tags, { html: true }); } })
    .transform(page);
  const h = new Headers(out.headers); h.set('cache-control', 'public, max-age=60, must-revalidate'); h.set('x-robots-tag', 'noindex'); h.delete('content-length'); h.delete('etag');
  return new Response(out.body, { status: 200, headers: h });
}
async function sitemap(env, request) {
  const base = new URL('/', request.url);
  const d = await data(env, base);
  const u = (p) => `<url><loc>${esc(new URL('/' + encodeURIComponent(p), base).href)}</loc></url>`;
  const body = `<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>${esc(base.href)}</loc></url>${['owners', 'map', 'council', 'lobbying', 'money', 'about'].map(u).join('')}${d.entities.filter((e) => !e.id.startsWith('o-')).map((e) => u(e.s || e.id)).join('')}</urlset>`;
  return new Response(body, { headers: { 'content-type': 'application/xml; charset=utf-8', 'cache-control': 'public, max-age=3600' } });
}

const ROLES = ['Journalist or researcher', 'Compliance or due diligence', 'Investor or analyst', 'Campaign, advocacy or non-profit', 'Government or procurement', 'Student or teacher', 'Curious citizen', 'Other'];
async function waitlist(request, env) {
  let b; try { b = await request.json(); } catch { return json({ error: 'bad_request' }, 400); }
  const email = String(b.email || '').trim().toLowerCase().slice(0, 254);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return json({ error: 'email' }, 400);
  if (b.website) return json({ ok: true });
  const role = ROLES.includes(b.role) ? b.role : 'Other';
  const use = String(b.use || '').trim().slice(0, 600), org = String(b.org || '').trim().slice(0, 120);
  const day = new Date().toISOString().slice(0, 10), ip = request.headers.get('cf-connecting-ip') || '';
  const h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(ip + day)))].slice(0, 8).map((x) => x.toString(16).padStart(2, '0')).join('');
  await env.DB.prepare('CREATE TABLE IF NOT EXISTS waitlist(email TEXT PRIMARY KEY, role TEXT, use TEXT, org TEXT, at TEXT, k TEXT)').run();
  const n = await env.DB.prepare('SELECT COUNT(*) AS n FROM waitlist WHERE k=?').bind(h).first();
  if ((n?.n || 0) >= 5) return json({ error: 'limit' }, 429);
  await env.DB.prepare('INSERT INTO waitlist(email,role,use,org,at,k) VALUES(?,?,?,?,?,?) ON CONFLICT(email) DO UPDATE SET role=excluded.role,use=excluded.use,org=excluded.org').bind(email, role, use, org, new Date().toISOString(), h).run();
  return json({ ok: true });
}
async function adminWaitlist(request, env) {
  if (!isAdmin(request, env)) return json({ error: 'unauthorized' }, 401);
  await env.DB.prepare('CREATE TABLE IF NOT EXISTS waitlist(email TEXT PRIMARY KEY, role TEXT, use TEXT, org TEXT, at TEXT, k TEXT)').run();
  const { results } = await env.DB.prepare('SELECT email,role,use,org,at FROM waitlist ORDER BY at DESC').all();
  return json({ n: results.length, results });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.hostname === 'worldview.rostralabs.app') {
      const to = 'https://worldview.rostrata.app' + url.pathname + url.search;
      return Response.redirect(to, request.method === 'GET' || request.method === 'HEAD' ? 301 : 308);
    }
    const p = url.pathname;
    if (p === '/api/status') return json({ lookups: !!env.ANTHROPIC_API_KEY });
    if (p === '/api/research' && request.method === 'GET') return approved(env);
    if (p === '/api/lookup' && request.method === 'POST') return lookup(request, env, ctx);
    if (p === '/api/waitlist' && request.method === 'POST') return waitlist(request, env);
    if (p === '/api/admin/waitlist' && request.method === 'GET') return adminWaitlist(request, env);
    if (p === '/api/admin/lookups' && request.method === 'GET') return adminList(request, env);
    if (p === '/api/admin/approve' && request.method === 'POST') return adminSet(request, env, 'approved');
    if (p === '/api/admin/reject' && request.method === 'POST') return adminSet(request, env, 'rejected');
    if (p === '/admin' || p === '/admin/') return new Response(ADMIN_PAGE, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
    if (p.startsWith('/o/')) return Response.redirect(new URL('/' + p.slice(3).replace(/\/$/, ''), url).href, 301);
    if (p.startsWith('/api/')) return json({ error: 'not_found' }, 404);
    if (p === '/sitemap.xml') return sitemap(env, request);
    // Quiet beta: pages carry noindex (meta tag in site/index.html and the x-robots-tag header below). To launch, remove both.
    if (p === '/robots.txt') return new Response(`User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /admin\nSitemap: ${new URL('/sitemap.xml', url).href}\n`, { headers: { 'content-type': 'text/plain' } });
    if ((request.method === 'GET' || request.method === 'HEAD') && /^\/[^/.]*\/?$/.test(p)) return page(request, env, decodeURIComponent(p.slice(1)).replace(/\/$/, ''));
    return env.ASSETS.fetch(request);
  },
};
