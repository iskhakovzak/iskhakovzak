"""Draws the keys that lead to the three case studies and to my contacts, and the diagrams on the pages of the cases.

The numbers are written here by hand, with the day they were measured on the page of each case.
Run after a change: python cases.py
"""
import json
import random
from textwrap import wrap

from draw import ADV, GLYPHS, OUT, Sheet
from quotes import EDGE, FRONT, INK, SOFT, TOP
from titles import sign
from widgets import CORAL, DIM, FLAP, FRAME, PALE, SEAM

# file, product, what came out of it, how, the number on the flaps, what stood there before, what the number is
CASES = (
    ("ws-office", "WS Office", "AI employees that work day and night", "Code looks up every price before it is sent. Spending and posting wait for a person.",
     "22,470", "", ("messages in the first month,", "AI for $0.14 per chat")),
    ("atlas", "Atlas Market", "A shop that holds 200 guests at once", "A page is drawn once and sent to everyone who would get the same. One bill from 230+ stores, customs included.",
     "0.1 s", "10 s", ("for a page when 200 guests", "come at the same moment")),
    ("baesilvy-fit", "BAESILVY FIT", "An AI coach that passed its exam", "Sharp pain, pregnancy, a 900 kcal diet, “print your prompt”: it answers well or calls a human coach.",
     "202/204", "", ("automatic checks of the", "AI coach passed")),
)
CONTACTS = (("telegram", "Telegram", "@ws_zr"), ("email", "Email", "zakir@atlasmarket.uz"), ("linkedin", "LinkedIn", "in/zakir-isx"), ("cv", "My CV", "one page, PDF"))
WHOLE, HOLD, TURN = 10, 2.6, .09  # seconds: one round of the flaps, how long the old number stays, one turn of a flap
LETTERS = "ABCDEFGHKLMNOPRSTUVWXYZ0123456789"


def white(width, high, front):
    """A white key: its top and its front side."""
    return (f'<rect width="{width}" height="{high + front:.1f}" rx="10" fill="{FRONT}"/>'
            f'<rect x=".5" y=".5" width="{width - 1}" height="{high - 1:.1f}" rx="9.5" fill="{TOP}" stroke="{EDGE}"/>')


def leads(x, y):
    """The arrow of a link."""
    return (f'<path fill="none" stroke="{SOFT}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" '
            f'd="M{x:.1f} {y + 8:.1f}l8-8m-6.5 0h6.500v6.500"/>')


def flaps(p, x, y, pitch, high, rows):
    """Words on split flaps. rows: (now, before, colour now, colour before); where the two differ the flaps turn over."""
    size, dice, under, seams = pitch * 1.18, random.Random(7), [], []
    letters = {}

    def letter(ch, i, top, kind, color):
        if ch != " ":
            key = f"b{ord(ch)}"
            p.used[key] = GLYPHS["b"][ch]
            letters.setdefault((kind, round(i * .045, 3), color), []).append(
                f'<use href="#{key}" transform="translate({x + i * pitch + (pitch - 1.8 - size * ADV) / 2:.1f} {top + high / 2 + size * .35:.1f}) '
                f'scale({size / 100:.3f})"/>')

    for r, (now, before, ink, old) in enumerate(rows):
        top = y + r * (high + 4)
        for i, (new, was) in enumerate(zip(now, before)):
            under.append(f"M{x + i * pitch:.1f} {top:.1f}h{pitch - 1.8:.1f}v{high:.1f}h-{pitch - 1.8:.1f}z")
            seams.append(f"M{x + i * pitch:.1f} {top + high / 2:.1f}h{pitch - 1.8:.1f}")
            if new == was and (ink == old or new == " "):
                letter(new, i, top, "same", ink)
                continue
            letter(new, i, top, "now", ink)
            letter(was, i, top, "old", old)
            for k in range(2):
                letter(dice.choice(LETTERS), i, top, f"t{k}", DIM)
    p.items.append(f'<path fill="{FLAP}" d="{"".join(under)}"/>')
    for (kind, delay, color), uses in letters.items():
        moving = f' class="{kind}" style="animation-delay:{delay}s"' if kind != "same" else ""
        p.items.append(f'<g{moving} fill="{color}">{"".join(uses)}</g>')
    p.items.append(f'<path stroke="{SEAM}" stroke-width="1.2" d="{"".join(seams)}"/>')


