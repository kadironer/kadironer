"""Build the static artwork: header, sign links and the vending machine.

Lettering is converted to outlines, so the SVGs look the same everywhere.
Run on Windows with `pip install fonttools`.
"""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from neon import GLOW, GLYPHS, layout, tube

ASSETS = pathlib.Path(__file__).parent.parent / "assets"
F = pathlib.Path("C:/Windows/Fonts")
FONTS = {
    "sign": instantiateVariableFont(TTFont(F / "bahnschrift.ttf"), {"wght": 600, "wdth": 90}),
    "mono": TTFont(F / "consolab.ttf"),
}
PINK, CYAN, VIOLET, BLUE, AMBER, RED = "#ff2e88", "#29d9ff", "#a45cff", "#4d6bff", "#ffb454", "#ff4157"
MOTION = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
N = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


def text(s, x, y, size, font="sign", fill="#fff", anchor="middle", track=0, extra=""):
    f = FONTS[font]
    k = size / f["head"].unitsPerEm
    gs, cmap = f.getGlyphSet(), f.getBestCmap()
    adv = [gs[cmap[ord(c)]].width * k + track for c in s]
    w = sum(adv) - track
    x -= {"middle": w / 2, "start": 0, "end": w}[anchor]
    out = []
    for c, a in zip(s, adv):
        pen = SVGPathPen(gs, ntos=lambda v: N(v))
        from fontTools.pens.transformPen import TransformPen
        gs[cmap[ord(c)]].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        out.append(pen.getCommands())
        x += a
    return f'<path d="{"".join(out)}" fill="{fill}" {extra}/>'


def vertical(s, cx, top, size, fill, step=None):
    """Stack letters down a tall shop sign."""
    step = step or size * 1.08
    return "".join(text(c, cx, top + size * .88 + i * step, size, "sign", fill) for i, c in enumerate(s))


