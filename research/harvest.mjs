// Lead research: Maps search -> candidates without a real website -> Facebook page -> email -> Maps place details.
// usage: node harvest.mjs queries.txt out.jsonl [workers]
import fs from 'fs';
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require('/Users/reidcoleman/PolyTrackBot/node_modules/playwright');
const [,, qfile, outFile, W='3'] = process.argv;
const queries = fs.readFileSync(qfile,'utf8').split('\n').map(s=>s.trim()).filter(Boolean);
const seen = new Set();
if (fs.existsSync(outFile)) for (const l of fs.readFileSync(outFile,'utf8').split('\n').filter(Boolean)) { const j=JSON.parse(l); seen.add(j.name+'|'+j.town); if(j.email) seen.add(j.email.toLowerCase()); }
for (const b of JSON.parse(fs.readFileSync(new URL('../leads.json', import.meta.url)))) seen.add(b.email.toLowerCase());
const EM=/[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.(com|net|org|us|biz|co)\b/g;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const log=(...a)=>console.log(new Date().toISOString().slice(11,19),...a);
const browser = await chromium.launch({ headless: true, executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' });
const ctx = await browser.newContext({ locale:'en-US', viewport:{width:1280,height:900}, userAgent:'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36' });

async function mapsList(page,q){
  await page.goto('https://www.google.com/maps/search/'+encodeURIComponent(q)+'?hl=en',{waitUntil:'domcontentloaded'});
  try { await page.waitForSelector('div[role=feed]',{timeout:12000}); } catch { log('NOFEED',q,await page.title()); return []; }
  return page.evaluate(async()=>{const f=document.querySelector('div[role=feed]');for(let i=0;i<8;i++){f.scrollTo(0,f.scrollHeight);await new Promise(r=>setTimeout(r,1200));if(/end of the list/i.test(f.innerText))break;}
    return [...f.querySelectorAll('div.Nv2PK')].map(c=>{const a=c.querySelector('a.hfpxzc');const w=[...c.querySelectorAll('a')].find(x=>x.dataset.value==='Website'||/website/i.test(x.getAttribute('aria-label')||''));const r=c.querySelector('span.MW4etd');const n=c.querySelector('span.UY7F9');
      return {name:a&&a.getAttribute('aria-label'),href:a&&a.href,rating:r?parseFloat(r.textContent):0,reviews:n?parseInt(n.textContent.replace(/\D/g,'')):0,web:w?w.href:''}});});
}
async function findFb(page,name,town){
  await page.goto('https://html.duckduckgo.com/html/?q='+encodeURIComponent(`"${name}" ${town} facebook`),{waitUntil:'domcontentloaded'});
  const links = await page.evaluate(()=>[...document.querySelectorAll('a.result__a')].map(a=>{try{const u=new URL(a.href);return decodeURIComponent(u.searchParams.get('uddg')||a.href)}catch{return a.href}}));
  return links.find(h=>/^https:\/\/(www\.|m\.)?facebook\.com\/(?!groups|events|marketplace|public|watch|.*\/posts\/)/.test(h))||'';
}
async function fbInfo(page,url){
  await page.goto(url,{waitUntil:'domcontentloaded'}); await sleep(3000);
  const t = await page.evaluate(()=>document.body.innerText);
  const m = t.indexOf('Intro'); const intro = m>=0 ? t.slice(m, m+900) : '';
  const emails=[...new Set((intro.match(EM)||[]))];
  return { fbUrl: page.url(), emails, intro: intro.replace(/\n+/g,' | ').slice(0,700), unavailable:/isn't available/.test(t) };
}
async function place(page,href){
  await page.goto(href+(href.includes('?')?'&':'?')+'hl=en',{waitUntil:'domcontentloaded'});
  await page.waitForSelector('h1',{timeout:12000}).catch(()=>{}); await sleep(1500);
  const base = await page.evaluate(()=>{const g=s=>document.querySelector(s);const al=s=>{const e=g(s);return e?(e.getAttribute('aria-label')||'').replace(/^[^:]+:\s*/,''):''};
    const hrs=[...document.querySelectorAll('table tr')].map(r=>r.innerText.replace(/\s+/g,' ').trim()).filter(x=>/day/.test(x));
    return {title:g('h1')?.innerText||'',cat:g('button.DkEaL')?.innerText||'',addr:al('button[data-item-id="address"]'),phone:al('button[data-item-id^="phone"]'),hours:hrs,
      hoursLabel:[...document.querySelectorAll('[aria-label]')].map(e=>e.getAttribute('aria-label')).find(a=>/Monday|Sunday/.test(a)&&/AM|PM|Closed|24 hours/.test(a))||'',
      about:[...document.querySelectorAll('div.PYvSYb, div.WeS02d')].map(e=>e.innerText).join(' ').slice(0,400)};});
  // reviews tab
  const tab = page.locator('button[role=tab]:has-text("Reviews")').first();
  let reviews=[], topics=[];
  if (await tab.count()) { await tab.click().catch(()=>{}); await sleep(2200);
    await page.evaluate(async()=>{const s=document.querySelector('div.m6QErb.DxyBCb');if(s)for(let i=0;i<3;i++){s.scrollBy(0,3000);await new Promise(r=>setTimeout(r,900));}});
    await page.evaluate(()=>document.querySelectorAll('button.w8nwRe').forEach(b=>b.click())); await sleep(500);
    reviews = await page.evaluate(()=>[...document.querySelectorAll('div.jftiEf')].map(r=>({s:r.querySelector('span.kvMYJc')?.getAttribute('aria-label')||'',t:(r.querySelector('span.wiI7pd')?.innerText||'').slice(0,600),w:r.querySelector('span.rsqaWe')?.innerText||''})).filter(r=>r.t).slice(0,14));
    topics = await page.evaluate(()=>[...document.querySelectorAll('button[aria-label*="mentioned in"]')].map(b=>b.getAttribute('aria-label')).slice(0,10));
  }
  return {...base, revs: reviews, topics};
}

let qi=0, found=0;
async function worker(id){
  const page = await ctx.newPage();
  while (qi < queries.length && found < +(process.env.MAX||60)) {
    const q = queries[qi++]; const town = q.split(' in ')[1]||'';
    let list=[]; try { list = await mapsList(page,q); } catch(e){ log('ERR list',q,e.message); continue; }
    const cands = list.filter(c=>c.name && c.rating>=4.6 && c.reviews>=8 && /facebook\.com/.test(c.web) && !seen.has(c.name+'|'+town));
    log(`[${id}] ${q}: ${list.length} cards, ${cands.length} candidates`);
    for (const c of cands) {
      seen.add(c.name+'|'+town);
      try {
        let fb = /facebook\.com/.test(c.web) ? c.web : await findFb(page,c.name,town);
        if (!fb) { log('  no fb:',c.name); continue; }
        const info = await fbInfo(page,fb);
        const email = info.emails.find(e=>!seen.has(e.toLowerCase()));
        if (!email) { log('  no email:',c.name,fb); continue; }
        seen.add(email.toLowerCase());
        const p = await place(page,c.href);
        const rec = {query:q,town,name:c.name,rating:c.rating,reviews:c.reviews,why:c.web?'fb':'none',email,...info,...p,maps:c.href};
        fs.appendFileSync(outFile, JSON.stringify(rec)+'\n'); found++;
        log(`  + ${c.name} <${email}> (${found})`);
      } catch(e){ log('  ERR',c.name,e.message.slice(0,120)); }
    }
  }
  await page.close();
}
await Promise.all(Array.from({length:+W},(_,i)=>worker(i)));
log('done, found',found); await browser.close();
