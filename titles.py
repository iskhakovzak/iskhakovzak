"""Draws the headings: the title of a section with the red key of the name after it, the products with their signs, and their fold.

They change only by hand. Run after a change: python titles.py
"""
from draw import ADV, THEMES, Sheet, fold
from iso import shade, write

SECTIONS = {"hire": "Hire me", "stack": "The whole stack", "products": "Products", "source": "Open source", "button": "The red button", "contact": "Contact"}
# file, name, line under it, is that line an address
PRODUCTS = (("ws-office", "WS Office", "app.atlasmarket.uz", True), ("atlas", "Atlas Market", "atlasmarket.uz", True),
            ("baesilvy", "BAESILVY FIT", "baesilvy.com", True), ("lime", "Funded Lime", "fundedlime.com", True), ("lexx", "WS_LEXX", "source on GitHub", True),
            ("crm", "WS_CRM", "private repository", False))

LETTER = ("M41.3 48.6L42.2 47.1Q48 47.1 52.3 48.9Q56.5 50.8 58.9 54Q61.2 57.2 61.2 61.5Q61.2 65.9 58.7 69.4Q56.2 72.9 51.8 75Q47.4 77 41.8 "
          "77Q39.5 77 36 76.8Q32.6 76.5 29.7 76.5Q26.7 76.5 24 76.6Q21.2 76.7 19 76.7Q18.8 76.7 18.8 76.2Q18.8 75.7 19 75.7Q21.4 75.7 22.7 "
          "75.3Q24 74.9 24.6 73.6Q25.1 72.3 25.1 69.9L25.1 31Q25.1 28.6 24.6 27.4Q24.1 26.1 22.8 25.7Q21.5 25.2 19.1 25.2Q19 25.2 19 24.7Q1"
          "9 24.2 19.1 24.2Q21.3 24.2 24 24.3Q26.7 24.5 29.7 24.5Q32.1 24.5 34.8 24.2Q37.4 24 40 24Q45.1 24 48.6 25.2Q52.2 26.4 54.2 28.8Q5"
          "6.1 31.2 56.1 34.8Q56.1 39.4 52.4 43.2Q48.7 47.1 41.3 48.6ZM38.8 25.8Q37.2 25.8 36.2 26.3Q35.3 26.8 34.9 27.9Q34.5 29.1 34.5 31."
          "2L34.5 47.6L31.4 47.1Q34.2 47.1 35.9 47.2Q37.7 47.2 37.9 47.2Q42.4 47.2 44.7 43.8Q46.9 40.4 46.9 35.5Q46.9 32.4 46 30.2Q45 28 43"
          ".2 26.9Q41.4 25.8 38.8 25.8ZM40.4 75Q46.2 75 48.8 72Q51.4 69 51.4 63.5Q51.4 57.3 48.4 53.4Q45.4 49.5 38.9 49.5Q38 49.5 36 49.5Q3"
          "4 49.6 31.7 50L34.5 49L34.5 69.9Q34.5 71.6 34.9 72.7Q35.3 73.8 36.5 74.4Q37.8 75 40.4 75Z")  # the B of BAESILVY


def section(theme, file, words):
    """The key after the words is pressed now and then, like the one in the name at the top of the page."""
    size = 30
    end = len(words) * ADV * size
    p = Sheet(round(end + 24), theme)
    p.text(words, 0, 27, size, weight="b")
    p.items.append(f'<rect x="{end + 3:.1f}" y="28" width="19" height="6.5" rx="1.5" fill="#8f1c10"/>'
                   f'<rect class="bar" x="{end + 3:.1f}" y="24" width="19" height="7" rx="1.5" fill="#d92d1a"/>')
    p.save(f"title-{file}-{theme}.svg", 37, words,
           "@media(prefers-reduced-motion:no-preference){.bar{animation:press 4.8s steps(1) infinite}}"
           "@keyframes press{0%,9%,18%,100%{transform:none}4%,13%{transform:translateY(3px)}}")
    return p.w