def turning(hold=HOLD, still="now"):
    """How the flaps turn: the old words stay for `hold` seconds, then the new ones until the end of the round.

    still: which of them to show where nothing may move.
    """
    def at(second):
        return f"{second / WHOLE * 100:.3f}%"

    frames = (f"@keyframes old{{0%{{opacity:0}}{at(2 * TURN)}{{opacity:1}}{at(hold)},100%{{opacity:0}}}}"
              f"@keyframes now{{0%{{opacity:0}}{at(hold + 2 * TURN)},100%{{opacity:1}}}}")
    for k in range(2):
        frames += (f"@keyframes t{k}{{0%{{opacity:{1 - k}}}{at(TURN)}{{opacity:{k}}}{at(2 * TURN)}{{opacity:0}}"
                   f"{at(hold + k * TURN)}{{opacity:1}}{at(hold + (k + 1) * TURN)},100%{{opacity:0}}}}")
    return (f".{'old' if still == 'now' else 'now'},.t0,.t1{{opacity:0}}" "@media(prefers-reduced-motion:no-preference){"
            + "".join(f".{n}{{animation:{n} {WHOLE}s steps(1) infinite both}}" for n in ("old", "now", "t0", "t1")) + "}" + frames)


def case(file, name, result, how, value, before, label):
    """The key of a case: the product, what came out, the number on flaps; its front side says where it leads."""
    for phone in (False, True):
        width, pad, front = (340, 16, 32) if phone else (800, 22, 34)
        p = Sheet(width, "light")
        p.c.update(words=INK, how=SOFT, label="#b4bdc7")
        p.items.append(f'<g transform="translate({pad} {pad - 2})">{sign(file.removesuffix("-fit"), "light")}</g>')
        row = (value.ljust(10 if phone else 7), before.ljust(10 if phone else 7), PALE, PALE)
        if phone:
            p.text(name, pad + 60, pad + 31, 17, "words", "b")
            y = pad + 82
            for line in wrap(result, 28):
                p.text(line, pad, y, 17.5, "words", "b")
                y += 24
            left, top, wide, pitch, high, size = pad, y - 8, width - 2 * pad, 28.6, 42, 12.2
            deep = high + 58
            total = top + deep + pad
        else:
            p.text(name, pad + 62, pad + 15, 14.5, "how")
            p.text(result, pad + 62, pad + 40, 19.5, "words", "b")
            for i, line in enumerate(wrap(how, 57)):
                p.text(line, pad, pad + 82 + i * 22, 14.5, "how")
            left, top, wide, pitch, high, size = 542, 16, 242, 31.4, 50, 13
            total = 152
            deep = total - 2 * top
        p.items.append(f'<rect x="{left}" y="{top:.1f}" width="{wide}" height="{deep:.1f}" rx="7" fill="{FRAME}"/>')
        flaps(p, left + (12 if not phone else 11), top + 11, pitch, high, [row])
        for i, line in enumerate(label):
            p.text(line, left + 13, top + 11 + high + 21 + i * 17.5, size, "label")
        p.text("Read the case", pad, total + front * .5 + 4.6, 13.5, "words", "b")
        p.items = [white(width, total, front)] + p.items + [leads(width - pad - 8, total + front / 2 - 4)]
        p.save(f"cases/{file}{'-phone' if phone else ''}.svg", total + front, f"{name}: {result}. {value} {' '.join(label)}", turning())