def save(name, w, h, title, body, defs="", css=""):
    (ASSETS / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">'
        f'<title id="t">{title}</title><defs>{GLOW}{defs}</defs><style>{css}{MOTION}</style>{body}</svg>\n',
        encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- header
def building(rnd, x, w, y, base, fill, win, density):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{base - y}" fill="{fill}"/>']
    for wy in range(int(y) + 12, base - 8, 16):
        for wx in range(int(x) + 8, int(x + w) - 10, 14):
            if rnd.random() < density:
                out.append(f'<rect x="{wx}" y="{wy}" width="7" height="8" fill="{rnd.choice(win)}" opacity="{rnd.choice([.35, .55, .8])}"/>')
    return "".join(out)


def header():
    W, H, G = 1200, 560, 432
    rnd = random.Random(46)
    far, x = [], 150
    while x < 1050:
        w = rnd.randint(38, 78)
        d = abs(x + w / 2 - 600) / 450
        far.append(building(rnd, x, w, rnd.randint(90, 270) - int(d * 60) + 40, G, rnd.choice(["#2b1560", "#34196e", "#23114f"]), [VIOLET, PINK, CYAN], .22))
        x += w - rnd.randint(0, 6)
    near = "".join([
        building(rnd, 0, 176, -4, G, "#0c0720", [AMBER, "#5c46b0"], .2),
        building(rnd, 176, 54, 120, G, "#120a2c", [AMBER, CYAN], .22),
        building(rnd, 1024, 176, -4, G, "#0c0720", [AMBER, "#5c46b0"], .2),
        building(rnd, 970, 54, 130, G, "#120a2c", [AMBER, PINK], .22),
    ])
    def board(x, y, w, h, c, inner, cls=""):
        return (f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{c}" opacity=".55" filter="url(#glow)"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="#12082b" stroke="{c}" stroke-width="4"/>{inner}</g>')
    signs = (
        board(52, 44, 88, 346, PINK, vertical("DESIGN", 96, 54, 56, "#ffd3e6", 55))
        + board(1060, 44, 88, 236, BLUE, vertical("CODE", 1104, 52, 56, "#d9e2ff", 55))
        + board(1052, 306, 104, 84, RED, text("OPEN", 1104, 342, 30, fill="#ffd9dd") + text("24/7", 1104, 375, 30, fill="#ffd9dd"), "buzz")
    )
    glyphs, w = layout("KADIR ÖNER")
    k = 1.06
    ox = 600 - w * k / 2
    name = []
    for i, (c, gx) in enumerate(glyphs):
        cls = f' class="on f{i}"'
        name.append(f'<g transform="translate({N(gx)})"><g{cls}>{tube(GLYPHS[c][1], PINK if i < 5 else CYAN)}</g></g>')
    flat = "".join(f'<path transform="translate({N(gx)})" d="{GLYPHS[c][1]}" stroke="{PINK if i < 5 else CYAN}"/>' for i, (c, gx) in enumerate(glyphs))

    lines, css = [], ""
    for i, s in enumerate(["coffee.run();", "code.create();", "future.build();"]):
        tx = 262 + i * 244
        lines.append(f'<g class="ty t{i}">{text("> " + s, tx, 352, 24, "mono", CYAN, "start")}</g>')
        a = 8 + i * 14
        css += f"@keyframes t{i}{{0%,{a}%{{clip-path:inset(0 100% 0 0)}}{a + 10}%,96%{{clip-path:inset(0 0 0 0)}}100%{{clip-path:inset(0 100% 0 0)}}}}.t{i}{{animation:t{i} 14s steps(15) infinite}}"
    rain = lambda n, l, o: "".join(
        f'<path d="M{(a := rnd.randint(-40, 1240))} {(b := rnd.randint(0, 560))}l{-l * .14:.1f} {l}" opacity="{o}"/>' for _ in range(n))
    r1, r2 = rain(60, 26, .3), rain(34, 44, .42)
    css += """
@keyframes fall{from{transform:translate(78px,-560px)}to{transform:translate(0,0)}}
.r1{animation:fall 1.5s linear infinite}.r2{animation:fall .95s linear infinite}
@keyframes strike{0%,8%{opacity:.12}9%{opacity:1}11%{opacity:.2}14%,100%{opacity:1}}
.on{animation:strike 2.4s linear both}
@keyframes flick{0%,61%,64%,67%,100%{opacity:1}62%,66%{opacity:.25}}
.f6{animation:strike 2.4s linear both,flick 7s linear 3s infinite}
@keyframes buzz{0%,43%,47%,100%{opacity:1}45%{opacity:.35}}.buzz{animation:buzz 5s linear infinite}
@keyframes ped{50%{transform:translateY(-2px)}}.ped{animation:ped 3.4s ease-in-out infinite}
@keyframes rip{from{transform:scale(.2);opacity:.8}to{transform:scale(1);opacity:0}}.rip{transform-box:fill-box;transform-origin:center;animation:rip 1.8s ease-out infinite}
"""
    css += "".join(f".f{i}{{animation-delay:{i * .13:.2f}s{',3s' if i == 6 else ''}}}" for i in range(9))
    streak = "".join(f'<rect x="{x}" y="{G}" width="{w}" height="{h}" fill="{c}" opacity="{o}"/>' for x, w, h, c, o in [
        (50, 92, 128, PINK, .5), (1058, 92, 120, BLUE, .5), (1070, 70, 70, RED, .55), (300, 40, 60, VIOLET, .3), (880, 60, 70, VIOLET, .3), (560, 90, 50, PINK, .2)])
    ripples = "".join(f'<ellipse class="rip" style="animation-delay:-{rnd.random() * 1.8:.2f}s" cx="{rnd.randint(40, 1160)}" cy="{rnd.randint(G + 24, 540)}" rx="22" ry="5"/>' for _ in range(16))
    # Lone figure with a clear umbrella, seen from behind
    person = f'''<g transform="translate(600 438) scale(.82)"><g class="ped">
<path d="M-17 44Q-23 14 -13 5Q0 -3 13 5Q23 14 17 44L15 60H-15Z" fill="#05030f"/><rect x="-12" y="12" width="24" height="29" rx="6" fill="#150d31" stroke="{VIOLET}" stroke-width="1.5"/>
<path d="M-13 56L-11 108H-2L0 66L3 108H12L13 56Z" fill="#05030f"/><path d="M-14 107h13v5h-13zM2 107h13v5h-13z" fill="#e9e4ff"/>
<circle cy="-9" r="11" fill="#05030f"/><path d="M-12 -9Q-12 -22 0 -22Q12 -22 12 -9Z" fill="#150d31"/>
<path d="M14 22V-50" stroke="#cfc4ff" stroke-width="2"/><path d="M-46 -16Q-40 -54 14 -56Q68 -54 74 -16Q62 -24 50 -16Q38 -24 26 -16Q14 -24 2 -16Q-10 -24 -22 -16Q-34 -24 -46 -16Z" fill="{CYAN}" fill-opacity=".2" stroke="{CYAN}" stroke-width="2.5"/>
<path d="M14 -56Q-14 -44 -22 -16M14 -56Q42 -44 50 -16" fill="none" stroke="{CYAN}" stroke-opacity=".55" stroke-width="1.5"/></g></g>'''
    body = f'''<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#sky)"/><ellipse cx="600" cy="{G}" rx="560" ry="250" fill="url(#haze)"/>
{"".join(far)}<rect x="150" y="60" width="900" height="{G - 60}" fill="url(#fog)"/>{near}{signs}
<path d="M176 70Q600 118 1024 60M176 100Q600 140 1024 92" fill="none" stroke="#05030f" stroke-width="3"/>
<rect y="{G}" width="{W}" height="{H - G}" fill="#090519"/><g filter="url(#wet)">{streak}
<g transform="translate({N(ox)} {G + 118}) scale({k} -.95)" fill="none" stroke-width="12" stroke-linecap="round" opacity=".62">{flat}</g></g>
<rect y="{G}" width="{W}" height="{H - G}" fill="url(#deep)"/><path d="M0 {G}H{W}" stroke="#3b2a78" stroke-width="2"/>
<g fill="none" stroke="#bcb0ff" stroke-width="1.5">{ripples}</g>
<g transform="translate({N(ox)} 150) scale({k})">{"".join(name)}</g>
{text("iOS DEVELOPER & UI&UX DESIGNER", 600, 308, 31, track=5)}
{"".join(lines)}{person}
<g stroke="#c9d6ff" stroke-width="1.4"><g class="r1">{r1}<g transform="translate(-78 560)">{r1}</g></g><g class="r2">{r2}<g transform="translate(-78 560)">{r2}</g></g></g></g>'''
    defs = f'''<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#080414"/><stop offset=".45" stop-color="#1a0b40"/><stop offset=".77" stop-color="#4c1466"/></linearGradient>
<radialGradient id="haze"><stop stop-color="{PINK}" stop-opacity=".5"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
<linearGradient id="fog" x2="0" y2="1"><stop stop-color="#0d0624" stop-opacity=".6"/><stop offset=".75" stop-color="#160a38" stop-opacity=".5"/><stop offset="1" stop-color="#4c1466" stop-opacity=".25"/></linearGradient>
<linearGradient id="deep" x2="0" y2="1"><stop stop-color="#090519" stop-opacity=".05"/><stop offset="1" stop-color="#090519" stop-opacity=".85"/></linearGradient>
<filter id="wet" x="0" y="0" width="{W}" height="{H}" filterUnits="userSpaceOnUse"><feTurbulence type="fractalNoise" baseFrequency=".006 .11" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="34" xChannelSelector="R" yChannelSelector="G"/><feGaussianBlur stdDeviation="3 2"/></filter>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>'''
    save("header.svg", W, H, "Kadir Öner, iOS Developer and UI&amp;UX Designer, in neon above a rainy Tokyo street", body, defs, css)


# ---------------------------------------------------------------- sign links
def signs():
    # Icons are drawn in a 100-unit box; {c} is the sign colour
    items = [
        ("website", '<path d="M30 28L8 50L30 72M70 28L92 50L70 72M58 18L42 82"/>', "kadironer.dev", AMBER),
        ("dribbble", '<circle cx="50" cy="50" r="42"/><path d="M33 12Q66 46 71 86M9 42Q58 46 81 21M21 80Q42 45 91 55"/>', "Dribbble", "#ff5c9d"),
        ("behance", '<path d="M6 20V80H28Q46 80 46 64Q46 49 28 49H6M28 49Q42 48 42 34Q42 20 26 20H6M58 58H94Q94 38 76 38Q58 38 58 59Q58 80 77 80Q88 80 93 71M64 22H88"/>', "Behance", "#4f8bff"),
        ("linkedin", '<path d="M18 40V84M18 17h.1M42 84V40M42 62Q42 40 63 40Q84 40 84 62V84"/>', "LinkedIn", CYAN),
        ("figma", '<path d="M50 6H35a14.7 14.7 0 0 0 0 29.4H50ZM50 6H65a14.7 14.7 0 0 1 0 29.4H50ZM50 35.4H35a14.7 14.7 0 0 0 0 29.4H50ZM50 64.8H35a14.7 14.7 0 1 0 15 14.7Z"/><circle cx="65" cy="50" r="14.7"/>', "Figma", "#5fe3a1"),
        ("x", '<path d="M14 12H32L86 88H68ZM84 12L55 45M44 56L16 88"/>', "X", "#8f7dff"),
    ]
    for i, (slug, icon, label, c) in enumerate(items):
        body = f'''<path d="M46 0V22M134 0V22" stroke="#6a5f8f" stroke-width="5"/>
<g class="s"><rect x="14" y="22" width="152" height="232" rx="12" fill="{c}" opacity=".5" filter="url(#glow)"/>
<rect x="14" y="22" width="152" height="232" rx="12" fill="#12082b" stroke="{c}" stroke-width="5"/>
<g transform="translate(40 64)" fill="none" stroke="{c}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">{icon.replace("{c}", c)}</g>
<path d="M14 206H166V242Q166 254 154 254H26Q14 254 14 242Z" fill="{c}"/>{text(label, 90, 238, 23 if len(label) > 10 else 28, fill="#12082b")}</g>'''
        css = f"@keyframes s{{0%,{70 + i * 3}%,{74 + i * 3}%,100%{{opacity:1}}{72 + i * 3}%{{opacity:.45}}}}.s{{animation:s {8 + i}s linear infinite}}"
        save(f"sign-{slug}.svg", 180, 276, label, body, css=css)


# ---------------------------------------------------------------- vending machine
def machine():
    W, H = 1200, 452
    t = lambda s, c="#fff": text(s, 50, 72, 62, fill=c)
    cans = [
        ("Swift", "#ff5a36", '<path d="M62 14C80 30 86 50 80 66C88 76 88 86 86 90C80 80 70 82 64 84C42 94 18 84 6 64C22 76 42 78 54 70C38 58 26 44 18 32C30 42 42 52 50 57C42 48 32 34 28 26C42 40 58 52 68 58C72 46 70 28 62 14Z" fill="#fff"/>'),
        ("Flutter", "#0b5fa8", '<path d="M56 6L14 48L27 61L82 6Z" fill="#6fd3ff"/><path d="M56 46H82L59 69L82 94H56L33 70Z" fill="#6fd3ff"/>'),
        ("Git", "#f05133", '<rect x="20" y="20" width="60" height="60" rx="8" transform="rotate(45 50 50)" fill="#fff"/><path d="M42 26V74M42 40Q62 42 64 56" stroke="#f05133" stroke-width="6" fill="none"/><g fill="#f05133"><circle cx="42" cy="32" r="7"/><circle cx="42" cy="72" r="7"/><circle cx="65" cy="58" r="7"/></g>'),
        ("Figma", "#23202e", '<path d="M50 4H36a15 15 0 0 0 0 30H50Z" fill="#f24e1e"/><path d="M50 4H64a15 15 0 0 1 0 30H50Z" fill="#ff7262"/><path d="M50 34H36a15 15 0 0 0 0 30H50Z" fill="#a259ff"/><circle cx="65" cy="49" r="15" fill="#1abcfe"/><path d="M50 64H36a15 15 0 1 0 14 15Z" fill="#0acf83"/>'),
        ("Sketch", "#fff3d6", '<path d="M26 14H74L96 42L50 92L4 42Z" fill="#fdb300"/><path d="M26 14L4 42H26ZM74 14L96 42H74Z" fill="#ffd45c"/><path d="M26 42H74L50 92Z" fill="#f08a00"/><path d="M50 14L26 42H74Z" fill="#ffe59a"/>'),
        ("Adobe XD", "#470137", t("Xd", "#ff61f6")),
        ("Photoshop", "#001e36", t("Ps", "#31a8ff")),
        ("Illustrator", "#3a1500", t("Ai", "#ff9a00")),
        ("After Effects", "#1d0a5c", t("Ae", "#b3a0ff")),
        ("Canva", "#00b8c4", text("Canva", 50, 62, 36)),
    ]
    out, css = [], ""
    for i, (name, c, logo) in enumerate(cans):
        cx = 98 + i * 108 + (32 if i > 2 else 0)
        out.append(f'''<g transform="translate({cx} 108)"><g class="can" style="animation-delay:{i * 1.2 - 12:.1f}s">
<path d="M-34 8L-40 20V124L-34 136H34L40 124V20L34 8Z" fill="{c}"/><path d="M-34 8Q0 0 34 8L40 20H-40Z" fill="#c9cfe6"/><path d="M-40 124H40L34 136Q0 143 -34 136Z" fill="#98a0c0"/>
<g transform="translate(-30 42) scale(.6)">{logo}</g><path d="M-40 20H40V124H-40Z" fill="url(#shine)"/></g></g>
{text(name, cx, 286, 19, fill="#1a1035")}
<rect x="{cx - 30}" y="306" width="60" height="22" rx="11" fill="#1c1440" stroke="#4a3a8c" stroke-width="2"/><rect class="btn" style="animation-delay:{i * 1.2 - 12:.1f}s" x="{cx - 26}" y="310" width="52" height="14" rx="7" fill="{'#29d9ff' if i < 3 else RED}"/>''')
    css = """@keyframes can{0%,8%,100%{transform:none}3%{transform:translateY(-9px)}}.can{animation:can 12s ease-in-out infinite}
@keyframes btn{0%,9%{opacity:1}11%,100%{opacity:.28}}.btn{animation:btn 12s linear infinite both}"""
    body = f'''<rect width="{W}" height="{H}" rx="18" fill="#160c36"/><rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="16" fill="none" stroke="#4a3a8c" stroke-width="3"/>
{text("TOOLBOX", 36, 62, 38, fill=CYAN, anchor="start", track=5)}{text("INSERT COFFEE", 1164, 60, 28, fill="#ffd3e6", anchor="end", track=3)}
<rect x="32" y="86" width="350" height="210" rx="8" fill="url(#cold)"/><rect x="398" y="86" width="770" height="210" rx="8" fill="url(#hot)"/>
<path d="M32 249H382M398 249H1168" stroke="#fff" stroke-width="7" opacity=".9"/>
{"".join(out)}
<rect x="32" y="344" width="350" height="34" rx="6" fill="#0a63d6"/>{text("CODE", 48, 369, 23, anchor="start", track=2)}{text("COLD", 366, 369, 23, anchor="end", track=2)}
<rect x="398" y="344" width="770" height="34" rx="6" fill="#d31f3c"/>{text("DESIGN", 414, 369, 23, anchor="start", track=2)}{text("HOT", 1152, 369, 23, anchor="end", track=2)}
<rect x="398" y="394" width="560" height="40" rx="8" fill="#070314" stroke="#4a3a8c" stroke-width="2"/><path d="M402 398H954L940 412H416Z" fill="#241650"/>
<rect x="980" y="394" width="118" height="40" rx="6" fill="#070314" stroke="#4a3a8c" stroke-width="2"/>{text("24/7", 1039, 423, 25, "mono", "#ff6b7d")}
<rect x="1118" y="394" width="50" height="40" rx="6" fill="#c9cfe6"/><path d="M1143 402V426" stroke="#160c36" stroke-width="5" stroke-linecap="round"/>'''
    defs = '''<linearGradient id="cold" x2="0" y2="1"><stop stop-color="#eaf8ff"/><stop offset="1" stop-color="#9fd4f7"/></linearGradient><linearGradient id="hot" x2="0" y2="1"><stop stop-color="#fff3ea"/><stop offset="1" stop-color="#ffbfae"/></linearGradient>
<linearGradient id="shine"><stop stop-color="#000" stop-opacity=".35"/><stop offset=".2" stop-color="#fff" stop-opacity=".3"/><stop offset=".36" stop-color="#fff" stop-opacity="0"/><stop offset=".75" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></linearGradient>'''
    save("toolbox.svg", W, H, "Vending machine of tools. Code: Swift, Flutter, Git. Design: Figma, Sketch, Adobe XD, Photoshop, Illustrator, After Effects, Canva", body, defs, css)


# ---------------------------------------------------------------- visitor panel
def visitors():
    """Everything except the digits, which scripts/visitors.py fills in daily."""
    W, H = 1200, 190
    lamp = lambda x, d: f'''<g class="l" style="animation-delay:{d}s;transform-origin:{x}px 0"><path d="M{x} 0V34" stroke="#6a5f8f" stroke-width="4"/>
<ellipse cx="{x}" cy="88" rx="46" ry="48" fill="{RED}" opacity=".6" filter="url(#glow)"/><ellipse cx="{x}" cy="88" rx="46" ry="48" fill="url(#lamp)"/>
<path d="M{x - 38} 62Q{x} 72 {x + 38} 62M{x - 45} 82Q{x} 93 {x + 45} 82M{x - 44} 102Q{x} 113 {x + 44} 102M{x - 33} 121Q{x} 130 {x + 33} 121" fill="none" stroke="#7d0f2b" stroke-width="2.5" opacity=".7"/>
<path d="M{x - 22} 36h44v9h-44zM{x - 22} 131h44v9h-44z" fill="#1a0b26"/><path d="M{x} 140V166" stroke="{AMBER}" stroke-width="5" stroke-linecap="round"/></g>'''
    body = f'''<rect width="{W}" height="{H}" rx="18" fill="url(#sky)"/>{lamp(86, 0)}{lamp(1114, -2)}
{text("WELCOME!", 180, 98, 58, fill="#ffd3e6", anchor="start", track=4)}
{text("PROFILE VISITORS", 182, 136, 25, fill="#b9a9ea", anchor="start", track=2)}
<rect x="516" y="36" width="512" height="118" rx="12" fill="{AMBER}" opacity=".4" filter="url(#glow)"/><rect x="516" y="36" width="512" height="118" rx="12" fill="#0c0620" stroke="{AMBER}" stroke-width="4"/>
{{{{DIGITS}}}}'''
    defs = f'''<linearGradient id="sky"><stop stop-color="#3a1159"/><stop offset=".5" stop-color="#140932"/><stop offset="1" stop-color="#3a1159"/></linearGradient>
<radialGradient id="lamp"><stop stop-color="#ffd08a"/><stop offset=".55" stop-color="#ff5a4d"/><stop offset="1" stop-color="#c81f45"/></radialGradient>'''
    css = "@keyframes l{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}.l{animation:l 5s ease-in-out infinite}"
    save("../scripts/visitors.template.svg", W, H, "{{COUNT}} profile visitors", body, defs, css)


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    header()
    signs()
    machine()
    visitors()
