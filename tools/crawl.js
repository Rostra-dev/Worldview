const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({...devices['iPhone 13'],deviceScaleFactor:1});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(/WVERR/.test(m.text()))errs.push(m.text().slice(0,300))});
await p.goto((process.env.WV_URL||'http://localhost:8788')+'/');await p.waitForTimeout(800);
const D=await p.evaluate(()=>fetch('/data.json').then(r=>r.json()));
const bad=[],wide=[],empty=[];
for(const e of D.entities){await p.evaluate(id=>go(id),e.id);await p.waitForTimeout(25);
 const r=await p.evaluate(()=>({h1:document.querySelector('h1')?.textContent||'',v:document.querySelector('.verdict')?.textContent||'',w:document.documentElement.scrollWidth,links:[...document.querySelectorAll('main a[href^="/"]')].map(a=>decodeURIComponent(a.getAttribute('href').slice(1))).filter(Boolean)}));
 if(r.h1!==e.name)bad.push(e.id+' h1='+r.h1);
 if(!r.v.trim())empty.push(e.id);
 if(r.w>390)wide.push(e.id+':'+r.w);
 for(const l of r.links) if(!D.entities.find(x=>x.s===l)&&!['about','map','council','owners','money','lobbying'].includes(l)&&!['cat-state','cat-family','cat-person','cat-widely','cat-untraced'].includes(l)) bad.push(e.id+' -> #'+l);
}
for(const pg of ['','owners','lobbying','money','council','about','map']){await p.goto((process.env.WV_URL||'http://localhost:8788')+'/'+pg);await p.waitForTimeout(2500);const h=await p.evaluate(()=>(document.querySelector('h1')||{}).textContent||'');if(!h.trim()||/didn’t load/.test(await p.evaluate(()=>document.body.innerText)))bad.push('page /'+pg+' did not render')}
console.log('entities',D.entities.length,'errors',errs.slice(0,5));console.log('bad',bad.slice(0,20));console.log('empty verdict',empty.length,empty.slice(0,30));console.log('wide',wide.slice(0,20));
await b.close();const fail=errs.length||bad.length||empty.length||wide.length;console.log(fail?'CRAWL FAILED':'CRAWL OK');process.exit(fail?1:0)})();