def sign(file, theme):
    """The sign of a product on a key of 48 by 53."""
    def key(color, side, extra=""):
        return f'<rect width="48" height="53" rx="9" fill="{side}"/><rect width="48" height="48" rx="9" fill="{color}"{extra}/>'

    if file == "ws-office":
        return ('<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#5b9bff"/><stop offset="1" stop-color="#1f5fe0"/></linearGradient>'
                + key("url(#sky)", "#1642a3") + '<g fill="#fff"><rect x="13" y="16.5" width="22" height="3.4" rx="1.7"/>'
                '<rect x="13" y="22.3" width="16" height="3.4" rx="1.7"/><rect x="13" y="28.1" width="10.5" height="3.4" rx="1.7"/></g>')
    if file == "atlas":
        return (key("#224f3c", shade("#224f3c", .6)) + '<path d="M15.5 32.5 32 16M17.5 16H32v14.5" stroke="#e3efbc" stroke-width="3.6" fill="none" '
                'stroke-linecap="round" stroke-linejoin="round"/>')
    if file == "baesilvy":
        return (key("#5e1f28", shade("#5e1f28", .6)) + '<path fill="none" stroke="#f6f0e8" stroke-width="2" d="M17.5 9h13l5 5v20l-5 5h-13l-5-5V14z"/>'
                f'<g transform="translate(9.8 6.2) scale(.355)"><path fill="#f6f0e8" fill-rule="evenodd" d="{LETTER}"/></g>')
    if file == "lime":  # a slice of lime, one of its six segments is blue
        slices = "".join(f'<path transform="rotate({i * 60})" fill="{"#2f5bff" if i == 5 else "#e9ff8a"}" d="M1.17-16.76A16.8 16.8 0 0 1 13.93-9.39L3.73-2.52A4.5 4.5 0 0 0 .31-4.49Z"/>'
                         for i in range(6))
        return (key("#05070a", "#000000", ' stroke="#3d444d" stroke-width=".8"')
                + f'<g transform="translate(24 24) scale(.8)"><circle r="21" fill="none" stroke="#d4ff24" stroke-width="4"/>{slices}</g>')
    if file == "lexx":
        return (key("#14181d", "#05070a", ' stroke="#3d444d" stroke-width=".8"')
                + "".join(f'<path fill="{c}" d="M{x + 2.2} {a}h1.6v{b - a}h-1.6z"/><rect x="{x}" y="{t}" width="6" height="{h}" rx="1" fill="{c}"/>'
                          for x, a, b, t, h, c in ((11, 21, 38, 25, 9, "#35c6e6"), (21, 14, 33, 18, 10, "#6e7a87"), (31, 9, 30, 12, 13, "#35c6e6"))))
    ink, back, side = {"light": ("#ffffff", "#1f2328", "#59636e"), "dark": ("#0d1117", "#e6edf3", "#8c959f")}[theme]
    # one flow: an arrow that comes back to where it started
    return (key(back, side) + f'<path fill="none" stroke="{ink}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" '
            'd="M34.5 24a10.5 10.5 0 1 1-3.1-7.4M32 10.5v6.6h-6.6"/>')


def product(theme, file, name, note, link):
    wide = max(len(name) * ADV * 25, len(note) * ADV * 14.5 + (18 if link else 0))
    p = Sheet(round(64 + wide + 2), theme)
    p.items.append(sign(file, theme))
    p.text(name, 63, 21, 25, weight="b")
    p.text(note, 64, 43, 14.5, "soft")
    if link:
        x = 64 + len(note) * ADV * 14.5 + 7
        p.items.append(f'<path fill="none" stroke="{p.c["soft"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" '
                       f'd="M{x:.1f} 42.5l8-8m-6.5 0h6.5v6.5"/>')
    p.save(f"name-{file}-{theme}.svg", 54, f"{name}, {note}")
    return p.w


def ai():
    """The mark in front of what AI does inside a product; the same in both themes."""
    p = Sheet(34, "light")
    p.items.append('<rect width="34" height="24" rx="5" fill="#8f1c10"/><rect width="34" height="20.5" rx="5" fill="#d92d1a"/>'
                   + write(p, "AI", 15, "b", "#ffffff", (1, 0, 0, 1, 17, 15.4), True))
    p.save("ai.svg", 24, "AI")


def cv(file):
    """The sign alone, for the CV."""
    p = Sheet(48, "light")
    p.items.append(sign(file, "light"))
    p.save(f"cv/{file}.svg", 53, file)


def everything():
    ai()
    for file, *_ in PRODUCTS:
        cv(file)
    print(fold("details", "All six products in detail"))
    for theme in THEMES:
        sizes = {file: section(theme, file, words) for file, words in SECTIONS.items()}
        sizes |= {file: product(theme, file, *rest) for file, *rest in PRODUCTS}
    return sizes


if __name__ == "__main__":
    print(everything())
