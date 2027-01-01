"""Describes the rendered pictures: what lies where on the wall of keys, what is printed on it and when it moves.

field: columns and rows of the wall. size: pixels. wide, lens, look, rise and middle: the camera. lamps: how far the light reaches.
wides and caps: large keys (the red one sends the wave). slabs: screens. boxes, bells, fruits: things that lie on the wall.
waves and hits: seconds of a loop that lasts as long as "long". The words are HTML, one em is the width of a small key.
The signs in assets/logos.json come from Simple Icons (CC0); the brands belong to their owners.
"""
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGOS = json.loads((HERE.parent / "assets/logos.json").read_text(encoding="utf-8"))
FPS = 25
WHITE, RED, INK, SOFT = "#eef1f4", "#d92d1a", "#1f2328", "#59636e"

# the header has its own script: header.py
FIELD = (-14, 64, -26, 34)
HEADERS = {"hero": dict(size=(1692, 850), long=6.0), "hero-phone": dict(size=(1000, 720), long=6.0)}
WORDS = {"senior": ("Senior Software Engineer", WHITE, INK), "ai": ("AI Expert", RED, "#ffffff")}


def header_keys(width, phone):
    """The two keys with words under the name: {key: (x, width, y, depth)}"""
    if phone:
        return {"senior": (.6, width - 2.4, -15.2, 5.0), "ai": (.6, width - 2.4, -21.2, 5.0)}
    whole = width - 3
    red = whole * .345
    return {"senior": (.9, whole - red + .5, -14.5, 3.9), "ai": (.9 + whole - red + .5, red, -14.5, 3.9)}


def svg(path, color, size, box=24):
    return f'<svg viewBox="0 0 {box} {box}" style="width:{size};height:{size};fill:{color};fill-rule:evenodd"><path d="{path}"/></svg>'


def logo(name, color="#fff", size="1.9em"):
    return svg(LOGOS[name][1], color, size)


def centred(inside, more=""):
    return f'<div style="display:grid;place-items:center;height:100%;{more}">{inside}</div>'


ARROW = ('<svg viewBox="0 0 10 10" style="width:.66em;height:.66em;margin-left:.4em"><path d="M2 8 8 2M3.2 2H8v4.8" fill="none" '
         'stroke="currentColor" stroke-width="1.3"/></svg>')
HANDSET = ("M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1C10.6 21 3 13.4 3 4c0-.6.4-1 "
           "1-1h3.5c.6 0 1 .4 1 1 0 1.2.2 2.5.6 3.6.1.3 0 .7-.2 1z")
CHAT = ("M5 3.5h14a3 3 0 0 1 3 3V14a3 3 0 0 1-3 3h-7.5l-5 4v-4H5a3 3 0 0 1-3-3V6.5a3 3 0 0 1 3-3z"
        "M7.500 8.800a1.500 1.500 0 1 0 0 3 1.500 1.500 0 0 0 0-3zM12 8.800a1.500 1.500 0 1 0 0 3 1.500 1.500 0 0 0 0-3zM16.500 8.800a1.500 1.500 0 1 0 0 3 1.500 1.500 0 0 0 0-3z")
FUNNEL = "M3.4 3.8h17.2a.9.9 0 0 1 .7 1.47L14.7 13v6.6a.8.8 0 0 1-1.18.7l-3.6-2a.9.9 0 0 1-.47-.79V13L2.7 5.27a.9.9 0 0 1 .7-1.47z"
INVOICE = (f'<div style="height:100%;box-sizing:border-box;padding:.34em .36em;background:#fff;display:flex;flex-direction:column;gap:.2em">'
           f'<b style="font-size:.44em;color:{INK}">Invoice</b>'
           + "".join(f'<i style="height:.1em;width:{w}%;background:#c3ccd5;border-radius:1em"></i>' for w in (100, 86, 94, 60))
           + f'<i style="height:.1em"></i><i style="height:.22em;width:52%;margin-left:48%;background:{INK};border-radius:1em"></i></div>')
