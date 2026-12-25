"""Render assets/header-{dark,light}.svg. Run by hand after changing the design."""
from pathlib import Path

THEMES = {
    "dark": dict(bg="#0d1117", line="#30363d", fg="#e6edf3", dim="#8b949e", hot="#f2a65a", net="#58b6a9"),
    "light": dict(bg="#ffffff", line="#d0d7de", fg="#1f2328", dim="#59636e", hot="#b35900", net="#1b7f72"),
}
NODES = [(560, 62), (668, 44), (776, 84), (590, 160), (700, 132), (790, 190), (668, 208)]
LINKS = [(0, 1), (1, 2), (0, 3), (0, 4), (1, 4), (2, 4), (3, 4), (4, 5), (2, 5), (3, 6), (4, 6), (5, 6)]
ACTIVE = [(3, 4), (4, 2), (0, 1), (6, 5), (4, 6)]


def render(c):
    def path(a, b):
        return "M{} {}L{} {}".format(*NODES[a], *NODES[b])

    links = "".join(f'<path d="{path(a, b)}"/>' for a, b in LINKS)
    packets = "".join(
        f'<path class="p" style="animation-delay:{-i * 0.9:.1f}s" pathLength="100" d="{path(a, b)}"/>'
        for i, (a, b) in enumerate(ACTIVE)
    )
    nodes = "".join(
        f'<rect x="{x - 9}" y="{y - 9}" width="18" height="18" rx="4"/>' for x, y in NODES
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 250" role="img" aria-labelledby="t">
<title id="t">AH MZ as a hex dump, 41 48 20 4d 5a, wired into a small cluster of nodes</title>
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace}}
.p{{stroke-dasharray:7 100;stroke-dashoffset:7;animation:go 4.5s linear infinite}}
.cur{{animation:blink 1.2s steps(1) infinite}}
@keyframes go{{60%,100%{{stroke-dashoffset:-100}}}}
@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.p{{display:none}}.cur{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="839" height="249" rx="10" fill="{c['bg']}" stroke="{c['line']}"/>
<text x="36" y="58" font-size="17" fill="{c['dim']}">$ xxd -g1 ahmz</text>
<text x="36" y="122" font-size="38" font-weight="600" fill="{c['fg']}" xml:space="preserve">41 48 20 <tspan fill="{c['hot']}">4d 5a</tspan></text>
<text x="36" y="172" font-size="28" fill="{c['fg']}" xml:space="preserve">AH <tspan fill="{c['hot']}">MZ</tspan></text>
<rect class="cur" x="126" y="149" width="14" height="28" fill="{c['dim']}"/>
<text x="36" y="216" font-size="17" fill="{c['dim']}">from machine code to clusters</text>
<path d="M366 109H470L551 62" fill="none" stroke="{c['hot']}" stroke-width="1.5" stroke-dasharray="3 5"/>
<g fill="none" stroke="{c['line']}" stroke-width="1.5">{links}</g>
<g fill="none" stroke="{c['net']}" stroke-width="4" stroke-linecap="round">{packets}</g>
<g fill="{c['bg']}" stroke="{c['net']}" stroke-width="2">{nodes}</g>
</svg>
"""


for name, colors in THEMES.items():
    Path(__file__).parents[1].joinpath(f"assets/header-{name}.svg").write_text(render(colors))
