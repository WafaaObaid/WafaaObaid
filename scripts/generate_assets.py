#!/usr/bin/env python3
"""
Generates every SVG used by the profile README.

    python3 scripts/generate_assets.py

Output goes to assets/ and assets/generated/.
Rules every asset follows so it renders on GitHub:
  - pure SVG + CSS keyframe animation (no <script>, no foreignObject, no external fonts or images)
  - system font stacks only
  - self-contained dark panels, so they read the same on GitHub's light and dark themes
  - prefers-reduced-motion switches animation off
"""
import math
import os
import random
import textwrap
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
G = os.path.join(A, "generated")
os.makedirs(G, exist_ok=True)

# ── Palette (the profile's existing purple identity) ────────────────────────
DEEP = "#4C1D95"
PRIMARY = "#6D28D9"
VIOLET = "#7C3AED"
LAV = "#C4B5FD"
LIGHT = "#E9D5FF"
BG = "#211A35"
MID = "#7855B5"
# tonal variations derived from the palette above
BG_DEEP = "#181226"   # BG, darker
BG_RAISED = "#2B2147"  # BG, lighter
MUTED = "#B7A6DD"     # LAV, desaturated for body copy

SERIF = "Georgia,'Iowan Old Style','Palatino Linotype',Palatino,'Times New Roman',serif"
SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def esc(s):
    return escape(s, {'"': "&quot;"})


def write(path, w, h, body, css="", defs=""):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'font-family="{SANS}">'
        f"<defs>{defs}<style>{css}{REDUCED}</style></defs>{body}</svg>\n"
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"{os.path.relpath(path, ROOT):42s} {len(svg):6d} bytes")


def grad(id_, stops, x2=1, y2=0):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{op}"' if op is not None else "") + "/>"
                for o, c, op in stops)
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def panel(w, h, rx=18, fill="url(#panel)"):
    return (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" fill="{fill}" '
            f'stroke="{MID}" stroke-opacity=".55"/>')


PANEL_DEF = grad("panel", [(0, BG_RAISED, None), (1, BG, None)], 1, 1)
TEXT_DEF = grad("tx", [(0, LIGHT, None), (1, LAV, None)])
ACC_DEF = grad("acc", [(0, DEEP, None), (.5, VIOLET, None), (1, LAV, None)])


def runner(w, h, rx, delay=0, dur=10):
    """A soft light that travels around the card border."""
    return (f'<rect class="run" x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" fill="none" '
            f'stroke="url(#acc)" stroke-width="1.6" stroke-linecap="round" pathLength="1000" '
            f'stroke-dasharray="120 880" style="animation-delay:{delay}s;animation-duration:{dur}s"/>')


RUN_CSS = "@keyframes run{to{stroke-dashoffset:-1000}}.run{animation:run 10s linear infinite}"


