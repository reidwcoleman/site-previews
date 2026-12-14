#!/usr/bin/env python3
"""Batch 2 outreach: writes emails2.json, one email per batch-2 lead, from reidwcoleman@gmail.com."""
import json, pathlib
from gen2 import L2
ROOT=pathlib.Path(__file__).parent; O=json.load(open(ROOT/"offer.json"))
BASE="https://reidwcoleman.github.io/site-previews"
ADDRESS=O.get("address","{ADDRESS}")
out=[]
TOP=sorted(L2,key=lambda b:-b['reviews'])
for b in TOP:
    nm=b.get("name_email") or (b["short"] if len(b["name"])>34 else b["name"].replace(", LLC","").replace(" LLC","").replace(" LLC.","").rstrip("."))
    gap=b.get("gap") or ("I noticed your Facebook page is the only website on your Google listing, so I built you a real one to check out:" if b["why"]=="fb" else "I noticed you don't have a website yet, so I built you one to check out:")
    body=f"""Hi there,

My name is Reid. I came across {nm} on Google Maps and liked seeing {b['hook']}. {gap}

{BASE}/{b['slug']}/

It already has your services, hours, a map and a {'booking' if b['cat'] in ('groom','board','detail') else 'service request' if b['cat']=='mech' else 'quote request'} form, and it works great on phones. The photos are samples until yours go in.

If you'd like to keep it, it's ${O['price']} a month with no setup fee and no contract. That covers the site on your own web address, hosting, any changes you ask for, and keeping your Google listing up to date. There's a "Make it mine" button at the bottom of the page, or you can just reply here.

Want different wording, colors or photos first? Tell me and I'll change it for free.

Thanks,
Reid Coleman
{O['contact']}

{ADDRESS}
If you'd rather not hear from me, just reply "no thanks" and I won't email you again."""
    out.append(dict(to=b["email"],subject=f"I made a website for {nm}",body=body,slug=b["slug"],name=b["name"]))
json.dump(out[:50],open(ROOT/"emails2.json","w"),indent=1,ensure_ascii=False); json.dump(out[50:],open(ROOT/"emails3.json","w"),indent=1,ensure_ascii=False)
if __name__=="__main__": print(len(out)); print(out[0]["subject"]); print(out[0]["body"])