CARD = ('<div style="height:100%;box-sizing:border-box;padding:.26em .3em;background:linear-gradient(120deg,#2b3440,#11161c);display:flex;'
        'flex-direction:column;justify-content:space-between"><i style="width:.56em;height:.42em;border-radius:.1em;'
        'background:linear-gradient(120deg,#f3cf73,#b98a2a)"></i><span style="font-size:.3em;color:#dfe6ee;letter-spacing:.06em">'
        '•••• •••• ••••</span></div>')
GRADE = centred('<b style="font-size:2.7em;line-height:.95">B</b><span style="font-size:.66em;font-weight:600">example</span>',
                "color:#fff;align-content:center;gap:.1em")


def about(name, what, where, link=True, size=1.5, small=.72):
    """The white key of a product: its name, what it is and where it lives."""
    return (f'<div style="padding:0 1.1em;display:flex;flex-direction:column;justify-content:center;height:100%;box-sizing:border-box;'
            f'gap:.36em;color:{INK};white-space:nowrap"><div style="display:flex;justify-content:space-between;align-items:baseline">'
            f'<b style="font-size:{size}em;line-height:1">{name}</b>'
            f'<span style="font-size:{small}em;color:{SOFT};font-weight:600">{where}{ARROW if link else ""}</span></div>'
            f'<div style="font-size:{small}em;line-height:1.2;color:{SOFT};font-weight:600">{what}</div></div>')


def ai(*lines, size=1.5, small=.72):
    """The red key of a product: what AI does in it."""
    return (f'<div style="padding:0 1.1em;display:flex;align-items:center;height:100%;box-sizing:border-box;gap:1.2em;color:#fff;white-space:nowrap">'
            f'<b style="font-size:{size}em;line-height:1">AI</b>'
            f'<div style="font-size:{small}em;line-height:1.36;font-weight:600">{"<br>".join(lines)}</div></div>')


def screen(file):
    return f'<img src="{(HERE / "screens" / file).as_uri()}" style="width:100%;height:100%;object-fit:cover;object-position:top;display:block">'


def cut():
    """The cut face of a lime: six segments of juice sacs, one of them blue, as in the sign of Funded Lime."""
    dice, parts = random.Random(4), []
    for i in range(6):
        sky = i == 5
        shades = ("#2349dd", "#2f5bff", "#4a72ff", "#6a8bff") if sky else ("#a8d515", "#bde726", "#d0f445", "#e6fd8c")
        sacs = []
        for _ in range(230):
            far, angle, long = dice.uniform(5, 19), dice.uniform(-29, 29), dice.uniform(3.4, 6.2)
            wide = .42 + far * .028
            sacs.append((far, f'<path transform="rotate({angle:.1f}) translate(0 {-far:.1f})" fill="{dice.choice(shades)}" '
                              f'd="M0 {long:.1f}C{-wide:.2f} {long * .4:.1f} {-wide:.2f} {-wide:.2f} 0 {-wide:.2f}S{wide:.2f} {long * .4:.1f} 0 {long:.1f}Z"/>'))
        inside = "".join(path for _, path in sorted(sacs, reverse=True))
        parts.append(f'<g transform="rotate({30 + i * 60})"><g clip-path="url(#part)"><path d="{PART}" fill="{shades[0]}"/>{inside}'
                     f'<path d="{PART}" fill="none" stroke="{shades[0]}" stroke-width="1.1"/></g></g>')
    return ('<svg viewBox="-23 -23 46 46" style="width:100%;height:100%;display:block"><defs><clipPath id="part">'
            f'<path d="{PART}"/></clipPath><radialGradient id="pith"><stop offset=".8" stop-color="#f2fbc8"/><stop offset=".93" stop-color="#dff08a"/>'
            '<stop offset=".985" stop-color="#8fc31f"/><stop offset="1" stop-color="#5d9410"/></radialGradient></defs>'
            f'<circle r="23" fill="url(#pith)"/>{"".join(parts)}<circle r="1.5" fill="#e6f5a8"/></svg>')


PART = "M-1.5-4.3Q0-3.2 1.5-4.3L9.2-16.1Q10.100-17.5 8.600-18.2Q0-21.800-8.600-18.2Q-10.100-17.5-9.200-16.1Z"  # a segment that points up


