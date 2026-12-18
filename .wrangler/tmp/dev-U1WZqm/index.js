var __defProp = Object.defineProperty;
var __name = (target, value) => __defProp(target, "name", { value, configurable: true });

// worker/index.js
var json = /* @__PURE__ */ __name((data2, status = 200, extra = {}) => new Response(JSON.stringify(data2), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...extra } }), "json");
var norm = /* @__PURE__ */ __name((x) => String(x || "").toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/&/g, " and ").replace(/[’'`.,()®™]/g, "").replace(/\b(the|inc|incorporated|corp|corporation|co|company|plc|llc|ltd|limited|sa|ag|nv|se|holdings?)\b/g, " ").replace(/[^a-z0-9]+/g, " ").trim(), "norm");
var slug = /* @__PURE__ */ __name((x) => norm(x).replace(/ /g, "-").slice(0, 48) || "item", "slug");
var today = /* @__PURE__ */ __name(() => (/* @__PURE__ */ new Date()).toISOString().slice(0, 10), "today");
function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}
__name(esc, "esc");
function timingSafeEqual(a, b) {
  const x = new TextEncoder().encode(String(a)), y = new TextEncoder().encode(String(b));
  if (x.length !== y.length) return false;
  let d = 0;
  for (let i = 0; i < x.length; i++) d |= x[i] ^ y[i];
  return d === 0;
}
__name(timingSafeEqual, "timingSafeEqual");
function isAdmin(request, env) {
  if (!env.ADMIN_TOKEN) return false;
  const h = request.headers.get("authorization") || "";
  const tok = h.startsWith("Bearer ") ? h.slice(7) : "";
  return tok && timingSafeEqual(tok, env.ADMIN_TOKEN);
}
__name(isAdmin, "isAdmin");
async function knownList(env, request) {
  const r = await env.ASSETS.fetch(new URL("/data.json", request.url));
  const d = await r.json();
  return d.entities.filter((e) => e.type !== "person" && e.type !== "brand" && !e.id.startsWith("o-")).map((e) => e.id + ": " + e.name).join("\n");
}
__name(knownList, "knownList");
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
__name(prompt, "prompt");
function trimRaw(raw) {
  const s = /* @__PURE__ */ __name((v, n) => String(v ?? "").slice(0, n), "s");
  return {
    found: true,
    product: s(raw.product, 80),
    entities: (Array.isArray(raw.entities) ? raw.entities : []).slice(0, 16).map((x) => ({ key: s(x?.key, 60), id: s(x?.id, 60), name: s(x?.name, 80), type: s(x?.type, 12), note: s(x?.note, 240) })),
    links: (Array.isArray(raw.links) ? raw.links : []).slice(0, 24).map((l) => ({
      from: s(l?.from, 80),
      to: s(l?.to, 80),
      kind: s(l?.kind, 8),
      pct: l?.pct == null ? null : Number(l.pct),
      note: s(l?.note, 200),
      asOf: s(l?.asOf, 40),
      sourceUrl: s(l?.sourceUrl, 600),
      sourceTitle: s(l?.sourceTitle, 120)
    }))
  };
}
__name(trimRaw, "trimRaw");
function extractJson(text) {
  const a = text.indexOf("{"), b = text.lastIndexOf("}");
  if (a < 0 || b <= a) return null;
  try {
    return JSON.parse(text.slice(a, b + 1));
  } catch {
    return null;
  }
}
__name(extractJson, "extractJson");
async function askClaude(env, content) {
  const messages = [{ role: "user", content }];
  let text = "";
  for (let turn = 0; turn < 4; turn++) {
    const r = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({
        model: env.MODEL || "claude-sonnet-5-5",
        max_tokens: 4e3,
        tools: [{ type: "web_search_20250305", name: "web_search", max_uses: 8 }],
        messages
      })
    });
    if (!r.ok) throw new Error("anthropic " + r.status + " " + (await r.text()).slice(0, 300));
    const m = await r.json();
    text += (m.content || []).filter((b) => b.type === "text").map((b) => b.text).join("");
    if (m.stop_reason !== "pause_turn") break;
    messages.push({ role: "assistant", content: m.content });
  }
  return text;
}
__name(askClaude, "askClaude");
async function lookup(request, env, ctx) {
  if (!env.ANTHROPIC_API_KEY) return json({ error: "not_configured" }, 503);
  let body;
  try {
    body = await request.json();
  } catch {
    return json({ error: "bad_request" }, 400);
  }
  const q = String(body?.q || "").trim().slice(0, 80);
  if (q.length < 2) return json({ error: "bad_request" }, 400);
  const qn = norm(q);
  const prior = await env.DB.prepare("SELECT rid,q,at,summary,raw,status FROM lookups WHERE qn=? AND status!='rejected' ORDER BY at DESC LIMIT 1").bind(qn).first();
  if (prior) return json({ rid: prior.rid, q: prior.q, at: prior.at, summary: prior.summary, raw: JSON.parse(prior.raw), status: prior.status, reused: true });
  const ip = request.headers.get("cf-connecting-ip") || "unknown";
  const day = today();
  const all = await env.DB.prepare("SELECT COALESCE(SUM(n),0) AS n FROM usage WHERE day=?").bind(day).first();
  const mine = await env.DB.prepare("SELECT n FROM usage WHERE day=? AND ip=?").bind(day, ip).first();
  if ((all?.n || 0) >= Number(env.DAILY_LIMIT || 40)) return json({ error: "daily_limit" }, 429);
  if ((mine?.n || 0) >= Number(env.IP_LIMIT || 3)) return json({ error: "visitor_limit" }, 429);
  await env.DB.prepare("INSERT INTO usage(day,ip,n) VALUES(?,?,1) ON CONFLICT(day,ip) DO UPDATE SET n=n+1").bind(day, ip).run();
  let raw;
  try {
    raw = extractJson(await askClaude(env, prompt(q, await knownList(env, request))));
  } catch (e) {
    console.error(e);
    return json({ error: "upstream_error" }, 502);
  }
  if (!raw || raw.found !== true) return json({ found: false, reason: String(raw?.reason || "").slice(0, 200) });
  const rec = { rid: (slug(q) + "-" + Date.now().toString(36)).slice(0, 90), q, at: (/* @__PURE__ */ new Date()).toISOString(), summary: String(raw.summary || "").slice(0, 300), raw: trimRaw(raw), status: "pending" };
  await env.DB.prepare("INSERT INTO lookups(rid,q,qn,at,summary,raw,status,ip) VALUES(?,?,?,?,?,?,?,?)").bind(rec.rid, rec.q, qn, rec.at, rec.summary, JSON.stringify(rec.raw), "pending", ip).run();
  return json(rec);
}
__name(lookup, "lookup");
async function approved(env) {
  const { results } = await env.DB.prepare("SELECT rid,q,at,summary,raw FROM lookups WHERE status='approved' ORDER BY at DESC LIMIT 300").all();
  return json(results.map((r) => ({ ...r, raw: JSON.parse(r.raw) })), 200, { "cache-control": "public, max-age=60" });
}
__name(approved, "approved");
async function adminList(request, env) {
  if (!isAdmin(request, env)) return json({ error: "unauthorized" }, 401);
  const { results } = await env.DB.prepare("SELECT rid,q,at,summary,raw,status FROM lookups ORDER BY at DESC LIMIT 200").all();
  return json(results.map((r) => ({ ...r, raw: JSON.parse(r.raw) })));
}
__name(adminList, "adminList");
async function adminSet(request, env, status) {
  if (!isAdmin(request, env)) return json({ error: "unauthorized" }, 401);
  const { rid } = await request.json().catch(() => ({}));
  if (!rid) return json({ error: "bad_request" }, 400);
  await env.DB.prepare("UPDATE lookups SET status=? WHERE rid=?").bind(status, String(rid)).run();
  return json({ ok: true });
}
__name(adminSet, "adminSet");
var ADMIN_PAGE = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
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
 L.innerHTML=xs.length?xs.map(x=>{const ents=Object.fromEntries((x.raw.entities||[]).map(e=>[e.key||e.id||e.name,e.name]));return '<div class="c"><h2>'+esc(x.q)+'<span class="st">'+esc(x.status)+'</span></h2><p class="m">'+esc(new Date(x.at).toLocaleString())+'</p><p>'+esc(x.summary)+'</p><ul>'+(x.raw.links||[]).map(l=>'<li>'+esc(ents[l.from]||l.from)+' \u2192 '+esc(ents[l.to]||l.to)+' ('+esc(l.kind)+(l.pct!=null?' '+esc(l.pct)+'%':'')+') '+(/^https:\\/\\//.test(l.sourceUrl)?'<a href="'+esc(l.sourceUrl)+'" target="_blank" rel="noopener">'+esc(l.sourceTitle||'source')+'</a>':'no source')+'</li>').join('')+'</ul>'+(x.status!=='approved'?'<button class="ok" data-a="approve" data-r="'+esc(x.rid)+'">Approve</button> ':'')+(x.status!=='rejected'?'<button data-a="reject" data-r="'+esc(x.rid)+'">Reject</button>':'')+'</div>'}).join(''):'<p>Nothing to review yet.</p>'}
document.getElementById('f').addEventListener('submit',e=>{e.preventDefault();tok=document.getElementById('t').value;try{sessionStorage.setItem('wvtok',tok)}catch(e){}load()});
L.addEventListener('click',async e=>{const b=e.target.closest('[data-a]');if(!b)return;b.disabled=true;await fetch('/api/admin/'+b.dataset.a,{method:'POST',headers:{authorization:'Bearer '+tok,'content-type':'application/json'},body:JSON.stringify({rid:b.dataset.r})});load()});
load()}<\/script></body></html>`;
var DATA = null;
var attr = /* @__PURE__ */ __name((s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]), "attr");
var SPECIAL = {
  council: ["The council \xB7 Worldview", "If everyone who sits on the boards of two or more of the world\u2019s biggest companies met in one room.", "council"],
  map: ["The map \xB7 Worldview", "Every company, owner and board tie in one moving picture, including the ownership nobody has named.", "home"],
  about: ["How Worldview works", "What control means, where every figure comes from, and what the labels mean.", "home"]
};
async function data(env, base) {
  if (!DATA) DATA = await (await env.ASSETS.fetch(new URL("/data.json", base))).json();
  return DATA;
}
__name(data, "data");
function describe(e) {
  if (e.type === "politician") return [`${e.name} \xB7 Worldview`, `Which company PACs gave to ${e.name}\u2019s campaign, from Federal Election Commission filings.`];
  if (e.type === "person") return [`${e.name} \xB7 Worldview`, `${e.name}\u2019s board seats and roles, and the companies they connect.`];
  if (["family", "state", "trust", "crowd"].includes(e.type) || e.type === "financial") return [`What does ${e.name} own? \xB7 Worldview`, `Everything ${e.name} owns or controls, traced through filings.`];
  return [`Who owns ${e.name}? \xB7 Worldview`, `Follow ${e.name} up the chain to whoever is really in charge, with the filing behind every step.`];
}
__name(describe, "describe");
async function page(request, env, id) {
  const base = new URL("/", request.url);
  const page2 = await env.ASSETS.fetch(new Request(base.href));
  let title = "Worldview \xB7 See who owns your world", desc = null, img = "home", canon = base.href;
  if (id) {
    const d = await data(env, base);
    const sp = SPECIAL[id];
    const e = sp ? null : d.entities.find((x) => x.s === id) || d.entities.find((x) => x.id === id);
    if (!sp && !e) return Response.redirect(base.href, 302);
    if (e && e.s && e.s !== id) return Response.redirect(new URL("/" + encodeURIComponent(e.s), base).href, 301);
    if (sp) [title, desc, img] = sp;
    else {
      [title, desc] = describe(e);
      img = e.id;
    }
    canon = new URL("/" + encodeURIComponent(id), base).href;
  }
  let imgUrl = new URL("/og/" + encodeURIComponent(img) + ".jpg", base).href;
  if (img !== "home") {
    const head = await env.ASSETS.fetch(new Request(imgUrl, { method: "HEAD" }));
    if (!head.ok) imgUrl = new URL("/og/home.jpg", base).href;
  }
  const tags = `<link rel="canonical" href="${attr(canon)}"><meta property="og:url" content="${attr(canon)}"><meta property="og:title" content="${attr(title)}">${desc ? `<meta property="og:description" content="${attr(desc)}"><meta name="description" content="${attr(desc)}"><meta name="twitter:description" content="${attr(desc)}">` : ""}<meta property="og:image" content="${attr(imgUrl)}"><meta name="twitter:title" content="${attr(title)}"><meta name="twitter:image" content="${attr(imgUrl)}">`;
  const drop = desc ? 'meta[property="og:title"],meta[property="og:image"],meta[property="og:url"],meta[name="twitter:title"],meta[name="twitter:image"],meta[property="og:description"],meta[name="description"],meta[name="twitter:description"],link[rel="canonical"]' : 'meta[property="og:title"],meta[property="og:image"],meta[property="og:url"],meta[name="twitter:title"],meta[name="twitter:image"],link[rel="canonical"]';
  const out = new HTMLRewriter().on("title", { element(el) {
    el.setInnerContent(title);
  } }).on(drop, { element(el) {
    el.remove();
  } }).on("head", { element(el) {
    el.append(tags, { html: true });
  } }).transform(page2);
  const h = new Headers(out.headers);
  h.set("cache-control", "public, max-age=600");
  h.delete("content-length");
  h.delete("etag");
  return new Response(out.body, { status: 200, headers: h });
}
__name(page, "page");
async function sitemap(env, request) {
  const base = new URL("/", request.url);
  const d = await data(env, base);
  const u = /* @__PURE__ */ __name((p) => `<url><loc>${esc(new URL("/" + encodeURIComponent(p), base).href)}</loc></url>`, "u");
  const body = `<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>${esc(base.href)}</loc></url>${["map", "council", "about"].map(u).join("")}${d.entities.filter((e) => !e.id.startsWith("o-")).map((e) => u(e.s || e.id)).join("")}</urlset>`;
  return new Response(body, { headers: { "content-type": "application/xml; charset=utf-8", "cache-control": "public, max-age=3600" } });
}
__name(sitemap, "sitemap");
var worker_default = {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const p = url.pathname;
    if (p === "/api/status") return json({ lookups: !!env.ANTHROPIC_API_KEY });
    if (p === "/api/research" && request.method === "GET") return approved(env);
    if (p === "/api/lookup" && request.method === "POST") return lookup(request, env, ctx);
    if (p === "/api/admin/lookups" && request.method === "GET") return adminList(request, env);
    if (p === "/api/admin/approve" && request.method === "POST") return adminSet(request, env, "approved");
    if (p === "/api/admin/reject" && request.method === "POST") return adminSet(request, env, "rejected");
    if (p === "/admin" || p === "/admin/") return new Response(ADMIN_PAGE, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });
    if (p.startsWith("/o/")) return Response.redirect(new URL("/" + p.slice(3).replace(/\/$/, ""), url).href, 301);
    if (p.startsWith("/api/")) return json({ error: "not_found" }, 404);
    if (p === "/sitemap.xml") return sitemap(env, request);
    if (p === "/robots.txt") return new Response(`User-agent: *
Allow: /
Disallow: /api/
Disallow: /admin
Sitemap: ${new URL("/sitemap.xml", url).href}
`, { headers: { "content-type": "text/plain" } });
    if ((request.method === "GET" || request.method === "HEAD") && /^\/[^/.]*\/?$/.test(p)) return page(request, env, decodeURIComponent(p.slice(1)).replace(/\/$/, ""));
    return env.ASSETS.fetch(request);
  }
};

// ../../../tmp/claude-0/s/838191593576/scratchpad/wr/node_modules/wrangler/templates/middleware/middleware-ensure-req-body-drained.ts
var drainBody = /* @__PURE__ */ __name(async (request, env, _ctx, middlewareCtx) => {
  try {
    return await middlewareCtx.next(request, env);
  } finally {
    try {
      if (request.body !== null && !request.bodyUsed) {
        const reader = request.body.getReader();
        while (!(await reader.read()).done) {
        }
      }
    } catch (e) {
      console.error("Failed to drain the unused request body.", e);
    }
  }
}, "drainBody");
var middleware_ensure_req_body_drained_default = drainBody;

// ../../../tmp/claude-0/s/838191593576/scratchpad/wr/node_modules/wrangler/templates/middleware/middleware-miniflare3-json-error.ts
function reduceError(e) {
  return {
    name: e?.name,
    message: e?.message ?? String(e),
    stack: e?.stack,
    cause: e?.cause === void 0 ? void 0 : reduceError(e.cause)
  };
}
__name(reduceError, "reduceError");
var jsonError = /* @__PURE__ */ __name(async (request, env, _ctx, middlewareCtx) => {
  try {
    return await middlewareCtx.next(request, env);
  } catch (e) {
    const error = reduceError(e);
    return Response.json(error, {
      status: 500,
      headers: { "MF-Experimental-Error-Stack": "true" }
    });
  }
}, "jsonError");
var middleware_miniflare3_json_error_default = jsonError;

// .wrangler/tmp/bundle-mkbv5S/middleware-insertion-facade.js
var __INTERNAL_WRANGLER_MIDDLEWARE__ = [
  middleware_ensure_req_body_drained_default,
  middleware_miniflare3_json_error_default
];
var middleware_insertion_facade_default = worker_default;

// ../../../tmp/claude-0/s/838191593576/scratchpad/wr/node_modules/wrangler/templates/middleware/common.ts
var __facade_middleware__ = [];
function __facade_register__(...args) {
  __facade_middleware__.push(...args.flat());
}
__name(__facade_register__, "__facade_register__");
function __facade_invokeChain__(request, env, ctx, dispatch, middlewareChain) {
  const [head, ...tail] = middlewareChain;
  const middlewareCtx = {
    dispatch,
    next(newRequest, newEnv) {
      return __facade_invokeChain__(newRequest, newEnv, ctx, dispatch, tail);
    }
  };
  return head(request, env, ctx, middlewareCtx);
}
__name(__facade_invokeChain__, "__facade_invokeChain__");
function __facade_invoke__(request, env, ctx, dispatch, finalMiddleware) {
  return __facade_invokeChain__(request, env, ctx, dispatch, [
    ...__facade_middleware__,
    finalMiddleware
  ]);
}
__name(__facade_invoke__, "__facade_invoke__");

// .wrangler/tmp/bundle-mkbv5S/middleware-loader.entry.ts
var __Facade_ScheduledController__ = class ___Facade_ScheduledController__ {
  constructor(scheduledTime, cron, noRetry) {
    this.scheduledTime = scheduledTime;
    this.cron = cron;
    this.#noRetry = noRetry;
  }
  static {
    __name(this, "__Facade_ScheduledController__");
  }
  #noRetry;
  noRetry() {
    if (!(this instanceof ___Facade_ScheduledController__)) {
      throw new TypeError("Illegal invocation");
    }
    this.#noRetry();
  }
};
function wrapExportedHandler(worker) {
  if (__INTERNAL_WRANGLER_MIDDLEWARE__ === void 0 || __INTERNAL_WRANGLER_MIDDLEWARE__.length === 0) {
    return worker;
  }
  for (const middleware of __INTERNAL_WRANGLER_MIDDLEWARE__) {
    __facade_register__(middleware);
  }
  const fetchDispatcher = /* @__PURE__ */ __name(function(request, env, ctx) {
    if (worker.fetch === void 0) {
      throw new Error("Handler does not export a fetch() function.");
    }
    return worker.fetch(request, env, ctx);
  }, "fetchDispatcher");
  return {
    ...worker,
    fetch(request, env, ctx) {
      const dispatcher = /* @__PURE__ */ __name(function(type, init) {
        if (type === "scheduled" && worker.scheduled !== void 0) {
          const controller = new __Facade_ScheduledController__(
            Date.now(),
            init.cron ?? "",
            () => {
            }
          );
          return worker.scheduled(controller, env, ctx);
        }
      }, "dispatcher");
      return __facade_invoke__(request, env, ctx, dispatcher, fetchDispatcher);
    }
  };
}
__name(wrapExportedHandler, "wrapExportedHandler");
function wrapWorkerEntrypoint(klass) {
  if (__INTERNAL_WRANGLER_MIDDLEWARE__ === void 0 || __INTERNAL_WRANGLER_MIDDLEWARE__.length === 0) {
    return klass;
  }
  for (const middleware of __INTERNAL_WRANGLER_MIDDLEWARE__) {
    __facade_register__(middleware);
  }
  return class extends klass {
    #fetchDispatcher = /* @__PURE__ */ __name((request, env, ctx) => {
      this.env = env;
      this.ctx = ctx;
      if (super.fetch === void 0) {
        throw new Error("Entrypoint class does not define a fetch() function.");
      }
      return super.fetch(request);
    }, "#fetchDispatcher");
    #dispatcher = /* @__PURE__ */ __name((type, init) => {
      if (type === "scheduled" && super.scheduled !== void 0) {
        const controller = new __Facade_ScheduledController__(
          Date.now(),
          init.cron ?? "",
          () => {
          }
        );
        return super.scheduled(controller);
      }
    }, "#dispatcher");
    fetch(request) {
      return __facade_invoke__(
        request,
        this.env,
        this.ctx,
        this.#dispatcher,
        this.#fetchDispatcher
      );
    }
  };
}
__name(wrapWorkerEntrypoint, "wrapWorkerEntrypoint");
var WRAPPED_ENTRY;
if (typeof middleware_insertion_facade_default === "object") {
  WRAPPED_ENTRY = wrapExportedHandler(middleware_insertion_facade_default);
} else if (typeof middleware_insertion_facade_default === "function") {
  WRAPPED_ENTRY = wrapWorkerEntrypoint(middleware_insertion_facade_default);
}
var middleware_loader_entry_default = WRAPPED_ENTRY;
export {
  __INTERNAL_WRANGLER_MIDDLEWARE__,
  middleware_loader_entry_default as default
};
//# sourceMappingURL=index.js.map