# ═══════════════════════════════ HERO ═══════════════════════════════════════
def hero():
    W, H = 900, 320
    phrases = ["Artificial Intelligence", "Data Science", "Software Engineering",
               "Generative AI & LLMs", "Intelligent Agents", "Research & Innovation"]
    slot, T = 4.0, 4.0 * len(phrases)
    fs, cw = 22, 13.2  # mono size / approximate advance
    x0, y0 = 84, 262

    css = [
        ".drift{animation:drift 20s linear infinite}@keyframes drift{to{transform:translateX(-450px)}}",
        ".drift2{animation:drift 31s linear infinite reverse}",
        "@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}",
        ".nd{animation:pulse 3.4s ease-in-out infinite}",
        "@keyframes hub{0%{transform:scale(1);opacity:.55}100%{transform:scale(2.6);opacity:0}}",
        ".hub{transform-box:fill-box;transform-origin:center;animation:hub 3.6s ease-out infinite}",
        "@keyframes sig{to{stroke-dashoffset:-100}}",
        ".sig{stroke-dasharray:9 91;animation:sig 3.2s linear infinite}",
        "@keyframes spin{to{transform:rotate(360deg)}}",
        ".o1{transform-origin:718px 160px;animation:spin 90s linear infinite}",
        ".o2{transform-origin:718px 160px;animation:spin 140s linear infinite reverse}",
        "@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:.9}100%{transform:translateY(-70px);opacity:0}}",
        ".pt{animation:rise 9s ease-in infinite}",
        "@keyframes enter{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}",
        ".in{animation:enter 1.1s ease-out both}",
        "@keyframes blink{50%{opacity:0}}.bl{animation:blink 1s steps(1) infinite}",
        ".ty{animation:linear;animation-duration:%ss;animation-iteration-count:infinite;clip-path:inset(0 100%% 0 0)}" % T,
        ".cur{animation-duration:%ss;animation-iteration-count:infinite;animation-timing-function:linear;opacity:0}" % T,
        ".ty0{clip-path:inset(0 0 0 0)}.cur{opacity:0}",  # static fallback shows first phrase
    ]
    # typing keyframes per phrase
    for i, p in enumerate(phrases):
        n = len(p)
        wpx = n * cw
        s = i * slot / T * 100
        t1 = (i * slot + .30 * slot) / T * 100
        t2 = (i * slot + .80 * slot) / T * 100
        t3 = (i * slot + .93 * slot) / T * 100
        pre = f"0%{{clip-path:inset(0 100% 0 0)}}" if s == 0 else f"0%,{s:.3f}%{{clip-path:inset(0 100% 0 0)}}"
        css.append(
            f"@keyframes ty{i}{{{pre}"
            f"{s:.3f}%{{clip-path:inset(0 100% 0 0);animation-timing-function:steps({n},end)}}"
            f"{t1:.3f}%{{clip-path:inset(0 0 0 0)}}"
            f"{t2:.3f}%{{clip-path:inset(0 0 0 0);animation-timing-function:steps({n},end)}}"
            f"{t3:.3f}%,100%{{clip-path:inset(0 100% 0 0)}}}}"
            f".ty{i}{{animation-name:ty{i}}}"
        )
        pre_c = (f"0%{{opacity:1;transform:translateX(0)}}" if s == 0 else
                 f"0%,{max(s-.01,0):.3f}%{{opacity:0;transform:translateX(0)}}{s:.3f}%{{opacity:1;transform:translateX(0);animation-timing-function:steps({n},end)}}")
        if s == 0:
            pre_c = f"0%{{opacity:1;transform:translateX(0);animation-timing-function:steps({n},end)}}"
        css.append(
            f"@keyframes cu{i}{{{pre_c}"
            f"{t1:.3f}%{{opacity:1;transform:translateX({wpx:.1f}px)}}"
            f"{t2:.3f}%{{opacity:1;transform:translateX({wpx:.1f}px);animation-timing-function:steps({n},end)}}"
            f"{t3:.3f}%{{opacity:1;transform:translateX(0)}}"
            f"{min(t3+.01,100):.3f}%,100%{{opacity:0;transform:translateX(0)}}}}"
            f".cu{i}{{animation-name:cu{i}}}"
        )
    css.append("@media (prefers-reduced-motion:reduce){.ty:not(.ty0){display:none}.cur{display:none}.ty0{clip-path:none}}")

    # aurora waves: one period = 450px, repeated so a 450px shift loops seamlessly
    def wave(y, amp, ph=0):
        d = f"M{-450} {y}"
        for k in range(-1, 5):
            x = k * 450
            d += f" C{x+112} {y-amp}, {x+338} {y+amp}, {x+450} {y}"
        return d + f" L{4*450+450} {H} L-450 {H} Z"

    defs = (PANEL_DEF + TEXT_DEF + ACC_DEF
            + grad("bg", [(0, BG_DEEP, None), (.55, BG, None), (1, "#2E1F55", None)], 1, 1)
            + grad("au1", [(0, PRIMARY, .0), (.5, VIOLET, .30), (1, LAV, .0)], 1, 0)
            + grad("au2", [(0, DEEP, .0), (.5, MID, .30), (1, LIGHT, .0)], 1, 0)
            + '<pattern id="dots" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="%s" fill-opacity=".22"/></pattern>' % LAV
            + f'<radialGradient id="glow"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".42"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>'
            + f'<clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath>')

    b = [f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#bg)"/>',
         f'<rect width="{W}" height="{H}" fill="url(#dots)"/>',
         f'<circle cx="718" cy="160" r="250" fill="url(#glow)"/>',
         f'<g class="drift"><path d="{wave(236, 34)}" fill="url(#au1)"/></g>',
         f'<g class="drift2"><path d="{wave(262, 26)}" fill="url(#au2)" opacity=".8"/></g>']

    # orbit rings behind the network
    b.append(f'<g fill="none" stroke="{LAV}" stroke-opacity=".22" stroke-width="1">'
             f'<circle class="o1" cx="718" cy="160" r="150" stroke-dasharray="3 9"/>'
             f'<circle class="o2" cx="718" cy="160" r="196" stroke-dasharray="1 12"/></g>')

    # neural network: 4 layers
    layers = [(590, [78, 138, 198, 258]), (675, [48, 108, 168, 228, 288]),
              (760, [78, 138, 198, 258]), (845, [108, 228])]
    edges = []
    for li in range(len(layers) - 1):
        for y1 in layers[li][1]:
            for y2 in layers[li + 1][1]:
                edges.append((layers[li][0], y1, layers[li + 1][0], y2))
    b.append(f'<g stroke="{MID}" stroke-opacity=".28" stroke-width="1" fill="none">'
             + "".join(f'<path d="M{a} {b_}L{c} {d}"/>' for a, b_, c, d in edges) + "</g>")
    rnd = random.Random(7)
    chosen = rnd.sample(edges, 12)
    sig = []
    for k, (a, b_, c, d) in enumerate(chosen):
        sig.append(f'<path class="sig" pathLength="100" d="M{a} {b_}L{c} {d}" style="animation-delay:{(k*0.43)%3.2:.2f}s"/>')
    b.append(f'<g stroke="{LIGHT}" stroke-width="1.8" stroke-linecap="round" fill="none">' + "".join(sig) + "</g>")
    nodes = []
    for li, (x, ys) in enumerate(layers):
        for j, y in enumerate(ys):
            r = 9 if li == 3 else 6
            active = (li * 7 + j * 3) % 3 == 0
            fill = "url(#acc)" if active else BG
            nodes.append(f'<circle class="nd" cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{LAV}" stroke-width="1.6" '
                         f'style="animation-delay:{((li*5+j*3)%7)*0.45:.2f}s"/>')
    b.append("".join(nodes))
    for y in layers[3][1]:
        b.append(f'<circle class="hub" cx="845" cy="{y}" r="9" fill="none" stroke="{LIGHT}" stroke-width="1.4" style="animation-delay:{0 if y<150 else 1.8}s"/>')

    # floating particles
    pr = random.Random(21)
    for k in range(18):
        x, y = pr.randint(30, 870), pr.randint(120, 310)
        r = pr.choice([1.2, 1.6, 2.0, 2.4])
        b.append(f'<circle class="pt" cx="{x}" cy="{y}" r="{r}" fill="{LIGHT}" style="animation-delay:{pr.uniform(0,9):.2f}s;animation-duration:{pr.uniform(7,12):.1f}s"/>')

    # copy
    b.append(f'<g class="in"><text x="48" y="150" font-family="{SERIF}" font-size="70" font-weight="700" fill="url(#tx)" letter-spacing="-1">Wafaa Obaid</text>'
             f'<text x="50" y="196" font-size="26" font-weight="500" fill="{LAV}" letter-spacing="1.2">Computer Scientist</text>'
             f'<rect x="50" y="214" width="150" height="3" rx="1.5" fill="url(#acc)"/></g>')
    b.append(f'<text x="50" y="{y0}" font-family="{MONO}" font-size="{fs}" font-weight="700" fill="{VIOLET}">&gt;</text>')
    for i, p in enumerate(phrases):
        b.append(f'<g class="ty ty{i}"><text x="{x0}" y="{y0}" font-family="{MONO}" font-size="{fs}" font-weight="600" fill="{LIGHT}" xml:space="preserve">{esc(p)}</text></g>')
    for i, p in enumerate(phrases):
        b.append(f'<g class="cur cu{i}"><rect class="bl" x="{x0 + 1}" y="{y0 - fs + 3}" width="2.4" height="{fs}" fill="{LAV}"/></g>')
    b.append(f'</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="22" fill="none" stroke="{MID}" stroke-opacity=".6"/>')
    write(os.path.join(A, "hero.svg"), W, H, "".join(b), "".join(css), defs)


