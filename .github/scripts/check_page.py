"""Checks index.html before it goes live on GitHub Pages.

Fails on: missing image files, a section count that does not match its cards,
a lost privacy meta tag, or a shop link without rel=noreferrer.
Warns (does not fail) when a card says "已核实 坐高Xcm" but its listed seat
heights do not include X.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
errors, warnings = [], []

for tag in ('name="referrer" content="no-referrer"', 'name="robots" content="noindex'):
    if tag not in html:
        errors.append(f"missing meta tag: {tag}")

for ref in re.findall(r'(?:src|data-full)="(p/[^"]+)"', html):
    if not os.path.isfile(os.path.join(ROOT, ref)):
        errors.append(f"missing image: {ref}")

for a in re.findall(r'<a [^>]*class="lk"[^>]*>', html):
    if "noreferrer" not in a:
        errors.append(f"shop link leaks the page URL as referrer: {a}")

for sec in re.split(r"<h2>", html)[1:]:
    title = sec[: sec.find("<")]
    n = re.search(r"<span>(\d+)</span>", sec)
    cards = len(re.findall(r'<article class="c"', sec))
    if n and int(n.group(1)) != cards:
        errors.append(f"section '{title}' says {n.group(1)} but has {cards} cards")

for card in re.findall(r'<article class="c">.*?</article>', html, re.S):
    badge = re.search(r"已核实 坐高(\d+)cm", card)
    opt = re.search(r"可选坐高 ([^·<]*)", card)
    if badge and opt and badge.group(1) not in re.findall(r"\d+", opt.group(1)) and 'class="wn"' not in card:
        title = re.search(r"<h3>(.*?)</h3>", card).group(1)
        warnings.append(f"'{title}': verified {badge.group(1)}cm but options are '{opt.group(1).strip()}'")

for w in warnings:
    print("WARN:", w)
for e in errors:
    print("ERROR:", e)
print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
sys.exit(1 if errors else 0)
