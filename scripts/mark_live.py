"""Bake each episode card's live state into index.html.

Live cards (premiere time has passed) get a static "Watch now" link, a linked
thumbnail and a visible article link, so search engines see them without
running JavaScript. Future cards keep their article URL in data-article only,
so unreleased articles aren't linked from the page early. Safe to run often.
Usage: python3 scripts/mark_live.py [index.html]
"""
import re, sys, datetime as dt

path = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(path, encoding="utf-8").read()
now = dt.datetime.now(dt.timezone.utc)

def fix(m):
    card = m.group(0)
    live = dt.datetime.fromisoformat(m.group(1).replace("Z", "+00:00")) <= now
    url = m.group(2)
    # normalise the article link: href or data-article -> remember the URL
    am = re.search(r'<p class="src"( hidden)?><a (?:href|data-article)="([^"]+)"', card)
    art = am.group(2) if am else None
    if live:
        if "data-static-live" in card:
            return card
        card = card.replace("<article ", '<article data-static-live ', 1)
        card = card.replace('<span class="pill status">Coming soon</span>',
                            f'<a class="pill status" href="{url}" rel="noopener">Watch now</a>')
        card = re.sub(r'<div class="thumb">(.*?)</div>\s*(?=<div class="card-body">)',
                      lambda t: f'<a class="thumb" href="{url}" rel="noopener">{t.group(1)}</a>\n        ', card, count=1, flags=re.S)
        if art:
            card = re.sub(r'<p class="src"( hidden)?><a (?:href|data-article)="[^"]+"',
                          f'<p class="src"><a href="{art}"', card)
    else:
        if art:
            card = re.sub(r'<p class="src"( hidden)?><a (?:href|data-article)="[^"]+"',
                          f'<p class="src" hidden><a data-article="{art}"', card)
    return card

s2 = re.sub(r'<article [^>]*data-live="([^"]+)" data-url="([^"]+)">.*?</article>', fix, s, flags=re.S)
open(path, "w", encoding="utf-8").write(s2)
print("live cards:", len(re.findall(r"<article data-static-live", s2)))
