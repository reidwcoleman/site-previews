"""Static offer pages: /plan/ (how it works) and /thanks/ (after checkout)."""
import json, pathlib
ROOT=pathlib.Path(__file__).parent; O=json.load(open(ROOT/"offer.json"))
CSS="""*{box-sizing:border-box;margin:0}body{font:400 18px/1.6 'Inter',system-ui,sans-serif;background:#F6F4EF;color:#1B1A17;-webkit-font-smoothing:antialiased}
.w{max-width:760px;margin:0 auto;padding:72px 24px 96px}h1{font:700 clamp(40px,7vw,64px)/1.02 'Fraunces',Georgia,serif;letter-spacing:-.025em}h2{font:700 28px/1.2 'Fraunces',Georgia,serif;margin:56px 0 16px}
.lead{font-size:21px;color:#55524B;margin-top:20px}.card{background:#fff;border-radius:20px;padding:32px;margin-top:40px;box-shadow:0 1px 0 #e6e2d8,0 24px 50px -32px rgba(0,0,0,.3)}
.pr{font:700 56px/1 'Fraunces',Georgia,serif}.pr span{font:400 18px 'Inter',sans-serif;color:#6b675e}ul{padding:0;list-style:none;display:grid;gap:12px;margin-top:20px}li{padding-left:30px;position:relative}li:before{content:"";position:absolute;left:4px;top:.55em;width:12px;height:7px;border:solid #2E6B3E;border-width:0 0 2.5px 2.5px;transform:rotate(-45deg)}
ol{padding-left:22px;display:grid;gap:14px}dt{font-weight:700;margin-top:20px}dd{margin:4px 0 0;color:#55524B}a{color:#2E6B3E}.eye{font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#2E6B3E;margin-bottom:16px}"""
HEAD='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{t}</title><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700&family=Inter:wght@400;600;700&display=swap" rel="stylesheet"><style>'+CSS+'</style></head><body><main class="w">'
p=O["price"]; c=O["contact"]
plan=HEAD.replace("{t}","How it works | Websites by Reid Coleman")+f"""<p class="eye">Websites by Reid Coleman</p><h1>A website for your business, done for you.</h1>
<p class="lead">I build the whole site before we ever talk, so you can see exactly what you would get. If you like it, keep it for one monthly price. If not, no hard feelings.</p>
<div class="card"><p class="pr">${p}<span> /month</span></p><ul><li>The finished site, live on your own address (yourbusiness.com)</li><li>Hosting, security and the domain name, all included</li><li>Edits whenever you ask: hours, prices, photos, wording. Usually done the same day</li><li>Your real photos and logo in place of the samples</li><li>Your Google Business Profile kept up to date</li></ul></div>
<h2>How it works</h2><ol><li>Open the preview I sent you and look around. It works on phones too.</li><li>Tell me anything you want changed. That's free, before and after you sign up.</li><li>Tap <b>Make it mine</b> on the preview to start the plan. Payment is handled by Stripe.</li><li>Within one business day I email you to collect your photos and set up your address. Your site goes live within a week.</li></ol>
<h2>Questions</h2><dl><dt>Is there a contract or setup fee?</dt><dd>No. It's month to month. Cancel anytime by replying to any email and you won't be charged again.</dd>
<dt>What if I already have a domain name?</dt><dd>I'll point it at the new site. You keep ownership of it.</dd>
<dt>Who owns the site?</dt><dd>The words and photos are yours. If you ever leave, I'll send you a copy of the site files.</dd>
<dt>Can I just ask a question first?</dt><dd>Of course. Email <a href="mailto:{c}">{c}</a>.</dd></dl></main></body></html>"""
thanks=HEAD.replace("{t}","Thank you!")+f"""<p class="eye">You're all set</p><h1>Thank you! Your site is on its way.</h1>
<p class="lead">Your plan has started. Within one business day I'll email you from <a href="mailto:{c}">{c}</a> to collect your photos, logo and any changes, and to set up your web address.</p>
<div class="card"><ul><li>A receipt from Stripe is in your inbox</li><li>Reply with photos anytime, from your phone is fine</li><li>Cancel anytime, just email me</li></ul></div></main></body></html>"""
for n,h in (("plan",plan),("thanks",thanks)):
    d=ROOT/"docs"/n; d.mkdir(parents=True,exist_ok=True); (d/"index.html").write_text(h)
print("pages ok")