def product(name, what, where, does, link=True, **more):
    """A nearly square picture: the scene, then the white key and the red one under it."""
    base = dict(field=(-9, 34, -13, 36), lens=50, wide=26.2, size=(900, 926), look=-11.9, seed=len(name) * 7, middle=12, long=4.0, waves=[.5],
                wides=[dict(id="name", x=2.0, w=20, y=-18.5, d=4.5, face=about(name, what, where, link), paper=WHITE),
                       dict(id="ai", x=2.0, w=20, y=-23.0, d=4.1, face=ai(*does), paper=RED, red=True)])
    return base | more


def site_and_app(site, app, h=10.75):
    return [dict(id="site", x=8.8, y=-4.9, w=17.2, h=h, z=1.5, tilt=9, turn=3, r=.55, face=screen(site)),
            dict(id="app", x=18.7, y=-7.9, w=7.1, h=15.4, z=2.6, tilt=9, turn=-5, r=1.15, face=screen(app))]


def channels(x, y, step, w, d, size):
    """Four keys, one for each way a client can write or call."""
    signs = (("telegram", "#26A5E4", logo("Telegram", size=size)), ("whatsapp", "#25D366", logo("WhatsApp", size=size)),
             ("instagram", "#FF0069", logo("Instagram", size=size)), ("call", WHITE, svg(HANDSET, INK, "1.9em")))
    return [dict(id=id, x=x + i * step, y=y, w=w, d=d, paper=color, face=centred(sign)) for i, (id, color, sign) in enumerate(signs)]


def chart():
    """A trading chart whose candles are raised keys: {(column, row): key}."""
    up, down = ("#2cc3e6", "#08303b"), ("#a9b4c0", INK)
    out = {}
    # open, close, low, high: rows from the bottom
    for day, (begin, end, low, high) in enumerate([(1, 5, 0, 6), (5, 3, 2, 7), (3, 8, 2, 9), (8, 6, 5, 9), (6, 11, 5, 12), (11, 15, 10, 16)]):
        rises = end > begin
        for v in range(low, high + 1):
            thick = min(begin, end) <= v <= max(begin, end)
            for side in (-1, 0, 1) if thick else (0,):
                out[3 + day * 4 + side, 15 - v] = dict(up=.62 if thick else .2, paint=up if rises else down, shine=.10 if rises else 0,
                                                       day=day, order=v - low)
    return out


def flow():
    """Five keys as stairs: a message becomes a deal, an invoice, a payment and a parcel."""
    steps = [dict(x=2.1 + i * 4.02, y=-13.1 + i * 2.95, high=1.15 + i * .62) for i in range(5)]
    signs = [centred(svg(CHAT, "#fff", "2em")), centred(svg(FUNNEL, INK, "2em")), "", "", ""]
    caps = [dict(id=f"step{i}", w=3.95, d=3.95, paper=WHITE if i else RED, glow=0 if i else .25, face=sign, **step)
            for i, (step, sign) in enumerate(zip(steps, signs))]
    paper, card, parcel = ((s["x"] + 1.95, s["y"], s["high"]) for s in steps[2:])
    return dict(
        caps=caps,
        slabs=[dict(id="paper", on="step2", x=paper[0], y=paper[1] + .1, z=paper[2] + .12, w=2.5, h=3.1, r=.08, edge=0, thick=.06, turn=8,
                    shine=0, face=INVOICE, paper="#fff"),
               dict(id="card", on="step3", x=card[0], y=card[1] + .05, z=card[2] + .16, w=3.1, h=1.95, r=.2, edge=0, thick=.12, tilt=7, turn=-9,
                    shine=0, face=CARD, paper="#11161c")],
        boxes=[dict(on="step4", x=parcel[0], y=parcel[1] + .1, z=parcel[2] - .42, w=2.5, d=2.2, h=1.8, turn=12)])


def markets(x, y, w, d):
    """Three dark keys that shine in the colour of Funded Lime, one for each kind of market."""
    def face(name, note):
        return centred(f'<b style="font-size:1.5em;line-height:1.2">{name}</b><span style="font-size:.92em;font-weight:600;color:#a9b4c0">{note}</span>',
                       "color:#d4ff24;align-content:center;gap:.1em")
    return [dict(id=name.lower(), x=x + i * (w + .05), y=y, w=w, d=d, paper="#1d2228", glow=1.0, face=face(name, note))
            for i, (name, note) in enumerate((("Crypto", "24/7"), ("FX", "and CFD"), ("Futures", "CME")))]


