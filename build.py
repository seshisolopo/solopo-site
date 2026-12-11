#!/usr/bin/env python3
"""Generates the static site. Run: python3 build.py   (SITE_URL env var sets the sitemap base)."""
import os, json
SITE = os.environ.get("SITE_URL", "https://seshisolopo.github.io/solopo-site").rstrip("/")
BUY = os.environ.get("BUY_URL", "https://solopo.gumroad.com/l/freelancer-money-kit-2026")
PRODUCT = "Freelancer Money Kit"

def page(path, title, desc, body, schema=None):
    root = "../" if path.startswith("tools/") else ""
    ld = f'<script type="application/ld+json">{json.dumps(schema)}</script>' if schema else ""
    html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}/{path}"><link rel="stylesheet" href="{root}assets/style.css">{ld}</head><body>
<header><a href="{root}index.html">Solopo</a><nav><a href="{root}tools/freelance-rate-calculator.html">Rate</a><a href="{root}tools/quarterly-tax-estimator.html">Taxes</a><a href="{root}tools/project-price-calculator.html">Quotes</a></nav></header>
<main>{body}</main>
<footer>Solopo gives estimates for planning, not tax or legal advice. Figures are US federal, single filer, tax year 2026. Check with a tax professional. Calculations run in your browser; nothing is sent anywhere.</footer>
<script src="{root}assets/calc.js"></script></body></html>'''
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w").write(html)

def field(i, label, val, step="1"):
    return f'<label for="{i}">{label}</label><input id="{i}" type="number" inputmode="decimal" step="{step}" value="{val}">'

CTA = f'''<div class="card"><h2 style="margin-top:0">Want the spreadsheet version?</h2>
<p>The {PRODUCT} has the rate calculator, quarterly tax tracker, invoice log and project quoting sheet as ready-to-use Excel/Google Sheets files.</p>
<a class="btn" href="{BUY}">Get the {PRODUCT}</a></div>'''

def js(inner): return f"<script>{inner}</script>"

# ---- Rate calculator
page("tools/freelance-rate-calculator.html",
 "Freelance Hourly Rate Calculator (with taxes and unpaid time)",
 "Work out the hourly rate you need to hit your take-home goal after taxes, business costs, time off and unpaid admin hours.",
 f'''<h1>Freelance Hourly Rate Calculator</h1>
<p>Most freelancers undercharge because they divide income by 2,080 hours. You don't bill 2,080 hours. This calculator works backward from the money you want to keep.</p>
<div class="card">{field("th","Yearly take-home you want ($)",70000)}{field("co","Yearly business costs ($)",6000)}
{field("tx","Tax set-aside (%)",28)}{field("hw","Working hours per week",35)}{field("wo","Weeks off per year",5)}{field("bp","Billable share of working time (%)",60)}
<p class="note">Tip: use the <a href="quarterly-tax-estimator.html">tax estimator</a> to find your own set-aside percentage.</p>
<hr><div>You need to charge</div><div class="out" id="rate">–</div>
<div class="row"><span>Revenue needed</span><b id="rev">–</b></div><div class="row"><span>Billable hours per year</span><b id="bh">–</b></div></div>
{CTA}
<h2>How it works</h2><p>Revenue needed = take-home ÷ (1 − tax rate) + business costs. Then we divide by the hours you can realistically bill: weeks worked × hours per week × billable share. Admin, sales and unpaid revisions usually take 30–45% of a freelancer's week, so 55–70% billable is typical.</p>''',
 {"@context":"https://schema.org","@type":"WebApplication","name":"Freelance Hourly Rate Calculator","applicationCategory":"BusinessApplication","operatingSystem":"Any"})
open("tools/freelance-rate-calculator.html","a").write("") 

def inject(path, script):
    s = open(path).read().replace("</body>", js(script) + "</body>")
    open(path, "w").write(s)

inject("tools/freelance-rate-calculator.html", '''
var ids=["th","co","tx","hw","wo","bp"];function g(i){return parseFloat(document.getElementById(i).value)||0}
function run(){var r=Solopo.hourlyRate({takeHome:g("th"),costs:g("co"),taxPct:Math.min(g("tx"),90),hoursPerWeek:g("hw"),weeksOff:g("wo"),billablePct:g("bp")});
document.getElementById("rate").textContent="$"+r.rate.toFixed(2)+" / hour";
document.getElementById("rev").textContent="$"+Math.round(r.revenue).toLocaleString();
document.getElementById("bh").textContent=Math.round(r.billableHours).toLocaleString();}
ids.forEach(function(i){document.getElementById(i).addEventListener("input",run)});run();''')