# ═══════════════════════ SECTION HEADERS ═══════════════════════════════════
def section_header(slug, title):
    W, H = 900, 64
    tw = len(title) * 15.5
    css = ("@keyframes tr{to{stroke-dashoffset:-100}}.tr{stroke-dasharray:6 94;animation:tr 4.5s linear infinite}"
           "@keyframes gl{0%,100%{opacity:.55;transform:scale(1)}50%{opacity:1;transform:scale(1.18)}}"
           ".gl{transform-box:fill-box;transform-origin:center;animation:gl 4s ease-in-out infinite}")
    sx = 34 + tw + 52
    defs = (grad("p", [(0, BG_RAISED, None), (1, BG, None)], 1, 0) + TEXT_DEF + ACC_DEF
            + f'<linearGradient id="ln" gradientUnits="userSpaceOnUse" x1="{sx:.0f}" y1="0" x2="{W-30}" y2="0">'
              f'<stop offset="0" stop-color="{LAV}" stop-opacity=".9"/><stop offset="1" stop-color="{MID}" stop-opacity="0"/></linearGradient>')
    body = (f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="url(#p)" stroke="{MID}" stroke-opacity=".5"/>'
            f'<path class="gl" d="M32 20 L36.5 29.5 L46 32 L36.5 34.5 L32 44 L27.5 34.5 L18 32 L27.5 29.5Z" fill="url(#acc)" stroke="{LAV}" stroke-width=".8"/>'
            f'<text x="62" y="42" font-family="{SERIF}" font-size="27" font-weight="700" fill="url(#tx)">{esc(title)}</text>'
            f'<path d="M{sx:.0f} 32H{W-30}" stroke="url(#ln)" stroke-width="1.5" fill="none"/>'
            f'<path class="tr" pathLength="100" d="M{sx:.0f} 32H{W-30}" stroke="{LIGHT}" stroke-width="2.2" stroke-linecap="round" fill="none"/>')
    write(os.path.join(A, f"section-{slug}.svg"), W, H, body, css, defs)


# ═══════════════════════ ABOUT EMBLEM ══════════════════════════════════════
def emblem():
    S = 260
    c = S / 2
    css = ("@keyframes spin{to{transform:rotate(360deg)}}"
           f".r1{{transform-origin:{c}px {c}px;animation:spin 40s linear infinite}}"
           f".r2{{transform-origin:{c}px {c}px;animation:spin 64s linear infinite reverse}}"
           f".r3{{transform-origin:{c}px {c}px;animation:spin 22s linear infinite}}"
           "@keyframes br{0%,100%{opacity:.7}50%{opacity:1}}.br{animation:br 5s ease-in-out infinite}")
    defs = (PANEL_DEF + TEXT_DEF + ACC_DEF
            + f'<radialGradient id="g"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".5"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>')
    body = (panel(S, S, 24)
            + f'<circle cx="{c}" cy="{c}" r="100" fill="url(#g)"/>'
            + f'<g fill="none" stroke="{LAV}">'
              f'<circle class="r1" cx="{c}" cy="{c}" r="108" stroke-opacity=".5" stroke-dasharray="2 10"/>'
              f'<circle class="r2" cx="{c}" cy="{c}" r="86" stroke-opacity=".6" stroke-dasharray="40 14 4 14"/>'
              f'<circle cx="{c}" cy="{c}" r="64" stroke-opacity=".35"/></g>'
            + f'<g class="r3"><circle cx="{c}" cy="{c-108}" r="5" fill="{LIGHT}"/><circle cx="{c+108}" cy="{c}" r="3.2" fill="{LAV}"/></g>'
            + f'<g class="r2"><circle cx="{c}" cy="{c+86}" r="4.4" fill="{VIOLET}" stroke="{LIGHT}"/></g>'
            + f'<text class="br" x="{c}" y="{c+34}" text-anchor="middle" font-family="{SERIF}" font-size="96" font-weight="700" fill="url(#tx)">W</text>')
    write(os.path.join(A, "emblem.svg"), S, S, body, css, defs)