# the third line of a name key with an arrow is a link in README.md
OFFICE = ("WS Office", "AI employees for small businesses", "app.atlasmarket.uz")
OFFICE_MOMENTS = dict(waves=[.45, 1.95, 3.45, 4.95], reach=24, power=.7, long=6.0,
                      hits=[["telegram", .15], ["whatsapp", 1.65], ["instagram", 3.15], ["call", 4.65]])
LIME = ("Funded Lime", "trading challenges on a simulated desk", "fundedlime.com")
JUICE = dict(drops=14)
SCENES = {
    "office": product(*OFFICE, ("answers clients in any messenger", "and by phone, books and sells"),
                      slabs=[part | dict(y=part["y"] + .3) for part in site_and_app("office.webp", "office-phone.webp")],
                      caps=channels(.6, -13.2, 3.5, 3.5, 3.5, "1.9em"), **OFFICE_MOMENTS),
    "office-wide": dict(
        field=(-17, 70, -17, 31), lens=50, wide=58.6, size=(1692, 780), look=-5.9, seed=63, middle=26.6, **OFFICE_MOMENTS,
        wides=[dict(id="name", x=31.4, w=21.8, y=-6.0, d=5.6, paper=WHITE, face=about(*OFFICE, size=1.7, small=.84)),
               dict(id="ai", x=31.4, w=21.8, y=-12.6, d=6.4, paper=RED, red=True,
                    face=ai("answers clients in any messenger", "and by phone, books and sells,", "waits for your yes to spend", size=2.1, small=.84))],
        slabs=[dict(id="site", x=12.1, y=-4.6, w=25.4, h=15.88, z=1.7, tilt=8, turn=3, r=.7, face=screen("office.webp")),
               dict(id="app", x=24.9, y=-7.0, w=9.3, h=20.1, z=2.9, tilt=8, turn=-5, r=1.5, face=screen("office-phone.webp"))],
        caps=channels(31.4, 1.0, 5.48, 5.3, 5.0, "2.5em")),
    "atlas": product("Atlas Market", "230+ foreign stores, one bill in soums", "atlasmarket.uz",
                     ("drafts support replies; an open", "MCP server for other assistants"), slabs=site_and_app("atlas.webp", "atlas-phone.webp"),
                     boxes=[dict(x=4.6, y=-12.4, w=4.6, d=3.5, h=2.6, turn=14), dict(x=10.4, y=-13.2, w=3.2, d=3.0, h=2.1, turn=-11),
                            dict(x=4.9, y=-12.2, w=2.9, d=2.5, h=1.7, turn=-4, z=2.6)]),
    "baesilvy": product("BAESILVY FIT", "a fitness course with its own app", "baesilvy.com",
                        ("a coach on Claude answers", "around the clock, in 3 languages"), slabs=site_and_app("baesilvy.webp", "baesilvy-phone.webp", 10.2),
                        bells=[dict(x=4.9, y=-11.7, turn=24), dict(x=9.6, y=-13.0, turn=-16)]),
    "lime": product(*LIME, ("a mentor reviews your trades", "and never tells you what to buy"), slabs=site_and_app("lime.webp", "lime-phone.webp"),
                    fruits=[dict(x=4.9, y=-12.9, r=2.75, tilt=-4, turn=-14, cut=True), dict(x=11.0, y=-13.3, r=1.85, tilt=78, turn=52)], **JUICE),
    "lime-wide": dict(
        field=(-17, 70, -17, 31), lens=50, wide=58.6, size=(1692, 780), look=-5.9, seed=77, middle=26.6, long=5.0, waves=[.5],
        hits=[["crypto", 1.9], ["fx", 2.3], ["futures", 2.7]], **JUICE,
        wides=[dict(id="name", x=0, w=21.8, y=-6.0, d=5.6, paper=WHITE, face=about(*LIME, size=1.7, small=.84)),
               dict(id="ai", x=0, w=21.8, y=-12.6, d=6.4, paper=RED, red=True,
                    face=ai("a mentor reviews your trades", "and shows what to fix.", "It never says what to buy", size=2.1, small=.84))],
        slabs=[dict(id="site", x=35.7, y=-4.2, w=25.4, h=15.88, z=1.7, tilt=8, turn=3, r=.7, face=screen("lime.webp")),
               dict(id="app", x=48.3, y=-6.9, w=9.3, h=20.1, z=2.9, tilt=8, turn=-5, r=1.5, face=screen("lime-phone.webp"))],
        caps=markets(0, 1.0, 7.23, 5.0),
        fruits=[dict(x=29.6, y=-14.3, r=3.3, tilt=-2, turn=-16, cut=True), dict(x=36.9, y=-15.2, r=2.2, tilt=78, turn=52)]),
    "lexx": product("WS_LEXX", "the platform of a prop trading desk", "source", ("Claude grades every trade", "and says what to do next time"),
                    cells=chart(), caps=[dict(id="grade", x=1.0, y=-2.1, w=5.6, d=5.6, paper=RED, glow=.25, up=.5, high=1.5, face=GRADE)],
                    waves=[3.0], hits=[["grade", 3.22]], long=4.8),
    "crm": product("WS_CRM", "from the request to the shipment", "private", ("reads the message and makes it", "a deal, a task or an invoice"),
                   link=False, waves=[.62], hits=[["step0", .25], ["step1", 1.15], ["step2", 1.6], ["step3", 2.05], ["step4", 2.5]], **flow()),
}

