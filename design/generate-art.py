"""Build standalone profile SVGs. See design/README.md for the inputs."""
import argparse
from html import escape
from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path
from xml.etree import ElementTree

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
parser = argparse.ArgumentParser()
parser.add_argument("--font", type=Path, required=True)
parser.add_argument("--icons", type=Path, required=True)
args = parser.parse_args()
fonts = {w: instantiateVariableFont(TTFont(args.font), {"wght": w}) for w in (520, 660, 780)}


def label(value, x, y, size, color, weight=660, tracking=-0.035, center=False):
    font = fonts[weight]
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    em = font["head"].unitsPerEm
    scale = size / em
    offset, paths = 0, []
    for char in value:
        glyph = glyphs[cmap[ord(char)]]
        pen = SVGPathPen(glyphs)
        glyph.draw(pen)
        if pen.getCommands():
            paths.append(f'<path transform="translate({offset})" d="{pen.getCommands()}"/>')
        offset += glyph.width + round(tracking * em)
    if center:
        x -= (offset - round(tracking * em)) * scale / 2
    return (f'<g fill="{color}" transform="translate({x:.2f} {y}) scale({scale} {-scale})">'
            + "".join(paths) + "</g>")


def save(name, height, title, body, style=""):
    css = ("<style>" + style + "\n@media (prefers-reduced-motion: reduce){"
           "*{animation:none!important}}</style>") if style else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" '
           f'viewBox="0 0 1200 {height}" role="img" aria-labelledby="title">\n'
           f'<title id="title">{escape(title)}</title>\n{css}\n{body}\n</svg>\n')
    ElementTree.fromstring(svg)
    (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8")


STACK_TITLE = "Rust · C# · Swift · TypeScript · React · PostgreSQL"


def stack(theme, compact=False):
    dark = theme == "dark"
    ink = "#f2f4fa" if dark else "#181b22"
    tools = [
        ("Rust", "rust", ink),
        ("C#", "csharp", "#bd92ff" if dark else "#6927bb"),
        ("Swift", "swift", "#ff744a" if dark else "#e04413"),
        ("TypeScript", "typescript", "#60aaff" if dark else "#2664b2"),
        ("React", "react", "#61dafb" if dark else "#057798"),
        ("PostgreSQL", "postgresql", "#8ab6eb" if dark else "#336791"),
    ]
    parts = []
    for i, (name, slug, color) in enumerate(tools):
        cx = (i % 3 if compact else i) * 200 + 100
        icon = ElementTree.parse(args.icons / f"{slug}.svg")
        path = icon.find("{http://www.w3.org/2000/svg}path").get("d")
        if compact:
            parts.append(f'<g transform="translate(0 {296*(i//3)}) scale(2)">')
        parts.append(f'<path fill="{color}" transform="translate({cx-33} 16) scale(2.75)" d="{path}"/>')
        parts.append(label(name, cx, 126, 30, ink, center=True))
        if compact:
            parts.append("</g>")
    return "\n".join(parts)


# GitHub rewrites color-scheme queries for an explicit profile theme.
# Keep the narrow media query independent and paint a matching background.
def mobile_stack():
    css = ".night{display:none}@media(prefers-color-scheme:dark){.day{display:none}.night{display:inline}}"
    groups = []
    for cls, theme, bg in (("day", "light", "#f6f8fa"), ("night", "dark", "#10151c")):
        groups.append(f'<g class="{cls}"><rect width="1200" height="632" rx="36" fill="{bg}"/>'
                      f'<g transform="translate(0 20)">{stack(theme, compact=True)}</g></g>')
    save("stack-mobile", 632, STACK_TITLE, "\n".join(groups), css)


def knot():
    # A tube sampled on a trefoil. Each rib projects to an ellipse with its
    # minor axis parallel to the projected tangent. Paint the far side first.
    ribs = []
    for i in range(204):
        t = i * 2 * pi / 204
        x, y = sin(t) + 2*sin(2*t), cos(t) - 2*cos(2*t)
        z = -sin(3*t)
        dx, dy = cos(t) + 4*cos(2*t), -sin(t) + 4*sin(2*t)
        dz = -3*cos(3*t)
        angle = degrees(atan2(dy, dx))
        minor = max(0.7, 64*abs(dz)/hypot(dx, dy, dz))
        depth = (z + 1) / 2
        core = f"#{int(50 + 161*depth):02x}{int(13 + 39*depth):02x}08"
        edge = f"#{int(208 + 47*depth):02x}{int(45 + 114*depth):02x}{int(7 + 82*depth):02x}"
        ribs.append((z, f'<ellipse transform="translate({x*58:.2f} {y*58:.2f}) rotate({angle:.2f})" '
                        f'rx="{minor:.2f}" ry="64" fill="{core}" stroke="{edge}" stroke-width="2.7"/>'))
    return "\n".join(rib for _, rib in sorted(ribs))


MOTION = """
.turn{animation:turn 30s linear infinite}
@keyframes turn{from{transform:rotate(-22deg)}to{transform:rotate(338deg)}}
"""


def hero(theme, tr):
    dark = theme == "dark"
    bg, ink = ("#151516", "#fff9ef") if dark else ("#f7f4ee", "#181718")
    accent = "#ff6029" if dark else "#df4008"
    role = "Yazılım geliştirici ve tasarımcı" if tr else "Full-stack developer & designer"
    body = f'<rect width="1200" height="520" rx="28" fill="{bg}"/>'
    body += label("Melih", 55, 186, 161, ink, 780, -.052)
    body += label("Güçlü", 55, 345, 161, ink, 780, -.052)
    body += f'<circle cx="511" cy="330" r="16" fill="{accent}"/>'
    body += label(role, 64, 454, 36, ink, 520)
    body += f'<g transform="translate(900 260)"><g class="turn">{knot()}</g></g>'
    save("melih-" + theme + ("-tr" if tr else ""), 520, "Melih Güçlü — " + role, body, MOTION)


mobile_stack()
for theme in ("dark", "light"):
    save(f"stack-{theme}", 148, STACK_TITLE, stack(theme))
    for tr in (False, True):
        hero(theme, tr)
