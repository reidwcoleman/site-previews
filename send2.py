#!/usr/bin/env python3
"""Send batch-2 emails from reidwcoleman@gmail.com (Gmail account u/0) through Octo, one at a time, logging to sent2.json.
usage: python3 send2.py [--limit N] [--gap SECONDS] [--dry]"""
import json, subprocess, sys, time, urllib.parse, pathlib, random
ROOT=pathlib.Path(__file__).parent
args=sys.argv[1:]; LIMIT=int(args[args.index("--limit")+1]) if "--limit" in args else 999; GAP=int(args[args.index("--gap")+1]) if "--gap" in args else 75; DRY="--dry" in args
E2=json.load(open(ROOT/"emails2.json")); SENT=json.load(open(ROOT/"sent2.json")) if (ROOT/"sent2.json").exists() else {}
assert all("{ADDRESS}" not in e["body"] for e in E2), "postal address missing"
def octo(steps):
    r=subprocess.run(["octo","do","gm",json.dumps(steps)],capture_output=True,text=True,timeout=120); return r.stdout+r.stderr
n=0
for e in E2:
    if e["to"].lower() in SENT or n>=LIMIT: continue
    url="https://mail.google.com/mail/u/0/?view=cm&fs=1&tf=1&to="+urllib.parse.quote(e["to"])+"&su="+urllib.parse.quote(e["subject"])+"&body="+urllib.parse.quote(e["body"])
    steps=[{"go":url},{"wait":"div[aria-label='Message Body']","timeout":20000},{"wait":1500},
      {"eval":"return [document.title, document.querySelector('input[name=subjectbox]')?.value, (document.querySelector(\"div[aria-label='Message Body']\")?.innerText||'').length, [...document.querySelectorAll('[email]')].map(x=>x.getAttribute('email')).join(',')].join(' | ')","as":"chk"}]
    if not DRY: steps+=[{"click":"div[role=button][aria-label^='Send']"},{"wait":{"text":"Message sent"},"timeout":20000}]
    out=octo(steps); ok=("Message sent" in out or "ERROR" not in out) and "reidwcoleman" in out
    print(e["to"], "OK" if ok else "CHECK", out.strip().replace("\n"," ")[:400], flush=True)
    if not ok: break
    if not DRY: SENT[e["to"].lower()]={"slug":e["slug"],"at":time.strftime("%Y-%m-%d %H:%M")}; json.dump(SENT,open(ROOT/"sent2.json","w"),indent=1)
    n+=1
    if not DRY and n<LIMIT: time.sleep(GAP+random.randint(0,30))
print("sent",n)