STACK = {
    "Interface": ["React", "Next.js", "TypeScript", "JavaScript", "Vite", "Tailwind", "Capacitor"],
    "Services": ["Python", "FastAPI", "Node.js", "Hono", "Express", "Rust", "Go", "PHP"],
    "AI": ["Claude", "OpenAI", "MCP", "LangChain", "PyTorch", "Hugging Face"],
    "Data": ["PostgreSQL", "Redis", "MongoDB", "Drizzle"],
    "Cloud": ["Docker", "Kubernetes", "Terraform", "Actions", "AWS", "Azure", "Google Cloud", "Cloudflare", "Linux"],
}
SHORT = {"Google Cloud": "GCP"}
ADVANCE, SMALL = .586, .68  # width of a letter, size of the names of the technologies


def technology(name, w):
    """A dark key whose sign shines in the colour of the technology."""
    color = "#f2f5f8" if name in ("Next.js", "Express", "Rust", "MCP", "AWS", "OpenAI") else "#" + LOGOS[name][0]
    words, large = SHORT.get(name, name), SMALL * 1.34
    if not LOGOS[name][1]:  # no free sign: the name itself shines
        return centred(f'<b style="font-size:{min(1.25, (w - 1.3) / len(words) / ADVANCE):.2f}em">{words}</b>', f"color:{color}")
    if w > max(7.5, 4.15 + len(words) * large * ADVANCE):
        return (f'<div style="display:flex;align-items:center;justify-content:center;gap:.55em;height:100%;color:#e6ebf1;white-space:nowrap">'
                f'{logo(name, color)}<b style="font-size:{large:.2f}em">{words}</b></div>')
    return (f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.3em;height:100%;color:#e6ebf1;'
            f'white-space:nowrap">{logo(name, color, "1.72em")}<b style="font-size:{SMALL}em;line-height:1">{words}</b></div>')


def stack(rows, width, deep, step):
    """Rows of keys that all end at the same edge. The name of a layer, with a star, is white and that of AI is red."""
    caps, wides = [], []
    for i, row in enumerate(rows):
        need = [(8.4 if width > 30 else 7.4 if len(row) < 5 else 5.2) if name[0] == "*"
                else max(3.9, len(SHORT.get(name, name)) * SMALL * ADVANCE + 1.25) for name in row]
        layers = sum(w for w, name in zip(need, row) if name[0] == "*")
        k = (width - layers) / (sum(need) - layers)
        x = 0
        for name, w in zip(row, need):
            layer, red = name[0] == "*", name == "*AI"
            w = w if layer else w * k
            part = dict(id=name.strip("*").lower().replace(" ", "-").replace(".", ""), x=x + .05, y=-deep / 2 - i * step, w=w - .1, d=deep)
            if layer:
                part |= dict(paper=RED if red else WHITE, red=red,
                             face=f'<div style="display:flex;align-items:center;height:100%;padding-left:1.05em;color:{"#fff" if red else INK}">'
                                  f'<b style="font-size:{1.5 if red else .98}em">{name[1:]}</b></div>')
            else:
                part |= dict(paper="#1d2228", glow=1.15, face=technology(name, w))
            (wides if red else caps).append(part)
            x += w
    return dict(caps=caps, wides=wides, long=5.0, waves=[1.3], seed=29,
                hits=[["typescript", .5], ["fastapi", .9], ["postgresql", 1.72], ["kubernetes", 2.1], ["react", 2.8], ["python", 3.2],
                      ["redis", 3.6], ["docker", 4.0]])


