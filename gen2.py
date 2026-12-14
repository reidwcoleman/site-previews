"""Batch 2: turn researched leads (research/leads2.jsonl) into site data L2 + art direction D2. Facts only from Maps/Facebook."""
import json, re, pathlib, hashlib
from cats import C, P, CATP, FONTS, LAYOUTS
ROOT=pathlib.Path(__file__).parent
OVR=json.load(open(ROOT/"copy2.json")) if (ROOT/"copy2.json").exists() else {}
ST={"AL":"Alabama","AR":"Arkansas","AZ":"Arizona","CA":"California","CO":"Colorado","GA":"Georgia","IA":"Iowa","ID":"Idaho","IL":"Illinois","IN":"Indiana","KS":"Kansas","KY":"Kentucky","LA":"Louisiana","MN":"Minnesota","MO":"Missouri","MS":"Mississippi","NC":"North Carolina","NE":"Nebraska","NM":"New Mexico","OH":"Ohio","OK":"Oklahoma","OR":"Oregon","SC":"South Carolina","TN":"Tennessee","TX":"Texas","VA":"Virginia","WA":"Washington","WV":"West Virginia"}
TZ={"AL":"America/Chicago","AR":"America/Chicago","AZ":"America/Phoenix","CA":"America/Los_Angeles","CO":"America/Denver","GA":"America/New_York","IA":"America/Chicago","ID":"America/Boise","IL":"America/Chicago","IN":"America/Indiana/Indianapolis","KS":"America/Chicago","KY":"America/Chicago","LA":"America/Chicago","MN":"America/Chicago","MO":"America/Chicago","MS":"America/Chicago","NC":"America/New_York","NE":"America/Chicago","NM":"America/Denver","OH":"America/New_York","OK":"America/Chicago","OR":"America/Los_Angeles","SC":"America/New_York","TN":"America/Chicago","TX":"America/Chicago","VA":"America/New_York","WA":"America/Los_Angeles","WV":"America/New_York"}
def catkey(r):
    c=(r.get("cat") or "").lower(); n=r["name"].lower(); q=r["query"]
    if re.search(r"board|kennel|day ?care|daycare",c+" "+n) and re.search(r"pet|dog|kennel",c+" "+n): return "board"
    if re.search(r"christmas|farm|nursery|feed store|laundry",c): return None
    for k,pat in [("groom",r"groom"),("tree",r"tree"),("lawn",r"lawn"),("landscape",r"landscap|gardener"),("pressure",r"pressure|power wash|washing service"),("paint",r"painter|painting"),("handy",r"handyman|handy"),("detail",r"detail"),("clean",r"cleaning|cleaner|janitorial|maid"),("fence",r"fence"),("concrete",r"concrete"),("junk",r"junk|rubbish|trash|hauling"),("mech",r"auto repair|mechanic|auto electric|car repair")]:
        if re.search(pat,c): return k
    return None
def mins(t):
    m=re.match(r"(\d+)(?::(\d+))?\s*(AM|PM)",t.replace(" "," ").strip())
    if not m: return None
    h=int(m[1])%12+(12 if m[3]=="PM" else 0); return h*60+int(m[2] or 0)
