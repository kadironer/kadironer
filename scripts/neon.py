"""Shared neon drawing helpers (standard library only)."""

# Hand-drawn single-stroke glyphs on a 100-unit cap height: (width, path)
GLYPHS = {
    "K": (58, "M4 0V100M56 0L6 57M24 42L58 100"),
    "A": (70, "M2 100L35 0L68 100M14 68H56"),
    "D": (62, "M4 0V100H24Q62 100 62 50Q62 0 24 0Z"),
    "I": (8, "M4 0V100"),
    "R": (58, "M4 100V0H32Q56 0 56 27Q56 54 32 54H4M32 54L58 100"),
    "Ö": (76, "M38 0C62 0 74 22 74 50C74 78 62 100 38 100C14 100 2 78 2 50C2 22 14 0 38 0ZM24 -22h.1M52 -22h.1"),
    "N": (60, "M4 100V0L56 100V0"),
    "E": (50, "M50 0H4V100H50M4 48H42"),
    "0": (60, "M30 0C48 0 58 20 58 50C58 80 48 100 30 100C12 100 2 80 2 50C2 20 12 0 30 0Z"),
    "1": (32, "M4 20L26 0V100"),
    "2": (58, "M4 26C4 8 14 0 28 0C44 0 54 10 54 28C54 48 30 64 4 100H56"),
    "3": (58, "M6 14C12 4 20 0 30 0C44 0 52 10 52 24C52 40 42 47 26 47C44 47 56 56 56 73C56 90 44 100 28 100C16 100 8 95 3 86"),
    "4": (60, "M44 100V0L2 70H58"),
    "5": (58, "M50 0H12L8 44C14 38 20 36 29 36C46 36 56 48 56 67C56 88 44 100 28 100C16 100 8 95 3 86"),
    "6": (60, "M46 4C20 10 4 36 4 66C4 88 14 100 30 100C46 100 56 88 56 69C56 51 46 40 31 40C17 40 6 50 4 66"),
    "7": (56, "M4 0H54L22 100"),
    "8": (60, "M30 0C44 0 52 9 52 23C52 37 44 46 30 46C16 46 8 37 8 23C8 9 16 0 30 0ZM30 46C47 46 57 56 57 73C57 90 47 100 30 100C13 100 3 90 3 73C3 56 13 46 30 46Z"),
    "9": (60, "M14 96C40 90 56 64 56 34C56 12 46 0 30 0C14 0 4 12 4 31C4 49 14 60 29 60C43 60 54 50 56 34"),
}


def layout(text, gap=26, space=60):
    """Return ([(char, x)], total width) in glyph units."""
    out, x = [], 0
    for c in text:
        if c == " ":
            x += space - gap
            continue
        out.append((c, x))
        x += GLYPHS[c][0] + gap
    return out, x - gap


def tube(d, color, w=9, core="#fff", glow="tube"):
    """One neon tube: halo, coloured glass, hot core."""
    s = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    return (
        f'<path d="{d}" {s} stroke="{color}" stroke-width="{w * 1.5:.1f}" filter="url(#{glow})"/>'
        f'<path d="{d}" {s} stroke="{color}" stroke-width="{w}"/>'
        f'<path d="{d}" {s} stroke="{core}" stroke-width="{w * .36:.1f}" opacity=".92"/>'
    )


_BLUR = (
    '<feGaussianBlur stdDeviation="13" result="a"/><feGaussianBlur in="SourceGraphic" stdDeviation="4" result="b"/>'
    '<feMerge><feMergeNode in="a"/><feMergeNode in="a"/><feMergeNode in="b"/></feMerge></filter>'
)
# "tube" uses a fixed box around one glyph, so narrow ones like 1 and I are not clipped
GLOW = (
    f'<filter id="glow" x="-60%" y="-60%" width="220%" height="220%">{_BLUR}'
    f'<filter id="tube" x="-50" y="-70" width="180" height="220" filterUnits="userSpaceOnUse">{_BLUR}'
)
