#!/usr/bin/env python3
"""Builds the profile's SVG header and project cards, in dark and light.

GitHub READMEs can't use CSS, but they render SVG images, so every card is
an SVG with its logo embedded (an <img>-loaded SVG can't fetch other files).

Edit HEADER or CARDS below, then run:  python3 profile/build.py
"""
import base64
import re
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
ASSETS = HERE / "assets"
OUT = HERE / "svg"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": dict(card="#11161d", tile="#0b0f14", border="#262d37", text="#e6edf3",
                 muted="#9198a1", faint="#6e7681", chip="#1a2029", dot="#1d242e", glow=".16"),
    "light": dict(card="#fbfcfd", tile="#ffffff", border="#d8dee4", text="#1f2328",
                  muted="#59636e", faint="#818b98", chip="#eef1f4", dot="#e6eaef", glow=".10"),
}

HEADER = dict(
    name="rohan malla",
    line="cs @ georgia tech  ·  prev swe intern @ docusign",
    tags=["cpus", "servers", "trading systems"],
    now="building a risc-v core and a c++ orderbook",
)

# key, logo file, title, description, stat, stack, accent (dark, light).
# Logos marked "mono" are white artwork: their white turns dark on the light theme.
CARDS = [
    ("reaper", "reaper.svg", "reaper", "course seat tracker for georgia tech", "1.7k users",
     "react pwa · lambda · dynamodb", ("#d4a72c", "#9a6700")),
    ("bagwork", "bagwork.svg", "bagwork", "ai resume tailoring platform", "750+ users",
     "next.js · aws · pgvector", ("#4c8dff", "#0550ae")),
    ("xeon-bmc", "xeon-bmc.svg", "xeon-bmc", "phone dashboard for my dual-xeon server", "512 gb optane",
     "python · ipmi · web push", ("#3fb950", "#1a7f37")),
    ("hive", "hive.webp", "hive", "multiprocessor cpu architecture", "patent pending",
     "microarchitecture · dispatch", ("#e3b341", "#9a6700")),
    ("imc", "imc.svg mono", "imc prosperity 4", "algorithmic trading competition", "798th / 20k",
     "python · options · market making", ("#bc8cff", "#8250df")),
    ("rebalance", "rebalance.svg", "rebalance", "regime signal for leveraged etfs", "2.5x / 1x / 0.5x",
     "python · lambda · next.js", ("#56d4bc", "#0f7b6c")),
    ("finsight", "finsight.svg mono", "finsight", "agent that reads sec filings", "gtc finalist",
     "langgraph · nemotron · xbrl", ("#76b900", "#4d7c0f")),
    ("deeponet", "deeponet.png", "deeponet", "neural operator that solves pdes", "track winner",
     "pytorch · scientific ml", ("#ff7b5c", "#c4321b")),
]

# Row label, then (label, simple-icons file in assets/skills or None).
SKILLS = [
    ("languages", [("python", "python"), ("c++", "cplusplus"), ("typescript", "typescript"),
                   ("c#", "dotnet"), ("java", "openjdk"), ("go", "go"), ("rust", "rust")]),
    ("systems", [("linux", "linux"), ("risc-v", "riscv"), ("verilog", None), ("docker", "docker"),
                 ("kubernetes", "kubernetes"), ("git", "git")]),
    ("cloud & data", [("aws", "amazonwebservices"), ("postgres", "postgresql"), ("redis", "redis"),
                      ("next.js", "nextdotjs"), ("react", "react"), ("fastapi", "fastapi")]),
    ("ml & quant", [("pytorch", "pytorch"), ("langgraph", "langchain"), ("scikit-learn", "scikitlearn"),
                    ("numpy", "numpy"), ("pandas", "pandas")]),
]

MIME = {".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp"}


