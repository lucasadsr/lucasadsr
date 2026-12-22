"""Palette and SVG building blocks shared by the profile generators.

Animation rule: base attributes always hold the FINAL state, so a viewer that
does not run animations shows the full card instead of an empty one.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent

BG, PANEL, BAR, BORDER = "#09090b", "#101013", "#18181b", "#27272a"
TEXT, SOFT, MUTED, FAINT = "#f4f4f5", "#c4c4cc", "#8b8b96", "#3f3f46"
EMERALD, MINT, CYAN = "#10b981", "#34d399", "#22d3ee"
ROSE, AMBER, VIOLET = "#fb7185", "#fbbf24", "#a78bfa"

SANS = "Inter,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Code',Consolas,'SF Mono',Menlo,monospace"


def esc(s):
    return escape(str(s), quote=True)


def save(name, w, h, body, title):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{esc(title)}</title>\n{body}\n</svg>\n",
        encoding="utf-8", newline="\n",
    )


def t(x, y, s, size=14, fill=TEXT, font=SANS, weight=400, anchor="start", track=0):
    ls = f' letter-spacing="{track}"' if track else ""
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls}>{esc(s)}</text>')


def panel(w, h, x=0, y=0, fill=PANEL):
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="12" '
            f'fill="{fill}" stroke="{BORDER}"/>')


def appear(body, delay, dur=.45, rise=8):
    """Fade and slide in; without animation the content is already visible."""
    total = delay + dur
    k = delay / total
    return (f'<g><animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.3f};1" dur="{total:.2f}s"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 {rise};0 {rise};0 0" '
            f'keyTimes="0;{k:.3f};1" dur="{total:.2f}s"/>{body}</g>')


def pulse(cx, cy, r, color):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" opacity="0">'
            f'<animate attributeName="r" values="{r};{r * 2.6:.1f}" dur="2s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".8;0" dur="2s" repeatCount="indefinite"/></circle>')


def chips(x, y, labels, color, size=11):
    out = []
    for lab in labels:
        w = round(len(lab) * size * .62) + 20
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="6" fill="{color}" fill-opacity=".1" '
                   f'stroke="{color}" stroke-opacity=".4"/>'
                   + t(x + w / 2, y + 16, lab, size, color, MONO, 600, "middle"))
        x += w + 7
    return "".join(out)


def wrap(s, n):
    lines, cur = [], ""
    for word in s.split():
        if cur and len(cur) + len(word) + 1 > n:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]