# ═══════════════════════ BUTTONS ═══════════════════════════════════════════
def button(slug, label, glyph, w, fill_a, fill_b, h=52):
    css = ("@keyframes sw{0%{transform:translateX(-120px)}60%,100%{transform:translateX(" + str(w + 40) + "px)}}.sw{animation:sw 5s ease-in-out infinite}")
    defs = (grad("f", [(0, fill_a, None), (1, fill_b, None)]) + f'<clipPath id="c"><rect width="{w}" height="{h}" rx="{h//2}"/></clipPath>'
            + grad("s", [(0, "#fff", 0), (.5, "#fff", .22), (1, "#fff", 0)]))
    tx = 58
    body = (f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#f)"/>'
            f'<rect class="sw" x="0" y="0" width="70" height="{h}" fill="url(#s)" transform="skewX(-20)"/></g>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{h//2}" fill="none" stroke="{LAV}" stroke-opacity=".6"/>'
            f'<circle cx="31" cy="{h/2}" r="14" fill="{BG}" fill-opacity=".45"/>'
            f'<text x="31" y="{h/2+5}" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="{LIGHT}">{esc(glyph)}</text>'
            f'<text x="{tx}" y="{h/2+5.5}" font-size="16" font-weight="600" fill="#fff" letter-spacing=".2">{esc(label)}</text>')
    write(os.path.join(G, f"btn-{slug}.svg"), w, h, body, css, defs)


# ═══════════════════════ QUOTE + FOOTER ═══════════════════════════════════
def quote():
    W, H = 900, 150
    css = ("@keyframes tr{to{stroke-dashoffset:-100}}.tr{stroke-dasharray:14 86;animation:tr 6s linear infinite}"
           "@keyframes tw{0%,100%{opacity:.25}50%{opacity:.9}}.tw{animation:tw 4s ease-in-out infinite}")
    defs = PANEL_DEF + TEXT_DEF + ACC_DEF
    rnd = random.Random(3)
    stars = "".join(f'<circle class="tw" cx="{rnd.randint(20,880)}" cy="{rnd.randint(14,136)}" r="{rnd.choice([1,1.4,1.8])}" fill="{LIGHT}" style="animation-delay:{rnd.uniform(0,4):.1f}s"/>' for _ in range(26))
    body = (panel(W, H, 20) + stars
            + f'<text x="450" y="76" text-anchor="middle" font-family="{SERIF}" font-size="31" font-style="italic" font-weight="700" fill="url(#tx)">Curiosity drives learning.</text>'
            + f'<text x="450" y="114" text-anchor="middle" font-family="{SERIF}" font-size="31" font-style="italic" font-weight="700" fill="url(#tx)">Learning drives innovation.</text>'
            + f'<path d="M330 130H570" stroke="{MID}" stroke-opacity=".5" stroke-width="1.4"/>'
            + f'<path class="tr" pathLength="100" d="M330 130H570" stroke="{LIGHT}" stroke-width="2" stroke-linecap="round"/>')
    write(os.path.join(G, "quote.svg"), W, H, body, css, defs)


def footer():
    W, H = 900, 110

    def wave(y, amp):
        d = f"M-450 {y}"
        for k in range(-1, 5):
            x = k * 450
            d += f" C{x+112} {y-amp}, {x+338} {y+amp}, {x+450} {y}"
        return d + f" L2250 {H} L-450 {H} Z"
    css = ("@keyframes d{to{transform:translateX(-450px)}}.w1{animation:d 18s linear infinite}.w2{animation:d 27s linear infinite}.w3{animation:d 40s linear infinite}")
    defs = (grad("a", [(0, DEEP, .0), (.5, VIOLET, .55), (1, LAV, 0)])
            + grad("b", [(0, BG, 0), (.5, MID, .55), (1, LIGHT, 0)])
            + grad("c", [(0, PRIMARY, 0), (.5, LAV, .35), (1, DEEP, 0)])
            + f'<clipPath id="c1"><rect width="{W}" height="{H}" rx="20"/></clipPath>')
    body = (f'<g clip-path="url(#c1)"><rect width="{W}" height="{H}" fill="{BG_DEEP}"/>'
            f'<g class="w3"><path d="{wave(46, 18)}" fill="url(#c)"/></g>'
            f'<g class="w2"><path d="{wave(60, 22)}" fill="url(#b)"/></g>'
            f'<g class="w1"><path d="{wave(76, 16)}" fill="url(#a)"/></g></g>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" fill="none" stroke="{MID}" stroke-opacity=".5"/>')
    write(os.path.join(A, "footer.svg"), W, H, body, css, defs)