def data_uri(name, theme):
    file, _, flag = name.partition(" ")
    path = ASSETS / file
    raw = path.read_bytes()
    if flag == "mono" and theme == "light":
        raw = raw.replace(b'"#ffffff"', b'"#1f2328"').replace(b'"#fbfbfb"', b'"#1f2328"')
    return f"data:{MIME[path.suffix]};base64,{base64.b64encode(raw).decode()}"


def chip_width(text, size=11):
    return int(len(text) * size * 0.62) + 20


STYLE = f"""<style>
  .sans {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; }}
</style>"""


def header(t, theme):
    w, h = 840, 196
    ax, ay, ar = 92, 98, 56  # logo tile centre and half-width
    tags, x = [], 176
    for tag in HEADER["tags"]:
        cw = chip_width(tag)
        tags.append(
            f'<rect x="{x}" y="124" width="{cw}" height="24" rx="12" fill="{t["chip"]}" stroke="{t["border"]}"/>'
            f'<text x="{x + cw / 2}" y="140" text-anchor="middle" class="mono" font-size="11" fill="{t["muted"]}">{escape(tag)}</text>'
        )
        x += cw + 8
    mark = data_uri("mark-white.svg mono", theme)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>
  .sans {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; }}
  .pulse {{ animation: pulse 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes pulse {{ 0%, 100% {{ opacity: .35; transform: scale(1); }} 60% {{ opacity: 0; transform: scale(2.6); }} }}
</style>
<defs>
  <clipPath id="card"><rect width="{w}" height="{h}" rx="16"/></clipPath>
  <linearGradient id="tileGlow" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4c8dff" stop-opacity="{t["glow"]}"/><stop offset=".6" stop-color="#4c8dff" stop-opacity="0"/><stop offset="1" stop-color="#3fb950" stop-opacity="{t["glow"]}"/></linearGradient>
  <pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{t["dot"]}"/></pattern>
  <radialGradient id="glowA" cx="1" cy="0" r=".75"><stop offset="0" stop-color="#4c8dff" stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="#4c8dff" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowB" cx=".72" cy="1.1" r=".55"><stop offset="0" stop-color="#3fb950" stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="#3fb950" stop-opacity="0"/></radialGradient>
  <linearGradient id="fade" x1="0" x2="1"><stop offset=".25" stop-color="{t["card"]}"/><stop offset="1" stop-color="{t["card"]}" stop-opacity="0"/></linearGradient>
</defs>
<g clip-path="url(#card)">
  <rect width="{w}" height="{h}" fill="{t["card"]}"/>
  <rect width="{w}" height="{h}" fill="url(#dots)"/>
  <rect width="{w}" height="{h}" fill="url(#fade)"/>
  <rect width="{w}" height="{h}" fill="url(#glowA)"/>
  <rect width="{w}" height="{h}" fill="url(#glowB)"/>
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{t["border"]}"/>
<rect x="{ax - ar}" y="{ay - ar}" width="{ar * 2}" height="{ar * 2}" rx="26" fill="{t["tile"]}" stroke="{t["border"]}"/>
<rect x="{ax - ar}" y="{ay - ar}" width="{ar * 2}" height="{ar * 2}" rx="26" fill="url(#tileGlow)"/>
<image href="{mark}" x="{ax - 34}" y="{ay - 34}" width="68" height="68"/>
<text x="176" y="80" class="sans" font-size="34" font-weight="650" letter-spacing="-.6" fill="{t["text"]}">{escape(HEADER["name"])}</text>
<text x="176" y="108" class="sans" font-size="15" fill="{t["muted"]}">{escape(HEADER["line"])}</text>
{"".join(tags)}
<rect x="540" y="115" width="272" height="42" rx="10" fill="{t["tile"]}" stroke="{t["border"]}"/>
<circle cx="556" cy="136" r="4" fill="#3fb950" class="pulse"/>
<circle cx="556" cy="136" r="4" fill="#3fb950"/>
<text x="569" y="132" class="mono" font-size="10" fill="{t["faint"]}">now</text>
<text x="569" y="147" class="sans" font-size="11.5" fill="{t["text"]}">{escape(HEADER["now"])}</text>
</svg>
'''


def card(t, theme, key, logo, title, desc, stat, stack, accent):
    w, h = 410, 120
    sw = chip_width(stat)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{STYLE}
<defs>
  <clipPath id="c-{key}"><rect width="{w}" height="{h}" rx="14"/></clipPath>
  <radialGradient id="g-{key}" cx="0" cy="0" r=".9"><stop offset="0" stop-color="{accent}" stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
</defs>
<g clip-path="url(#c-{key})">
  <rect width="{w}" height="{h}" fill="{t["card"]}"/>
  <rect width="{w}" height="{h}" fill="url(#g-{key})"/>
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{t["border"]}"/>
<rect x="20" y="20" width="48" height="48" rx="12" fill="{t["tile"]}" stroke="{t["border"]}"/>
<image href="{data_uri(logo, theme)}" x="27" y="27" width="34" height="34" preserveAspectRatio="xMidYMid meet"/>
<text x="84" y="40" class="sans" font-size="16" font-weight="600" fill="{t["text"]}">{escape(title)}</text>
<text x="84" y="61" class="sans" font-size="13" fill="{t["muted"]}">{escape(desc)}</text>
<rect x="{w - 20 - sw}" y="22" width="{sw}" height="22" rx="11" fill="{accent}" fill-opacity=".13" stroke="{accent}" stroke-opacity=".35"/>
<text x="{w - 20 - sw / 2}" y="37" text-anchor="middle" class="mono" font-size="11" fill="{accent}">{escape(stat)}</text>
<line x1="20" y1="82" x2="{w - 20}" y2="82" stroke="{t["border"]}" stroke-dasharray="2 4"/>
<text x="20" y="104" class="mono" font-size="11" fill="{t["faint"]}">{escape(stack)}</text>
</svg>
'''


def icon_path(name):
    svg = (ASSETS / "skills" / f"{name}.svg").read_text()
    return re.search(r'<path d="([^"]+)"', svg).group(1)


def skills(t):
    w, row_h, top = 840, 44, 24
    h = top * 2 + row_h * len(SKILLS) - 12
    rows = []
    for i, (label, items) in enumerate(SKILLS):
        y = top + i * row_h
        rows.append(f'<text x="28" y="{y + 19}" class="mono" font-size="11" fill="{t["faint"]}">{escape(label)}</text>')
        x = 150
        for text, icon in items:
            tw = int(len(text) * 12.5 * 0.56)
            cw = (36 if icon else 16) + tw + 12
            rows.append(f'<rect x="{x}" y="{y}" width="{cw}" height="30" rx="9" fill="{t["chip"]}" stroke="{t["border"]}"/>')
            tx = x + 12
            if icon:
                rows.append(f'<path transform="translate({x + 11} {y + 8}) scale({14 / 24})" d="{icon_path(icon)}" fill="{t["muted"]}"/>')
                tx = x + 32
            rows.append(f'<text x="{tx}" y="{y + 19.5}" class="sans" font-size="12.5" fill="{t["text"]}">{escape(text)}</text>')
            x += cw + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{STYLE}
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="{t["card"]}" stroke="{t["border"]}"/>
{chr(10).join(rows)}
</svg>
'''


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    for theme, t in THEMES.items():
        (OUT / f"header-{theme}.svg").write_text(header(t, theme))
        (OUT / f"skills-{theme}.svg").write_text(skills(t))
        for key, logo, title, desc, stat, stack, (dark, light) in CARDS:
            accent = dark if theme == "dark" else light
            (OUT / f"{key}-{theme}.svg").write_text(card(t, theme, key, logo, title, desc, stat, stack, accent))
    print(f"wrote {len(list(OUT.glob('*.svg')))} svgs to {OUT}")


if __name__ == "__main__":
    main()
