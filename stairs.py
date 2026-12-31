"""Draws the technologies as a staircase: a step for each layer, and one request that jumps down through all of them.

The logos in logos.json come from Simple Icons (CC0). Run after a change: python stairs.py
"""
import json

from draw import ADV, OUT, THEMES, Sheet

LOGOS = json.loads((OUT / "logos.json").read_text(encoding="utf-8"))
LAYERS = [
    ("Interface", ["React", "Next.js", "TypeScript", "JavaScript", "Vite", "Tailwind", "Capacitor"]),
    ("Services", ["Python", "FastAPI", "Node.js", "Hono", "Express", "Rust", "Go", "PHP"]),
    ("AI", ["Claude", "OpenAI", "MCP", "LangChain", "PyTorch", "Hugging Face"]),
    ("Data", ["PostgreSQL", "Redis", "MongoDB", "Drizzle"]),
    ("Cloud", ["Docker", "Kubernetes", "Terraform", "Actions", "AWS", "Azure", "Google Cloud", "Cloudflare", "Linux"]),
]
ROUTE = [1, 1, 0, 0, 1]  # the technology of each layer that the request lands on
STONE = {"light": ("#f1f4f7", "#dde3e9", "#c9d1d9"), "dark": ("#262c34", "#1a1f26", "#12161b")}
C, S = 3 ** .5 / 2, .5  # isometric axes: x goes right and down, y goes left and down


def shade(color, k):
    return "#" + "".join(f"{round(int(color[i:i + 2], 16) * k):02x}" for i in (0, 2, 4))


def on(color):
    r, g, b = (int(color[i:i + 2], 16) for i in (0, 2, 4))
    return "#ffffff" if .299 * r + .587 * g + .114 * b < 165 else "#1f2328"


def write(sheet, string, size, weight, fill, matrix, middle=False):
    """A line of text laid on a surface."""
    uses, x = [], -len(string) * ADV * 50 if middle else 0
    sheet.text(string, 0, 0, size, "ink", weight)  # registers the letters
    sheet.items.pop()
    for i, ch in enumerate(string):
        if ch != " ":
            uses.append(f'<use href="#{weight}{ord(ch)}" x="{x + i * ADV * 100:.1f}"/>')
    k = size / 100
    a, b, c, d, e, f = matrix
    return (f'<g fill="{fill}" transform="matrix({a * k:.4f} {b * k:.4f} {c * k:.4f} {d * k:.4f} {e:.1f} {f:.1f})">'
            f'{"".join(uses)}</g>')


def logo(sheet, name, size, fill, matrix):
    """The logo, or a short name where the icon set has no logo, centred on a surface."""
    path = LOGOS[name][1]
    if not path:
        return write(sheet, {"OpenAI": "GPT", "AWS": "aws", "Azure": "Az"}[name], size * .66, "b", fill,
                     (*matrix[:4], matrix[4] + matrix[2] * size * .22, matrix[5] + matrix[3] * size * .22), True)
    k = size / 24
    a, b, c, d, e, f = matrix
    e, f = e - (a + c) * size / 2, f - (b + d) * size / 2
    return (f'<path fill="{fill}" transform="matrix({a * k:.4f} {b * k:.4f} {c * k:.4f} {d * k:.4f} {e:.1f} {f:.1f})" '
            f'd="{path}"/>')


def isometric(theme):
    pitch, tile, deep, rise, thick = 60, 53, 74, 42, 13
    long = max(len(names) for _, names in LAYERS) * pitch + 16
    p = Sheet(800, theme)
    ox, oy = 5 * deep * C + 52, 5 * rise + 34

    def at(x, y, z):
        return ox + (x - y) * C, oy + (x + y) * S - z

    def face(points, fill, extra=""):
        d = "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        return f'<path d="M{d}Z" fill="{fill}"{extra}/>'

    def block(x, y, z, w, d, h, colors, extra=""):
        t = z + h
        return (face([at(x, y + d, t), at(x + w, y + d, t), at(x + w, y + d, z), at(x, y + d, z)], colors[1], extra)
                + face([at(x + w, y, t), at(x + w, y + d, t), at(x + w, y + d, z), at(x + w, y, z)], colors[2], extra)
                + face([at(x, y, t), at(x + w, y, t), at(x + w, y + d, t), at(x, y + d, t)], colors[0], extra))

    stops, order = [], 0
    for i, (layer, names) in enumerate(LAYERS):
        z = (5 - i) * rise
        edge = f' stroke="{p.c["edge"]}" stroke-width=".7" stroke-linejoin="round"'
        length = len(names) * pitch + 16
        p.items.append(block(0, i * deep, 0, length, deep, z, STONE[theme], edge))
        # the name of the layer is written on the end of its step
        p.items.append(write(p, layer, 13.5, "b", p.c["ink"], (C, -S, 0, 1, *at(length, (i + .5) * deep, z - 23)), True))
        for j, name in enumerate(names):
            color = LOGOS[name][0]
            x, y = 12 + j * pitch, i * deep + (deep - tile) / 2 - 3
            colors = ("#" + color, shade(color, .74), shade(color, .56))
            if color == "000000" or color == "0A0A0A":
                colors = ("#0a0a0a", "#2b2f35", "#1d2025")
            cx, cy = at(x + tile / 2, y + tile / 2, z + thick)
            fx, fy = at(x + tile / 2, y + tile, z + 3.6)
            size = min(9, (tile - 5) / (len(name) * ADV))
            hit = f" hit{i}" if ROUTE[i] == j else ""
            p.items.append(
                f'<g class="key" style="animation-delay:{.25 + order * .028:.2f}s"><g class="top{hit}">'
                + block(x, y, z, tile, tile, thick, colors)
                + logo(p, name, 31, on(color), (C, S, -C, S, cx, cy))
                + write(p, name, size, "b", "#ffffff" if on(color) == "#ffffff" else "#1f2328", (C, S, 0, 1, fx, fy), True)
                + "</g></g>")
            order += 1
            if hit:
                stops.append((cx, cy))
    return p, stops, oy + (long + 5 * deep) * S + 4