# ---- Tax estimator
page("tools/quarterly-tax-estimator.html",
 "Self-Employed Quarterly Tax Estimator (US, 2026)",
 "Estimate federal self-employment tax, income tax and the quarterly payment to set aside as a US freelancer for tax year 2026.",
 f'''<h1>Self-Employed Quarterly Tax Estimator</h1>
<p>Enter your expected net profit (income minus business expenses) for 2026. You get the federal self-employment tax, income tax, and what to pay each quarter.</p>
<div class="card">{field("np","Expected net profit for the year ($)",80000)}
<div>Set aside per quarter</div><div class="out" id="q">–</div>
<div class="row"><span>Self-employment tax (15.3%)</span><b id="se">–</b></div>
<div class="row"><span>Federal income tax</span><b id="it">–</b></div>
<div class="row"><span>Total federal</span><b id="tt">–</b></div>
<div class="row"><span>Share of profit to set aside</span><b id="pc">–</b></div>
<p class="note">Assumes single filer, standard deduction, no other income, no credits, no state tax. Real bills differ.</p></div>
{CTA}
<h2>What this covers</h2><p>Self-employment tax is 15.3% on 92.35% of net profit (12.4% Social Security up to the wage base, 2.9% Medicare). Half of it is deductible when computing income tax. We then subtract the 2026 standard deduction of $16,100 and apply the single-filer brackets. Estimated payments are generally due in April, June, September and January.</p>
<p class="note">Not included: state tax, the 20% qualified business income deduction, additional Medicare tax, and the safe-harbor rules that can reduce penalties. A tax professional can cover these.</p>''',
 {"@context":"https://schema.org","@type":"WebApplication","name":"Self-Employed Quarterly Tax Estimator","applicationCategory":"FinanceApplication","operatingSystem":"Any"})
inject("tools/quarterly-tax-estimator.html", '''
function f(n){return "$"+Math.round(n).toLocaleString()}
function run(){var e=Solopo.estimateTax(parseFloat(document.getElementById("np").value)||0);
document.getElementById("q").textContent=f(e.quarterly);document.getElementById("se").textContent=f(e.selfEmploymentTax);
document.getElementById("it").textContent=f(e.incomeTax);document.getElementById("tt").textContent=f(e.total);
document.getElementById("pc").textContent=(e.setAsidePct*100).toFixed(1)+"%";}
document.getElementById("np").addEventListener("input",run);run();''')

# ---- Project price calculator
page("tools/project-price-calculator.html",
 "Freelance Project Price Calculator (fixed-price quotes)",
 "Turn your hour estimate into a fixed project price with a scope-creep buffer and expenses, so you stop underquoting.",
 f'''<h1>Freelance Project Price Calculator</h1>
<p>Fixed-price quotes go wrong when the hour estimate is optimistic. Add a buffer, then price from your target rate.</p>
<div class="card">{field("h","Your estimate of hours",20)}{field("b","Buffer for revisions and surprises (%)",25)}{field("r","Your hourly rate ($)",75)}{field("x","Project expenses to pass on ($)",0)}
<div>Quote this price</div><div class="out" id="p">–</div>
<div class="row"><span>Hours priced</span><b id="hp">–</b></div><div class="row"><span>Effective rate if the estimate is right</span><b id="er">–</b></div></div>
{CTA}
<h2>Why a buffer</h2><p>Projects usually run over the first estimate. A 20–30% buffer means an accurate estimate gives you a better rate, and an overrun still pays fairly.</p>''',
 {"@context":"https://schema.org","@type":"WebApplication","name":"Freelance Project Price Calculator","applicationCategory":"BusinessApplication","operatingSystem":"Any"})
inject("tools/project-price-calculator.html", '''
function g(i){return parseFloat(document.getElementById(i).value)||0}
function run(){var r=Solopo.projectPrice({hours:g("h"),bufferPct:g("b"),rate:g("r"),expenses:g("x")});
document.getElementById("p").textContent="$"+Math.round(r.price).toLocaleString();
document.getElementById("hp").textContent=r.hours.toFixed(1);document.getElementById("er").textContent="$"+r.effectiveRate.toFixed(2)+" / hour";}
["h","b","r","x"].forEach(function(i){document.getElementById(i).addEventListener("input",run)});run();''')

# ---- Home
page("index.html","Solopo: free money tools for freelancers",
 "Free freelance rate, US quarterly tax and project pricing calculators, plus a spreadsheet kit.",
 f'''<h1>Free money tools for freelancers</h1>
<p>Three calculators that answer the questions that decide whether freelancing pays: what to charge, what to set aside for tax, and what to quote.</p>
<div class="grid">
<a class="card" href="tools/freelance-rate-calculator.html"><b>Hourly rate calculator</b><br><span class="note">Work back from the take-home you want.</span></a>
<a class="card" href="tools/quarterly-tax-estimator.html"><b>Quarterly tax estimator</b><br><span class="note">US federal, 2026.</span></a>
<a class="card" href="tools/project-price-calculator.html"><b>Project price calculator</b><br><span class="note">Fixed quotes with a safety buffer.</span></a></div>
{CTA}''')

urls = ["index.html","tools/freelance-rate-calculator.html","tools/quarterly-tax-estimator.html","tools/project-price-calculator.html"]
open("sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"<url><loc>{SITE}/{u}</loc></url>\n" for u in urls)+"</urlset>\n")
open("robots.txt","w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print("built", len(urls), "pages")