SCENES["stack"] = dict(field=(-17, 68, -13, 34), lens=50, wide=56.6, size=(1692, 800), look=-10.1, middle=25, under=[[8.6, -11.2, 41.2, 4.6]],
                       **stack([["*" + layer, *names] for layer, names in STACK.items()], 50, 4.4, 4.5))
SCENES["stack-phone"] = dict(field=(-10, 32, -9, 62), lens=130, wide=24.3, size=(900, 1610), look=-22.0, rise=68, lamps=48, middle=10.9,
                             under=[[7.6, -19.3, 14.2, 4.4], [0, -23.6, 21.8, 4.4]],
                             **stack([["*Interface", "React", "Next.js", "TypeScript"], ["JavaScript", "Vite", "Tailwind", "Capacitor"],
                                      ["*Services", "Python", "FastAPI", "Node.js"], ["Hono", "Express", "Rust", "Go", "PHP"],
                                      ["*AI", "Claude", "OpenAI", "MCP"], ["LangChain", "PyTorch", "Hugging Face"],
                                      ["*Data", "PostgreSQL", "Redis", "MongoDB", "Drizzle"], ["*Cloud", "Docker", "Kubernetes", "Terraform"],
                                      ["Actions", "AWS", "Azure"], ["Google Cloud", "Cloudflare", "Linux"]], 21.8, 4.2, 4.3))

# the red button that stands next to the counter of press.py
SCENES["button"] = dict(field=(-16, 30, -14, 28), lens=50, wide=15.8, size=(840, 840), look=-5.9, rise=52, seed=91, middle=6.5, long=3.2,
                        waves=[.7], speed=15, fstop=.13, wides=[dict(id="push", x=2.9, w=7.2, y=-6.2, d=7.2, red=True, round=True)])