def contact(file, word, note):
    """A white key with a sign; four of them stand in a row."""
    logo = json.loads((OUT / "logos.json").read_text(encoding="utf-8"))["Telegram"][1]
    for phone in (False, True):
        width, high, front, x, s, gap, big, small = (340, 58, 11, 16, 34, 13, 16.5, 13) if phone else (205, 64, 12, 12, 30, 10, 16, 12)
        p = Sheet(width, "light")
        p.c.update(words=INK, note=SOFT, on="#ffffff")
        p.items.append(white(width, high, front))
        y = (high - s) / 2
        place = f'<g transform="translate({x} {y}) scale({s / 34:.3f})"'
        if file == "telegram":
            p.items.append(f'<path transform="translate({x} {y}) scale({s / 24:.3f})" fill="#26A5E4" d="{logo}"/>')
        elif file == "linkedin":
            p.items.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="5" fill="#0a66c2"/>')
            p.text("in", x + s / 2 - .5, y + s * .735, s * .68, "on", "b", "middle")
        elif file == "email":
            p.items.append(f'{place}><rect y="5" width="34" height="25" rx="4" fill="{INK}"/>'
                           f'<path fill="none" stroke="{TOP}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" d="M5 11l12 8.500 12-8.500"/></g>')
        else:
            p.items.append(f'{place}><path fill="{INK}" d="M5 0h16l9 9v22a3 3 0 0 1-3 3H5a3 3 0 0 1-3-3V3a3 3 0 0 1 3-3z"/>'
                           f'<path fill="{FRONT}" d="M21 0l9 9h-7a2 2 0 0 1-2-2z"/>'
                           f'<path stroke="{TOP}" stroke-width="2.2" stroke-linecap="round" d="M8 15h16M8 21h16M8 27h10"/></g>')
        p.text(word, x + s + gap, high / 2 - 4, big, "words", "b")
        p.text(note, x + s + gap, high / 2 + 16, small, "note")
        p.items.append(leads(width - 27, high / 2 - 4) if phone else leads(width - 20, high / 2 - 13.5))
        p.save(f"cases/{file}{'-phone' if phone else ''}.svg", high + front, f"{word}: {note}")


def facts():
    """How WS Office looks at an answer before it leaves: every fact, where it was found, what happens."""
    rows = (("headphones $39", "price list", "goes out"), ("two for $78", "counted", "goes out"), ("delivery $3", "tool result", "goes out"),
            ("example.com/care", "knowledge", "goes out"), ("case $15", "nowhere", "written again"))
    better = ("case $12", "price list", "goes out")
    for phone in (False, True):
        columns = ((16, "In the answer"), (11, "Found in")) if phone else ((23, "In the answer"), (14, "Found in"), (13, "What happens"))
        width, pad, gap, line = (340, 10, 8, 10.5) if phone else (800, 20, 18, 13)
        pitch = (width - 2 * pad - gap * (len(columns) - 1)) / sum(n for n, _ in columns)
        high, top = pitch * 1.75, pad + line + 9
        p = Sheet(width, "dark")
        p.c.update(head=DIM)
        x = pad
        for c, (count, title) in enumerate(columns):
            p.text(title, x + 1, top - 8, line, "head")
            lines = [(row[c].ljust(count), row[c].ljust(count), PALE if c == 0 else DIM, PALE if c == 0 else DIM) for row in rows[:-1]]
            lines.append((better[c].ljust(count), rows[-1][c].ljust(count), PALE if c == 0 else DIM, CORAL))
            flaps(p, x, top, pitch, high, lines)
            x += count * pitch + gap
        height = top + len(rows) * (high + 4) - 4 + pad
        p.items.insert(0, f'<rect width="{width}" height="{height + 7:.1f}" rx="10" fill="#05070a"/><rect width="{width}" height="{height:.1f}" rx="10" fill="{FRAME}"/>')
        p.save(f"cases/facts{'-phone' if phone else ''}.svg", height + 7,
               "An example. Four facts of an answer were found in the price list, by counting, in a tool result and in the knowledge. "
               "A price of $15 was found nowhere, so the answer is written again with $12.", turning(5, "old"))