def motion(stops, seconds=7):
    """A ball that jumps from step to step; the key it lands on goes down."""
    n, css = len(stops), []
    start, hop = 8, 13  # per cent of the loop
    x0, y0 = stops[0]
    side, up = ["0%{transform:translate(0,-150px);opacity:0}"], ["0%{transform:none}"]
    side.append(f"{start - 7}%{{transform:translate(0,-150px);opacity:1;animation-timing-function:cubic-bezier(.5,0,1,.6)}}")
    for k, (x, y) in enumerate(stops):
        t = start + k * hop
        side.append(f"{t}%{{transform:translate({x - x0:.1f}px,{y - y0:.1f}px);opacity:1;animation-timing-function:linear}}")
        up.append(f"{t}%{{transform:none;animation-timing-function:cubic-bezier(.2,.6,.4,1)}}")
        if k < n - 1:
            up.append(f"{t + hop * .42:.1f}%{{transform:translateY(-62px);animation-timing-function:cubic-bezier(.6,0,.8,.4)}}")
        css.append(f"@keyframes hit{k}{{0%,{t - .4:.1f}%{{transform:none}}{t + 1}%{{transform:translateY(7px)}}"
                   f"{t + 7}%,100%{{transform:none}}}}")
        css.append(f"@keyframes ring{k}{{0%,{t}%{{transform:scale(.3);opacity:0}}{t + .5}%{{opacity:.9}}"
                   f"{t + 9}%,100%{{transform:scale(1.9);opacity:0}}}}")
    end = start + (n - 1) * hop
    x, y = stops[-1]
    side.append(f"{end + 14}%{{transform:translate({x - x0:.1f}px,{y - y0:.1f}px);opacity:1}}")
    side.append(f"{end + 18}%,100%{{transform:translate({x - x0:.1f}px,{y - y0:.1f}px);opacity:0}}")
    up.append("100%{transform:none}")
    css.append(f"@keyframes side{{{''.join(side)}}}@keyframes up{{{''.join(up)}}}")
    moves = "".join(f".hit{k}{{animation:hit{k} {seconds}s 2.6s infinite}}"
                    f".ring{k}{{animation:ring{k} {seconds}s 2.6s infinite both}}" for k in range(n))
    return (f".ball,.ring{{opacity:0}}@media(prefers-reduced-motion:no-preference){{"
            f".key{{animation:drop .55s cubic-bezier(.2,.9,.3,1.25) both}}{moves}"
            f".ball{{animation:side {seconds}s 2.6s infinite both}}.jump{{animation:up {seconds}s 2.6s infinite both}}}}"
            f"@keyframes drop{{from{{transform:translateY(-46px);opacity:0}}}}{''.join(css)}")


def bricks(theme):
    """For phones: the same layers seen from the front."""
    p = Sheet(340, theme)
    y, gap, across = 0, 6, 4
    wide = (340 - gap * (across - 1)) / across
    for layer, names in LAYERS:
        p.text(layer, 0, y + 17, 17, weight="b")
        y += 29
        for j, name in enumerate(names):
            color = LOGOS[name][0]
            x, top = j % across * (wide + gap), y + j // across * 68
            dark = color in ("000000", "0A0A0A")
            p.items.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{wide:.1f}" height="61" rx="5" '
                           f'fill="{"#2b2f35" if dark else shade(color, .74)}"/>'
                           f'<rect x="{x:.1f}" y="{top:.1f}" width="{wide:.1f}" height="43" rx="5" '
                           f'fill="{"#0a0a0a" if dark else "#" + color}"/>')
            p.items.append(logo(p, name, 25, on(color), (1, 0, 0, 1, x + wide / 2, top + 21.5)))
            size = min(10.5, (wide - 8) / (len(name) * ADV))
            p.items.append(write(p, name, size, "b", on(color), (1, 0, 0, 1, x + wide / 2, top + 55.5), True))
        y += (len(names) + across - 1) // across * 68 + 12
    return p, y - 16


def stack():
    for theme in THEMES:
        THEMES[theme]["edge"] = {"light": "#ffffff", "dark": "#3d444d"}[theme]
        p, stops, height = isometric(theme)
        x, y = stops[0]
        for k, (rx, ry) in enumerate(stops):
            p.items.append(f'<g transform="translate({rx:.1f} {ry:.1f})"><ellipse class="ring ring{k}" rx="30" ry="17" '
                           f'fill="none" stroke="#ffffff" stroke-width="2.5"/></g>')
        p.items.append(f'<g class="ball"><g class="jump"><circle cx="{x:.1f}" cy="{y - 11:.1f}" r="11" fill="#d92d1a"/>'
                       f'<circle cx="{x - 3.5:.1f}" cy="{y - 15:.1f}" r="3.2" fill="#ffffff" opacity=".75"/></g></g>')
        title = "Technologies by layer: " + "; ".join(f"{layer}: {', '.join(names)}" for layer, names in LAYERS)
        p.save(f"stack-{theme}.svg", height, title, motion(stops))
        p, height = bricks(theme)
        p.save(f"stack-phone-{theme}.svg", height, title)


if __name__ == "__main__":
    stack()
