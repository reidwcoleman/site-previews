import fs from 'fs'; import { createRequire } from 'module'; const require=createRequire(import.meta.url);
const { chromium } = require('/Users/reidcoleman/PolyTrackBot/node_modules/playwright');
const recs=fs.readFileSync('leads2.jsonl','utf8').split('\n').filter(Boolean).map(l=>JSON.parse(l)).filter(r=>Array.isArray(r.reviews));
const out={};
const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
const p=await (await b.newContext({locale:'en-US',viewport:{width:1280,height:900}})).newPage();
for (const q of [...new Set(recs.map(r=>r.query))]){
  await p.goto('https://www.google.com/maps/search/'+encodeURIComponent(q)+'?hl=en',{waitUntil:'domcontentloaded'});
  await p.waitForSelector('div[role=feed]',{timeout:12000}).catch(()=>{});
  const rows=await p.evaluate(async()=>{const f=document.querySelector('div[role=feed]');if(!f)return[];for(let i=0;i<8;i++){f.scrollTo(0,f.scrollHeight);await new Promise(r=>setTimeout(r,1200));if(/end of the list/i.test(f.innerText))break;}
    return [...f.querySelectorAll('div.Nv2PK')].map(c=>[c.querySelector('a.hfpxzc')?.getAttribute('aria-label'),parseInt((c.querySelector('span.UY7F9')?.textContent||'0').replace(/\D/g,''))])});
  for (const r of recs.filter(r=>r.query===q)){ const m=rows.find(x=>x[0]===r.name); out[r.email]=m?m[1]:0; console.log(r.name,out[r.email]); }
}
fs.writeFileSync('counts.json',JSON.stringify(out,null,1)); await b.close();