# ═══════════════════════ ICONS (48×48 grid) ════════════════════════════════
ICONS = {
    # three connected nodes
    "ai": '<circle cx="14" cy="32" r="4.5"/><circle cx="34" cy="32" r="4.5"/><circle cx="24" cy="12" r="4.5"/><circle cx="24" cy="38" r="2.6"/>'
          '<path d="M17 28.5 21.5 16M31 28.5 26.5 16M18.5 32h11M24 16.6V35.4"/>',
    "data": '<path d="M9 40V9M9 40h31"/><rect x="14" y="26" width="6" height="11" rx="1.5"/><rect x="24" y="18" width="6" height="19" rx="1.5"/>'
            '<rect x="34" y="10" width="5" height="27" rx="1.5"/>',
    "code": '<path d="M17 14 7 24l10 10M31 14l10 10-10 10M27 10l-6 28"/>',
    "gen": '<path d="M22 6c1.6 9 4.4 11.8 13 13-8.6 1.2-11.4 4-13 13-1.6-9-4.4-11.8-13-13 8.6-1.2 11.4-4 13-13Z"/>'
           '<path d="M37 31c.7 3.8 1.8 4.9 5.5 5.5-3.7.6-4.8 1.7-5.5 5.5-.7-3.8-1.8-4.9-5.5-5.5 3.7-.6 4.8-1.7 5.5-5.5Z"/>',
    "agent": '<rect x="9" y="16" width="30" height="22" rx="7"/><circle cx="18.5" cy="26" r="2.6"/><circle cx="29.5" cy="26" r="2.6"/>'
             '<path d="M24 16V9"/><circle cx="24" cy="7" r="2.2"/><path d="M19 33h10M4 26h5M39 26h5"/>',
    "lab": '<path d="M19 7h10M21 7v13L10 38a3 3 0 0 0 2.7 4.5h22.6A3 3 0 0 0 38 38L27 20V7"/><path d="M15.5 31h17"/>'
           '<circle cx="23" cy="36" r="1.4"/><circle cx="29" cy="34" r="1"/>',
    "layers": '<path d="M24 8 41 17 24 26 7 17Z"/><path d="M7 24.5 24 33.5 41 24.5"/><path d="M7 31.5 24 40.5 41 31.5"/>',
    "cloud": '<path d="M14 36a8 8 0 0 1-1.2-15.9A11 11 0 0 1 34 17.5 9.2 9.2 0 0 1 35 36Z"/><path d="M19 28l4 4 7-8"/>',
    "cart": '<path d="M6 9h6l4.5 20h19L40 15H14"/><circle cx="19" cy="37" r="3"/><circle cx="33" cy="37" r="3"/>',
    "hub": '<rect x="7" y="10" width="34" height="24" rx="4"/><path d="M15 41h18M24 34v7"/><path d="M14 26l6-6 5 4 8-9"/>',
}


