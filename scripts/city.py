"""Draw the last year of GitHub contributions as a night skyline.

One building per week: height follows that week's contributions, and every
day with activity is a lit floor. Needs GITHUB_TOKEN; run by the workflow.
"""
import datetime
import json
import math
import os
import pathlib
import random
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from neon import GLOW, GLYPHS, layout, tube

USER = os.environ.get("PROFILE_USER", "kadironer")
OUT = pathlib.Path(__file__).parent.parent / "assets" / "city.svg"
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-city"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def render(cal):
    W, H, BASE = 1200, 400, 336
    weeks = [w["contributionDays"] for w in cal["weeks"]]
    days = [d for w in weeks for d in w]
    peak = max(sum(d["contributionCount"] for d in w) for w in weeks) or 1
    rnd = random.Random(7)
    pitch = (W - 64) / len(weeks)
    bw = pitch - 3
    body, lit, months, last = [], [], [], None

    for i, week in enumerate(weeks):
        x = 32 + i * pitch
        total = sum(d["contributionCount"] for d in week)
        h = 34 + 176 * math.sqrt(total / peak) if total else 12 + rnd.random() * 14
        y = BASE - h
        body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{"url(#b)" if total else "#1a1238"}"/>')
        if total:
            body.append(f'<path d="M{x:.1f} {y:.1f}h{bw:.1f}" stroke="#ff2e88" stroke-width="2"/>')
            floor = (h - 10) / 7
            for j, d in enumerate(week):
                n = d["contributionCount"]
                fy = y + 7 + j * floor
                color = "#2b1f55" if not n else "#ffb454" if n < 5 else "#ffe3a8"
                cls = ' class="w"' if n and rnd.random() < .3 else ""
                dl = f' style="animation-delay:-{rnd.random() * 9:.1f}s"' if cls else ""
                for k in range(2):
                    ww = (bw - 9) / 2
                    lit.append(f'<rect{cls}{dl} x="{x + 3 + k * (ww + 3):.1f}" y="{fy:.1f}" width="{ww:.1f}" height="{max(2.5, floor * .55):.1f}" fill="{color}"/>')
        if total == peak:
            body.append(f'<path d="M{x + bw / 2:.1f} {y:.1f}v-22" stroke="#6b56b8" stroke-width="2"/><circle class="b" cx="{x + bw / 2:.1f}" cy="{y - 23:.1f}" r="3.5" fill="#ff4d6d"/>')
        m = week[0]["date"][5:7]
        if m != last and i < len(weeks) - 2:
            if last is not None:
                months.append(f'<text x="{x:.1f}" y="{BASE + 32}">{datetime.date(2000, int(m), 1):%b}</text>')
            last = m

    best = max(days, key=lambda d: d["contributionCount"])
    best_day = datetime.date.fromisoformat(best["date"])
    active = sum(1 for d in days if d["contributionCount"])
    glyphs, w = layout(str(cal["totalContributions"]))
    num = "".join(f'<g transform="translate({x})">{tube(GLYPHS[c][1], "#29d9ff", 10)}</g>' for c, x in glyphs)
    tx = 48 + w * .66 + 26
    stars = "".join(
        f'<circle cx="{rnd.random() * W:.0f}" cy="{rnd.random() * 150:.0f}" r="{.7 + rnd.random():.1f}" opacity="{.25 + rnd.random() * .5:.2f}"/>'
        for _ in range(60)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">{cal["totalContributions"]} contributions in the last year, drawn as a city skyline with one building per week</title>
<defs>{GLOW}
<linearGradient id="s" x2="0" y2="1"><stop stop-color="#090516"/><stop offset=".6" stop-color="#1c0d42"/><stop offset=".84" stop-color="#5a1767"/></linearGradient>
<linearGradient id="b" x2="0" y2="1"><stop stop-color="#1d1440"/><stop offset="1" stop-color="#0d0822"/></linearGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>
<style>text{{font-family:Bahnschrift,"DIN Alternate","Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;fill:#b9a9ea;font-size:19px}}.h{{fill:#fff;font-size:28px}}
@keyframes w{{0%,86%,100%{{opacity:1}}88%,97%{{opacity:.2}}}}@keyframes b{{50%{{opacity:.15}}}}
.w{{animation:w 9s step-end infinite}}.b{{animation:b 2s ease-in-out infinite}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#s)"/><g fill="#fff">{stars}</g>
<path d="M1095 44a40 40 0 1 1-42 58a40 40 0 0 0 42-58z" fill="#ffd9ec"/>
{"".join(body)}{"".join(lit)}
<rect y="{BASE}" width="{W}" height="{H - BASE}" fill="#090516"/><path d="M0 {BASE}H{W}" stroke="#29d9ff" stroke-width="2"/>
{"".join(months)}
<g transform="translate(48 42) scale(.66)">{num}</g>
<text class="h" x="{tx:.0f}" y="70">contributions in the last year</text>
<text x="{tx:.0f}" y="100">{active} active days, busiest {best_day.day} {best_day:%b} with {best["contributionCount"]}</text>
</g></svg>
'''


if __name__ == "__main__":
    OUT.write_text(render(fetch()), encoding="utf-8", newline="\n")