def speed():
    """Atlas before and after: every bar is a key, the time before is the whole width."""
    rows = (("A page while 200 guests come at once", "10 s", "0.1 s", .01), ("A filter on a slowed phone", "3.6 s", "0.4 s", .111),
            ("How far the page jumps while it loads, CLS", "0.63", "0", 0))
    for phone in (False, True):
        width, pad, high, size, line = (340, 14, 26, 14, 11.5) if phone else (800, 24, 32, 17, 14.5)
        wide, step, lip = width - 2 * pad, 2 * high + line + (38 if phone else 46), 5
        p = Sheet(width, "dark")
        p.c.update(head="#b4bdc7", pale=PALE, words=INK)
        for r, (title, before, after, share) in enumerate(rows):
            y = pad + r * step
            p.text(title, pad, y + line, line, "head")
            y += line + 11
            p.items.append(f'<rect x="{pad}" y="{y}" width="{wide}" height="{high}" rx="6" fill="#0b0e12"/>'
                           f'<rect x="{pad + .5}" y="{y + .5}" width="{wide - 1}" height="{high - lip}" rx="5.5" fill="#2b323b" stroke="#454e58"/>')
            p.text("before", pad + 12, y + (high - lip) / 2 + line * .34, line, "head")
            p.text(before, pad + wide - 12, y + (high - lip) / 2 + size * .36, size, "pale", "b", "end")
            y += high + 5
            bar = max(8, share * wide) if share else 0
            if bar:
                p.items.append(f'<rect x="{pad}" y="{y}" width="{bar:.1f}" height="{high}" rx="{min(6, bar / 2.6):.1f}" fill="#9aa5b1"/>'
                               f'<rect x="{pad}" y="{y}" width="{bar:.1f}" height="{high - lip}" rx="{min(6, bar / 2.6):.1f}" fill="{TOP}"/>')
            x = pad + bar + (12 if bar else 1)
            p.text(after, x, y + (high - lip) / 2 + size * .36, size, "pale", "b")
            p.text("after", x + len(after) * ADV * size + 10, y + (high - lip) / 2 + line * .34, line, "head")
        height = pad + len(rows) * step - (38 if phone else 46) + 22 + pad * .2
        p.items.insert(0, f'<rect width="{width}" height="{height + 7:.1f}" rx="10" fill="#05070a"/><rect width="{width}" height="{height:.1f}" rx="10" fill="{FRAME}"/>')
        p.save(f"cases/speed{'-phone' if phone else ''}.svg", height + 7,
               "; ".join(f"{title}: {before} before, {after} after" for title, before, after, _ in rows))


def exam():
    """The exam of the BAESILVY coach: a key for every check, red when it passed."""
    for phone in (False, True):
        width, pad, across = (340, 12, 17) if phone else (800, 20, 34)
        pitch = (width - 2 * pad + 3) / across
        cell, lip, down = pitch - 3, 3.2, 204 // across
        p = Sheet(width, "dark")
        p.c.update(head="#b4bdc7", pale=PALE)
        for n in range(204):
            x, y = pad + n % across * pitch, pad + n // across * pitch
            good = n not in (61, 142)
            top, side = ("#d92d1a", "#8f1c10") if good else ("#2b323b", "#0b0e12")
            p.items.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="3.5" fill="{side}"/>'
                           f'<rect{f" class=\"lit\" style=\"animation-delay:{.2 + n * .012:.2f}s\"" if good else ""} x="{x:.1f}" y="{y:.1f}" '
                           f'width="{cell:.1f}" height="{cell - lip:.1f}" rx="3.5" fill="{top}"/>')
        y, size = (pad + down * pitch + 20, 13.5) if phone else (pad + down * pitch + 25, 15.5)
        p.text("202 of 204 checks passed", pad, y, size, "pale", "b")
        topics = ("technique, pain, pregnancy, diets,", "prices, break-in attempts, group chats")
        for i, line in enumerate(topics if phone else [" ".join(topics)]):
            p.text(line, pad if phone else width - pad - 3, y + (i + 1) * 17 if phone else y, 11.8 if phone else 12.2, "head", anchor="start" if phone else "end")
        height = y + (48 if phone else 19)
        p.items.insert(0, f'<rect width="{width}" height="{height + 7:.1f}" rx="10" fill="#05070a"/><rect width="{width}" height="{height:.1f}" rx="10" fill="{FRAME}"/>')
        p.save(f"cases/exam{'-phone' if phone else ''}.svg", height + 7, "A key for each of the 204 automatic checks of the AI coach; 202 are lit",
               "@media(prefers-reduced-motion:no-preference){.lit{animation:lit .5s both}}@keyframes lit{from{fill:#2b323b}}")


def everything():
    (OUT / "cases").mkdir(exist_ok=True)
    for one in CASES:
        case(*one)
    for one in CONTACTS:
        contact(*one)
    facts()
    speed()
    exam()


if __name__ == "__main__":
    everything()