def hours(r):
    D=["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]; out=["call"]*7; got=0
    for row in r.get("hours") or []:
        row=row.replace("","").replace(" "," ")
        for i,d in enumerate(D):
            if row.startswith(d):
                v=row[len(d):].strip()
                if "Closed" in v: out[i]=None
                elif "24 hours" in v: out[i]=(0,1440)
                else:
                    a=v.split(",")[0].split("–")
                    if len(a)==2:
                        x,y=a; 
                        if not re.search("AM|PM",x): x+=(" PM" if "PM" in y and not ("12" in x[:2]) else " AM") if "PM" in y else " AM"
                        s,e=mins(x),mins(y)
                        if s is not None and e is not None: out[i]=(s,e if e>s else e+1440 if e!=0 else 1440); got+=1
    return out
def short(n):
    s=re.sub(r",?\s*(LLC|L\.L\.C\.|Inc\.?|Co\.?)$","",n).strip()
    s2=re.sub(r"\s*(Lawn Care|Lawn Service|Lawn & Landscaping|Landscaping|Tree Service|Tree Care|Pressure Washing|Power Washing|Painting|Handyman Services?|Grooming|Pet Parlor|Auto Repair.*|Concrete.*|Cleaning.*|Fence.*|Junk Removal|Detailing|Mobile Detailing|Services?|Salon).*$","",s,flags=re.I).strip(" &,-")
    return s2 if 2<len(s2)<=22 else s if len(s)<=22 else s.split()[0]
def slug(n): return re.sub(r"-+","-",re.sub(r"[^a-z0-9]+","-",re.sub(r"'","",n.lower()))).strip("-")[:48]
GENERIC={"job","house","work","service","price","yard","time","dog","dogs","car","people","business","company","customer service","staff","home","place","guys","team","prices"}
def topics(r):
    o=[]
    for t in r.get("topics") or []:
        m=re.match(r"(.+), mentioned in (\d+) review",t)
        if m and m[1].lower() not in GENERIC: o.append((m[1],int(m[2])))
    return o
def sentences(r):
    out=[]
    for rv in r.get("revs") or []:
        if not rv["s"].startswith("5"): continue
        for s in re.split(r"(?<=[.!])\s+",rv["t"].replace("\n"," ")):
            s=s.strip(" \"'")
            if 28<=len(s)<=105 and not re.search(r"\b(I|I'm|I've|my|me)\b",s[:3]) and not re.search(r"https?:|\$|!!|\bhe\b|\bshe\b",s,re.I) and s[0].isupper():
                out.append(s.rstrip("!.")); break
    return out
HEADS={"lawn":"The best looking yard on the street.","landscape":"Yards worth showing off.","tree":"Tricky trees, handled right.","pressure":"Years of grime, gone in an afternoon.","paint":"Fresh paint, done right the first time.","handy":"One call for the whole honey-do list.","groom":"Happy, fresh and fluffy.","board":"Where dogs love to stay.","detail":"Make it look new again.","clean":"A spotless home without lifting a finger.","fence":"Fences built straight and built to last.","concrete":"Concrete that's poured right.","junk":"Junk gone. Space back.","mech":"Straight answers and solid repairs."}
SUBS={"lawn":"Mowing, trimming and cleanups for homes around {city}.","landscape":"Landscaping, lawn care and cleanups for homes and businesses around {city}.","tree":"Removal, trimming, stump grinding and cleanup around {city}.","pressure":"House washing, driveways, decks and more around {city}.","paint":"Interior and exterior painting for homes and businesses around {city}.","handy":"Repairs, installs and small remodels around {city}.","groom":"Grooming for dogs of every size in {city}.","board":"Boarding, daycare and care for your dog in {city}.","detail":"Interior and exterior detailing around {city}.","clean":"Home and office cleaning around {city}.","fence":"New fences, gates and repairs around {city}.","concrete":"Driveways, patios, slabs and repairs around {city}.","junk":"Junk removal, cleanouts and hauling around {city}.","mech":"Diagnostics, brakes, maintenance and repairs in {city}."}
def make(r,i):
    k=catkey(r); c=C[k]; town=r["town"]; tcity,st=town.rsplit(" ",1); city=f"{tcity}, {ST.get(st,st)}"
    addr=(r.get("addr") or "").strip()
    m=re.search(r",\s*([A-Za-z .]+),\s*([A-Z]{2})\s*\d{5}",addr)
    if m: city=f"{m[1].strip()}, {ST.get(m[2],m[2])}"; st=m[2]
    tp=topics(r); praise=sentences(r)[:3]
    est=re.search(r"(?:EST\.?|Established|Since|since|est\.)\s*(?:in\s*)?((?:19|20)\d\d)",r.get("intro",""))
    stats=[(str(r["rating"]).rstrip("0").rstrip(".") if r["rating"]!=5 else "5.0","Stars on Google"),(str(r["reviews"]),"Google reviews")]
    if est: stats.insert(0,(est[1],"Year they started"))
    elif tp: stats.append((str(tp[0][1]),f"Reviews mention {tp[0][0].lower()}"))
    nm=re.sub(r",?\s*(LLC\.?|L\.L\.C\.?|LLP|Inc\.?)$","",r["name"].strip()).strip(" ,"); s=short(nm); sl=slug(s if len(nm)>40 else nm)
    town0=city.split(",")[0]; rat=stats[-2][0] if est else stats[0][0]
    story=((f"{r['reviews']} reviews. {rat} stars." if r["reviews"] else f"{rat} stars on Google."),
           ("The same things keep coming up in the reviews: "+", ".join(t.lower() for t,_ in tp[:4])+".") if len(tp)>=3 else f"Every word below comes from a real customer review on Google. Here's what people around {town0} say once the job is done.")
    b=dict(slug=sl,name=nm,short=s,email=r["email"],phone=(r.get("phone") or "").strip(),addr=addr or f"Serving {city} and nearby",city=city,tz=TZ.get(st,"America/Chicago"),
      eyebrow=city+(f". Since {est[1]}." if est else ""),head=HEADS[k],sub=SUBS[k].format(city=city.split(",")[0]),cta=c["cta"],rating=stats[-2][0] if est else stats[0][0],reviews=r["reviews"],
      stitle=c["stitle"],services=c["services"],story=story,hours=hours(r),hnote=None if any(h!="call" for h in hours(r)) else "Call or message for current hours.",form=c["form"],
      why=r["why"],fb=r["fbUrl"],cat=k,hook=f"your {stats[-2][0] if est else stats[0][0]} stars from {r['reviews']} Google reviews",topics=tp,praise=praise)
    o=OVR.get(sl) or OVR.get(slug(short(r["name"]) if len(r["name"])>40 else r["name"])) or {}; b.update({x:o[x] for x in o if x in b and x!="design"}); b["name_email"]=o.get("name_email"); b["gap"]=o.get("gap"); praise=b["praise"]
    h=int(hashlib.md5(sl.encode()).hexdigest(),16)
    pal=P[CATP[k][(i+h)%len(CATP[k])]]; f=FONTS[(h//7)%len(FONTS)]; hero,order=LAYOUTS[(i*3+h)%len(LAYOUTS)]
    if not praise: order=[x for x in order if x!="praise"]
    hi=c["hero"][h%3]; alt=[x for x in c["hero"] if x!=hi]
    d=dict(disp=f[0],body=f[1],dw="125" if f[0]=="Archivo" else None,upper=bool(f[2]),bg=pal[0],surf=pal[1],ink=pal[2],accent=pal[3],on=pal[4],r=[0,4,14,22,28][h%5],btn=["999px","4px","999px","12px"][h%4],
      hero=hero,heroimg=hi,heroalt=alt,order=order,stats=stats,imgs=c["imgs"],gallery=c["gallery"],photo=c["imgs"][-1],icons=c["icons"],praise=praise,g2=c.get("g2"),dates=c.get("dates"))
    if d["upper"] and d["r"]>14: d["r"]=4
    d.update(o.get("design",{}))
    return b,d
RAW=[json.loads(l) for l in open(ROOT/"research/leads2.jsonl")]
CNT=json.load(open(ROOT/"research/counts.json")) if (ROOT/"research/counts.json").exists() else {}
for r in RAW:
    if isinstance(r.get("reviews"),list): r["revs"]=r.pop("reviews"); r["reviews"]=CNT.get(r["email"],0)
SKIP=set(OVR.get("_skip",[]))
L2=[];D2={}
for i,r in enumerate(x for x in RAW if catkey(x)):
    b,d=make(r,i)
    if b["slug"] in SKIP or b["slug"] in D2: continue
    L2.append(b); D2[b["slug"]]=d
if __name__=="__main__":
    for b in L2: print(f'{b["slug"]:40} {b["cat"]:9} {b["short"]:22} {b["email"]:36} {len(b["praise"])}p {sum(h!="call" for h in b["hours"])}h')
    print(len(L2),"of",len(RAW))