def contact(phone):
    """A blue key that opens a chat, and three keys that type like someone who is writing an answer."""
    big, small, icon, left, w, dot, step = (1.42, 1.02, "2.7em", 1.15, 18.0, 2.66, 2.71) if phone else (1.75, 1.1, "3.1em", 1.5, 33.2, 5.25, 5.35)
    words = (f'<div style="display:flex;align-items:center;gap:{.85 if phone else 1.1}em;height:100%;padding-left:{left}em;color:#fff;white-space:nowrap">'
             f'{logo("Telegram", size=icon)}<div style="display:flex;flex-direction:column;gap:.32em">'
             f'<b style="font-size:{big}em;line-height:1">Write to me{"" if phone else " on Telegram"}</b>'
             f'<span style="font-size:{small}em;line-height:1;color:#e3f4fc">@ws_zr{ARROW}</span></div></div>')
    typing = centred('<i style="width:1em;height:1em;border-radius:50%;background:#229ed9"></i>')
    return dict(field=(-12, 36, -11, 17) if phone else (-17, 68, -11, 17), lens=50, wide=28.9 if phone else 53.6, size=(900, 360) if phone else (1692, 400),
                look=-3.75, seed=41, middle=13.2 if phone else 25, long=3.6, waves=[.5], speed=24, hue=(.03, .42, 1.0), light="#1e9be0",
                hits=[[f"dot{i % 3}", 1.5 + i * .22 + i // 3 * .34] for i in range(6)],
                wides=[dict(id="chat", x=0, w=w, y=-3.6, d=5.6, paper="#229ed9", red=True, face=words)],
                caps=[dict(id=f"dot{i}", x=w + .35 + i * step, w=dot, y=-3.6, d=5.6, paper=WHITE, face=typing) for i in range(3)])


SCENES["contact"], SCENES["contact-phone"] = contact(False), contact(True)


def hire(phone):
    """Hello in six languages, the terms, and a tall Enter key. The better I know a language, the higher its key stands."""
    def face(large, *small, size=1.2, color=INK, soft=SOFT, more=.8):
        return centred(f'<b style="font-size:{size}em;line-height:1.1">{large}</b>' + "".join(f'<span style="font-size:{more}em;line-height:1.25;'
                       f'font-weight:600;color:{soft}">{line}</span>' for line in small), f"color:{color};align-content:center;gap:.16em;white-space:nowrap")

    hello = (("ru", "Привет", "Russian", "fluent", 2.1), ("en", "Hello", "English", "fluent", 2.1), ("uz", "Salom", "Uzbek", "understood", 1.6),
             ("es", "Hola", "Spanish", "basic", 1.2), ("ko", "안녕", "Korean", "learning", .85), ("zh", "你好", "Chinese", "learning", .85))
    terms = (("remote", "Remote", "worldwide"), ("fulltime", "Full-time", "in your team"), ("contract", "Contract", "by the project"), ("utc", "UTC+5", "Tashkent"))
    large, k = (21.8, 1.3) if phone else (33.2, 1)
    caps = []
    for i, (id, word, language, level, high) in enumerate(hello):
        w, line, column = (large / 3, i // 3, i % 3) if phone else (large / 6, 0, i)
        caps.append(dict(id=id, x=column * w, w=w - .15, y=-2.7 - line * 5.6, d=5.4, high=high, paper=WHITE,
                         face=face(word, language, level, size=(1.5 if ord(word[0]) > 0x2e80 else 1.26) * k, more=.8 * k ** .6)))
    for i, (id, word, note) in enumerate(terms):
        w, line, column = (large / 2, 2 + i // 2, i % 2) if phone else (large / 4, 1, i)
        caps.append(dict(id=id, x=column * w, w=w - .15, y=-2.7 - line * 5.6, d=5.4, paper="#1d2228", glow=1.0,
                         face=face(word, note, size=1.4 * k, color="#f2f5f8", soft="#a9b4c0", more=.84 * k ** .6)))
    place = f"position:absolute;right:1.2em;bottom:{1.5 if phone else 1.1}em;width:3.6em;height:3.6em"
    words = (f'<div style="position:relative;box-sizing:border-box;height:100%;padding:{1.05 if phone else 1.2}em 1.3em;color:#fff;white-space:nowrap">'
             f'<b style="font-size:3.35em;line-height:1;letter-spacing:-.02em">Hire me</b>'
             f'<div style="position:absolute;left:1.35em;bottom:1.25em;font-size:{1.15 if phone else 1.06}em;font-weight:600;line-height:1.35;color:#ffe3de">'
             f'{"" if phone else "Telegram<br>"}@ws_zr{" on Telegram" if phone else ""}{ARROW}</div>'
             f'<svg viewBox="0 0 24 24" style="{place}"><path d="M20 4.500V14H5.500M10 9 5 14l5 5" fill="none" stroke="#fff" stroke-width="2.600" '
             f'stroke-linecap="round" stroke-linejoin="round"/></svg></div>')
    x, w, y, d = (0, large - .15, -26.3, 7.6) if phone else (33.3, 16.6, -5.5, 11.0)
    hits = [[id, .3 + i * .26] for i, id in enumerate([key[0] for key in hello])] + [[key[0], 2.1 + i * .22] for i, key in enumerate(terms)]
    return dict(field=(-10, 32, -9, 48) if phone else (-17, 68, -12, 22), lens=130 if phone else 50, wide=24.3 if phone else 53.6,
                size=(900, 1230) if phone else (1692, 560), look=-15.2 if phone else -5.75, rise=68 if phone else 57, seed=53,
                middle=10.9 if phone else 25, long=5.6, waves=[3.3], speed=24, hits=hits, caps=caps,
                wides=[dict(id="enter", x=x, w=w, y=y, d=d, paper=RED, red=True, face=words)], **(dict(lamps=40) if phone else {}))


SCENES["hire"], SCENES["hire-phone"] = hire(False), hire(True)
