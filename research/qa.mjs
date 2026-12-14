import fs from 'fs'; import { createRequire } from 'module'; const require=createRequire(import.meta.url);
const { chromium } = require('/Users/reidcoleman/PolyTrackBot/node_modules/playwright');
const slugs=process.argv.slice(2);
const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
const ctx=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:1});
const bad=new Set(); let probs=0;
await Promise.all([0,1,2,3].map(async w=>{ const p=await ctx.newPage(); const errs=[];
  p.on('console',m=>{if(m.type()==='error')errs.push(m.text().slice(0,120))}); p.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url().slice(0,100))});
  for(let i=w;i<slugs.length;i+=4){ const s=slugs[i]; errs.length=0;
    await p.goto('http://localhost:5311/'+s+'/',{waitUntil:'load'});
    await p.evaluate(async()=>{document.querySelectorAll('img').forEach(i=>i.loading='eager');for(let y=0;y<document.body.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}});
    await p.waitForTimeout(2500);
    const r=await p.evaluate(()=>{const vw=innerWidth;const imgs=[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.currentSrc||i.src);
      const over=[...document.querySelectorAll('h1,h2,h3,p,a,li,table')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.right>vw+2||r.left<-2)&&!e.closest('.gs,.deck,.strips,.row,.stack,.hov,.cards,.trio')}).slice(0,3).map(e=>e.tagName+':'+e.textContent.trim().slice(0,30));
      return {imgs,over,claim:!!document.querySelector('#claim'),h1:document.querySelector('h1')?.textContent}});
    const issues=[]; if(r.imgs.length)issues.push('broken imgs '+[...new Set(r.imgs.map(u=>u.match(/photo-[\w-]+/)?.[0]))].join(',')); if(r.over.length)issues.push('overflow '+r.over.join(' / ')); if(!r.claim)issues.push('no claim'); if(errs.length)issues.push('errors '+[...new Set(errs)].slice(0,3).join(' ; '));
    if(issues.length){probs++;console.log(s,'::',issues.join(' | '))}
  }}));
console.log('checked',slugs.length,'problem pages',probs); await b.close();
