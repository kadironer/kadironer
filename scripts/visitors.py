"""Write the profile visitor count into the neon panel.

The README loads a 1px Komarev image that counts visits; this reads the total.
If the service is down, the last published panel is kept.
"""
import pathlib
import re
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from neon import GLYPHS, tube

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets" / "visitors.svg"
BASE = 254  # carries over the total from the previous counter
URL = f"https://komarev.com/ghpvc/?username=kadironer&base={BASE}"


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (profile-readme)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        texts = re.findall(r"<text[^>]*>\s*([\d,.]+)\s*</text>", r.read().decode())
    return int(re.sub(r"\D", "", texts[-1]))


def digits(count):
    s = f"{count:07d}"
    lead = len(s) - len(str(count))
    pitch, scale, out = 70, .72, []
    for i, c in enumerate(s):
        cx = 772 + (i - (len(s) - 1) / 2) * pitch
        w, d = GLYPHS[c]
        at = f'transform="translate({cx - w * scale / 2:.1f} 59) scale({scale})"'
        if i < lead:  # unlit tubes
            out.append(f'<path {at} d="{d}" fill="none" stroke="#4a3670" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            out.append(f"<g {at}>{tube(d, '#ff9d2e', 10)}</g>")
    return "".join(out)


if __name__ == "__main__":
    try:
        n = fetch()
    except Exception as e:
        print("Counter unavailable, keeping the last panel:", e)
        sys.exit(0)
    svg = (HERE / "visitors.template.svg").read_text(encoding="utf-8")
    OUT.write_text(svg.replace("{{DIGITS}}", digits(n)).replace("{{COUNT}}", str(n)), encoding="utf-8", newline="\n")
    print(n, "visitors")