def icon(name, x, y, scale=1.0, stroke=LAV, sw=2.4):
    return (f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


# ═══════════════════════ INTEREST TILES ════════════════════════════════════
def interests():
    W, H = 900, 298
    tiles = [("ai", "Artificial Intelligence", "Intelligent Systems & AI Research"),
             ("data", "Data Science", "Data Analytics & Insights"),
             ("code", "Software Engineering", "Software Design & Development"),
             ("gen", "Generative AI", "Large Language Models"),
             ("agent", "AI Agents", "Agentic & Intelligent Systems"),
             ("lab", "Research & Innovation", "Emerging Technologies")]
    css = ("@keyframes spin{to{transform:rotate(360deg)}}@keyframes pu{0%,100%{opacity:.35}50%{opacity:1}}"
           ".ring{transform-box:fill-box;transform-origin:center;animation:spin 24s linear infinite}"
           ".pu{animation:pu 3.6s ease-in-out infinite}" + RUN_CSS)
    defs = PANEL_DEF + TEXT_DEF + ACC_DEF
    b = []
    for i, (ic, t, s) in enumerate(tiles):
        col, row = i % 3, i // 3
        x, y = 12 + col * 304, 12 + row * 146
        b.append(f'<g transform="translate({x} {y})">'
                 f'<rect x=".5" y=".5" width="279" height="127" rx="16" fill="url(#panel)" stroke="{MID}" stroke-opacity=".5"/>'
                 f'<circle cx="46" cy="40" r="26" fill="{BG}" stroke="{MID}" stroke-opacity=".7"/>'
                 f'<circle class="ring" cx="46" cy="40" r="26" fill="none" stroke="{LAV}" stroke-opacity=".8" stroke-dasharray="14 150" stroke-linecap="round"/>'
                 + icon(ic, 30, 24, .66) +
                 f'<circle class="pu" cx="250" cy="22" r="3" fill="{LAV}" style="animation-delay:{i*0.6}s"/>'
                 f'<text x="20" y="92" font-family="{SERIF}" font-size="21" font-weight="700" fill="url(#tx)">{esc(t)}</text>'
                 f'<text x="20" y="114" font-size="14" fill="{MUTED}">{esc(s)}</text>'
                 + runner(280, 128, 16, delay=i * 1.7, dur=14) + '</g>')
    write(os.path.join(G, "interests.svg"), W, H, "".join(b), css, defs)


# ═══════════════════════ TECHNICAL STACK ═══════════════════════════════════
STACK = [
    ("Programming|Languages", ["Python", "Java", "PHP", "JavaScript"]),
    ("Artificial Intelligence|& Data Science", ["Pandas", "LangChain", "Claude API"]),
    ("Backend &|Web Engineering", ["Laravel", "Livewire", "REST APIs", "HTML", "CSS", "Bootstrap", "Tailwind CSS"]),
    ("Databases", ["MySQL", "PostgreSQL"]),
    ("Development|Tools", ["Git", "GitHub", "VS Code", "Postman"]),
]


def stack():
    W = 900
    px0, px1 = 270, 872
    shades = [LAV, "#A78BFA", VIOLET, MID, LIGHT]
    css = ("@keyframes sweep{0%{transform:translateX(-300px)}55%,100%{transform:translateX(1200px)}}"
           ".sweep{animation:sweep 9s ease-in-out infinite}"
           "@keyframes pu{0%,100%{opacity:.4}50%{opacity:1}}.pu{animation:pu 3.4s ease-in-out infinite}")
    defs = (PANEL_DEF + TEXT_DEF + ACC_DEF + grad("sw", [(0, "#fff", 0), (.5, LAV, .13), (1, "#fff", 0)])
            + '<clipPath id="cl"><rect width="900" height="__H__" rx="20"/></clipPath>')
    y = 18
    rows = []
    for ci, (label, items) in enumerate(STACK):
        # layout pills
        x, py, lines = px0, 0, 1
        pills = []
        for it in items:
            w = 10 + 24 + 9 + len(it) * 8.3 + 14
            if x + w > px1:
                x, py, lines = px0, py + 46, lines + 1
            pills.append((x, py, w, it))
            x += w + 10
        h = max(lines * 46 + 22, 84)
        top = y
        sh = shades[ci % len(shades)]
        g = [f'<g transform="translate(0 {top})">']
        if ci:
            g.append(f'<path d="M28 -8H872" stroke="{MID}" stroke-opacity=".25"/>')
        g.append(f'<rect x="26" y="12" width="3.5" height="{h-24}" rx="1.75" fill="{sh}" class="pu" style="animation-delay:{ci*.7}s"/>')
        for li, part in enumerate(label.split("|")):
            g.append(f'<text x="44" y="{h/2 - (7 if "|" in label else -6) + li*23:.0f}" font-family="{SERIF}" font-size="19" font-weight="700" fill="url(#tx)">{esc(part)}</text>')
        for (px, py_, w, it) in pills:
            cy = 12 + py_ + 20
            g.append(f'<g transform="translate({px:.0f} {12+py_})"><rect x=".5" y=".5" width="{w-1:.0f}" height="36" rx="18" fill="{BG}" stroke="{MID}" stroke-opacity=".8"/>'
                     f'<path d="M21 8.5 29.5 18.5 21 28.5 12.5 18.5Z" fill="{sh}" fill-opacity=".22" stroke="{sh}" stroke-opacity=".9"/>'
                     f'<circle cx="21" cy="18.5" r="2.2" fill="{sh}"/>'
                     f'<text x="41" y="23.8" font-size="15" font-weight="600" fill="{LIGHT}">{esc(it)}</text></g>')
        g.append("</g>")
        rows.append("".join(g))
        y += h
    H = y + 14
    body = (f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" fill="url(#panel)" stroke="{MID}" stroke-opacity=".55"/>'
            f'<g clip-path="url(#cl)"><rect class="sweep" x="0" y="0" width="160" height="{H}" fill="url(#sw)" transform="skewX(-18)"/></g>'
            + "".join(rows))
    defs = defs.replace("__H__", str(H))
    write(os.path.join(G, "stack.svg"), W, H, body, css, defs)


# ═══════════════════════ PROJECT CARDS ═════════════════════════════════════
PROJECTS = [
    dict(slug="memory", icon="layers", title=["Persistent Memory", "for AI Coding Agents"],
         desc="An academic research and development project exploring persistent memory mechanisms for AI coding agents, with a focus on context preservation, memory retrieval, and user control.",
         tags=["AI Agents", "Generative AI", "Research"], status="In Progress"),
    dict(slug="cloud", icon="cloud", title=["Cloud-Based", "Data Analytics"],
         desc="A cloud computing project focused on exploring scalable data processing and analytics using cloud-based technologies.",
         tags=["Cloud Computing", "Big Data", "Analytics"], status="In Progress"),
    dict(slug="ecommerce", icon="cart", title=["E-commerce", "Data Analytics"],
         desc="An analytical system designed to explore customer behavior, product performance, and sales trends using advanced database queries.",
         tags=["Laravel", "SQL", "Data Analysis"], status="Completed"),
    dict(slug="workspace", icon="hub", title=["Workspace Hub"],
         desc="A web-based subscription management system supporting subscriber management, payments, subscription freezing, and automated renewals.",
         tags=["Laravel", "Backend", "Web Applications"], status="Completed"),
]


def decor(slug):
    """Large, faint motif in the lower-right corner of each card."""
    if slug == "memory":
        return (f'<g fill="none" stroke="{LAV}" stroke-width="1.6" opacity=".16" transform="translate(312 146)">'
                '<path d="M60 4 116 32 60 60 4 32Z"/><path d="M4 52 60 80 116 52"/><path d="M4 72 60 100 116 72"/></g>'
                f'<circle class="pl" cx="360" cy="160" r="3.4" fill="{LIGHT}"/>')
    if slug == "cloud":
        return (f'<g fill="none" stroke="{LAV}" stroke-width="1.6" opacity=".16" transform="translate(296 130)">'
                '<path d="M30 92a24 24 0 0 1-3-47.8A34 34 0 0 1 92 38a28 28 0 0 1 4 54Z"/></g>'
                f'<g fill="{LIGHT}"><circle class="pl" cx="330" cy="206" r="3"/><circle class="pl" cx="372" cy="188" r="3" style="animation-delay:.7s"/>'
                f'<circle class="pl" cx="400" cy="214" r="3" style="animation-delay:1.4s"/></g>')
    if slug == "ecommerce":
        bars = "".join(f'<rect class="bar" x="{320+i*24}" y="{206-h}" width="14" height="{h}" rx="3" fill="{LAV}" fill-opacity=".22" style="animation-delay:{i*.45}s"/>'
                       for i, h in enumerate([22, 38, 30, 54, 66]))
        return bars + f'<path d="M322 190 346 172 370 180 394 150 418 138" fill="none" stroke="{LIGHT}" stroke-opacity=".28" stroke-width="1.6" stroke-linecap="round"/>'
    return (f'<g transform="translate(376 200)" fill="none" stroke="{LAV}" stroke-width="1.6" opacity=".18">'
            '<circle r="40" stroke-dasharray="4 8" class="spin"/><circle r="24"/><path d="M-9 0 -2 7 10 -7"/></g>')


def card(p, idx):
    W, H = 440, 262
    css = ("@keyframes pl{0%,100%{opacity:.25}50%{opacity:.9}}.pl{animation:pl 3.2s ease-in-out infinite}"
           "@keyframes bar{0%,100%{transform:scaleY(.82)}50%{transform:scaleY(1)}}.bar{transform-box:fill-box;transform-origin:bottom;animation:bar 4.2s ease-in-out infinite}"
           "@keyframes spin{to{transform:rotate(360deg)}}.spin{animation:spin 30s linear infinite}"
           "@keyframes dot{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.7)}}"
           ".dot{transform-box:fill-box;transform-origin:center;animation:dot 1.8s ease-in-out infinite}"
           "@keyframes fd{from{opacity:0}}.fd{animation:fd .7s ease-out both}" + RUN_CSS)
    defs = PANEL_DEF + TEXT_DEF + ACC_DEF
    done = p["status"] == "Completed"
    chip_w = 108 if not done else 104
    chip = (f'<g transform="translate({W-28-chip_w} 24)"><rect x=".5" y=".5" width="{chip_w-1}" height="27" rx="13.5" '
            f'fill="{LAV if done else VIOLET}" fill-opacity="{.14 if done else .26}" stroke="{LAV if done else VIOLET}" stroke-opacity=".85"/>')
    if done:
        chip += f'<path d="M14 14.5 18 18.5 25 10.5" fill="none" stroke="{LIGHT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        chip += f'<text x="33" y="19" font-size="13" font-weight="600" fill="{LIGHT}">Completed</text></g>'
    else:
        chip += f'<circle class="dot" cx="19" cy="14" r="4.2" fill="{LIGHT}"/><text x="31" y="19" font-size="13" font-weight="600" fill="{LIGHT}">In Progress</text></g>'
    lines = textwrap.wrap(p["desc"], 52)
    d = "".join(f'<text class="fd" style="animation-delay:{.12*k+.1*idx:.2f}s" x="28" y="{128+k*20}" font-size="14" fill="{MUTED}">{esc(l)}</text>' for k, l in enumerate(lines))
    # tags
    tx, tags = 28, []
    for t in p["tags"]:
        w = len(t) * 7.4 + 22
        tags.append(f'<rect x="{tx:.0f}" y="{H-50}" width="{w:.0f}" height="26" rx="13" fill="{BG}" stroke="{LAV}" stroke-opacity=".5"/>'
                    f'<text x="{tx+w/2:.0f}" y="{H-32.5}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{LAV}">{esc(t)}</text>')
        tx += w + 8
    body = (panel(W, H, 18) + decor(p["slug"])
            + f'<circle cx="52" cy="48" r="24" fill="{BG}" stroke="{MID}"/>' + icon(p["icon"], 38, 34, .58)
            + "".join(f'<text x="90" y="{ys}" font-family="{SERIF}" font-size="20" font-weight="700" fill="url(#tx)">{esc(t)}</text>'
                      for t, ys in zip(p["title"], ([46, 70] if len(p["title"]) == 2 else [53])))
            + chip + f'<path d="M28 90H{W-28}" stroke="{MID}" stroke-opacity=".45"/>' + d + "".join(tags)
            + runner(W, H, 18, delay=idx * 2.4, dur=12))
    write(os.path.join(G, f"card-{p['slug']}.svg"), W, H, body, css, defs)


# ═══════════════════════ CURRENTLY EXPLORING ═══════════════════════════════
def exploring():
    W, H = 900, 430
    code = [
        [("kw", "class "), ("cl", "ResearchInterests"), ("tx", ":")],
        [("kw", "    def "), ("fn", "__init__"), ("tx", "(self):")],
        [("tx", "        self.focus = [")],
        [("st", '            "Artificial Intelligence"'), ("tx", ",")],
        [("st", '            "Data Science"'), ("tx", ",")],
        [("st", '            "Software Engineering"')],
        [("tx", "        ]")],
        [("tx", "")],
        [("tx", "        self.exploring = [")],
        [("st", '            "Generative AI"'), ("tx", ",")],
        [("st", '            "Large Language Models"'), ("tx", ",")],
        [("st", '            "AI Agents"'), ("tx", ",")],
        [("st", '            "Cloud Computing"')],
        [("tx", "        ]")],
        [("tx", "")],
        [("tx", "        self.mission = (")],
        [("st", '            "Building intelligent solutions "')],
        [("st", '            "that make a meaningful impact."')],
        [("tx", "        )")],
    ]
    cols = {"kw": VIOLET, "cl": LIGHT, "fn": LAV, "st": "#D8B4FE", "tx": MUTED}
    css = ("@keyframes ln{from{opacity:0;transform:translateX(-8px)}}"
           ".ln{animation:ln .5s ease-out both}"
           "@keyframes blink{50%{opacity:0}}.cur{animation:blink 1s steps(1) infinite}"
           "@keyframes spin{to{transform:rotate(360deg)}}"
           ".rg{transform-origin:612px 215px;animation:spin 70s linear infinite}"
           ".rg2{transform-origin:612px 215px;animation:spin 40s linear infinite reverse}"
           "@keyframes sig{to{stroke-dashoffset:-100}}.sig{stroke-dasharray:8 92;animation:sig 3.4s linear infinite}"
           "@keyframes pu{0%,100%{opacity:.5}50%{opacity:1}}.pu{animation:pu 3.6s ease-in-out infinite}"
           "@keyframes hub{0%{transform:scale(1);opacity:.6}100%{transform:scale(2.4);opacity:0}}"
           ".hub{transform-box:fill-box;transform-origin:center;animation:hub 3.6s ease-out infinite}")
    defs = PANEL_DEF + TEXT_DEF + ACC_DEF + grad("term", [(0, BG_DEEP, None), (1, BG, None)], 1, 1)
    b = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" fill="url(#panel)" stroke="{MID}" stroke-opacity=".55"/>',
         f'<rect x="20" y="20" width="500" height="{H-40}" rx="14" fill="url(#term)" stroke="{MID}" stroke-opacity=".5"/>',
         f'<circle cx="42" cy="42" r="5" fill="{DEEP}"/><circle cx="60" cy="42" r="5" fill="{MID}"/><circle cx="78" cy="42" r="5" fill="{LAV}"/>',
         f'<text x="500" y="46" text-anchor="end" font-size="12.5" fill="{MUTED}">research_interests.py</text>']
    for i, segs in enumerate(code):
        y = 76 + i * 17.6
        spans = "".join(f'<tspan fill="{cols[k]}">{esc(t)}</tspan>' for k, t in segs)
        b.append(f'<text class="ln" style="animation-delay:{.25+i*.2:.2f}s" x="40" y="{y:.1f}" font-family="{MONO}" font-size="13" xml:space="preserve">{spans}</text>')
    endy = 76 + (len(code) - 1) * 17.6
    b.append(f'<rect class="cur" x="{40 + 9*7.8:.1f}" y="{endy-11:.1f}" width="2.4" height="14" fill="{LAV}"/>')

    # hub-and-spoke map of what is being explored
    cx, cy = 612, 215
    b.append(f'<g fill="none" stroke="{LAV}" stroke-opacity=".3"><circle class="rg" cx="{cx}" cy="{cy}" r="88" stroke-dasharray="3 9"/>'
             f'<circle class="rg2" cx="{cx}" cy="{cy}" r="60" stroke-dasharray="1 8"/></g>')
    nodes = [("Generative AI", 80), ("Large Language Models", 165), ("AI Agents", 265), ("Cloud Computing", 350)]
    px = 674
    for k, (lbl, y) in enumerate(nodes):
        d = f"M{cx+34} {cy}C{cx+80} {cy},{px-50} {y},{px} {y}"
        b.append(f'<path d="{d}" fill="none" stroke="{MID}" stroke-opacity=".7" stroke-width="1.3"/>'
                 f'<path class="sig" pathLength="100" d="{d}" fill="none" stroke="{LIGHT}" stroke-width="2.2" stroke-linecap="round" style="animation-delay:{k*.8:.2f}s"/>')
    b.append(f'<circle class="hub" cx="{cx}" cy="{cy}" r="34" fill="none" stroke="{LIGHT}"/><circle cx="{cx}" cy="{cy}" r="34" fill="url(#acc)" stroke="{LIGHT}" stroke-opacity=".8"/>'
             f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-family="{SERIF}" font-size="14" font-weight="700" fill="#fff">Exploring</text>')
    for k, (lbl, y) in enumerate(nodes):
        w = len(lbl) * 7.8 + 30
        b.append(f'<g class="pu" style="animation-delay:{k*.7}s"><rect x="{px}" y="{y-16}" width="{w:.1f}" height="32" rx="16" fill="{BG}" stroke="{LAV}" stroke-opacity=".85"/>'
                 f'<circle cx="{px+16}" cy="{y}" r="3.2" fill="{LAV}"/>'
                 f'<text x="{px+28}" y="{y+5}" font-size="14" font-weight="600" fill="{LIGHT}">{esc(lbl)}</text></g>')
    write(os.path.join(G, "exploring.svg"), W, H, "".join(b), css, defs)


# ═══════════════════════ MAIN ══════════════════════════════════════════════
if __name__ == "__main__":
    hero()
    for slug, title in [("about", "About Me"), ("interests", "Areas of Interest"), ("toolkit", "Technical Toolkit"),
                        ("projects", "Research & Selected Projects"), ("exploring", "Currently Exploring"),
                        ("connect", "Let's Connect")]:
        section_header(slug, title)
    emblem()
    button("linkedin", "LinkedIn", "in", 168, PRIMARY, VIOLET, 48)
    button("github", "GitHub", "</>", 156, DEEP, PRIMARY, 48)
    button("linkedin-cta", "Connect on LinkedIn", "in", 262, PRIMARY, VIOLET)
    button("repos-cta", "Explore My Repositories", "</>", 300, DEEP, PRIMARY)
    interests()
    stack()
    for i, p in enumerate(PROJECTS):
        card(p, i)
    exploring()
    quote()
    footer()
