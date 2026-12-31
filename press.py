"""The red button on the page: counts the people who pressed it and draws the counter.

A press is an issue in this repository with the title below; press.yml runs this file for each of them.
Only the number gets onto the page. Nothing that a visitor writes is shown or run.
The number of stars comes from numbers.json, which update.py writes.
"""
import json
import subprocess
import sys

from draw import ADV, OUT, Sheet

REPO = "iskhakovzak/iskhakovzak"
TITLE = "Press the red button"
THANKS = "Counted, thank you! The page shows it within a few minutes. One press per person counts."
OWN = "The button works. The owner's own press is not counted."


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, encoding="utf-8").stdout


def presses():
    pages = json.loads(gh("api", "--paginate", "--slurp", f"repos/{REPO}/issues?state=all&per_page=100"))
    return [i for page in pages for i in page if i["title"].strip() == TITLE and "pull_request" not in i]


def draw(count):
    """The exact number of stars on large flaps, the button, and how many people have pressed it."""
    stars = str(json.loads((OUT / "numbers.json").read_text(encoding="utf-8"))["stars"])
    words = (("Be the first", "to press the button") if not count else
             (f"{count:,} {'person' if count == 1 else 'people'}", f"{'has' if count == 1 else 'have'} pressed the button"))
    for phone in (False, True):
        width, height = (340, 262) if phone else (800, 212)
        p = Sheet(width, "dark")
        p.c.update(face="#f0f3f6", low="#9198a1", digit="#ff6a55")
        p.items.append(f'<rect width="{width}" height="{height}" rx="12" fill="#05070a"/>'
                       f'<rect width="{width}" height="{height - 8}" rx="12" fill="#14181d"/>')
        # the flaps, with a wider gap before every three digits
        left, top, room = (20, 44, 300) if phone else (248, 50, 524)
        wide = 8 if phone else 16
        gaps = (len(stars) - 1) // 3
        pitch = min((room - wide * gaps) / len(stars), 44 if phone else 72)
        high, size = pitch * 1.36, pitch * .98
        p.text("stars on the projects with my code", left, top - (13 if phone else 16), 12.5 if phone else 16, "low")
        x = left
        for i, ch in enumerate(stars):
            if i and (len(stars) - i) % 3 == 0:
                x += wide
            p.items.append(f'<rect x="{x:.1f}" y="{top}" width="{pitch - 4:.1f}" height="{high:.1f}" rx="5" fill="#23282f"/>')
            p.text(ch, x + (pitch - 4) / 2, top + high / 2 + size * .345, size, "digit", "b", "middle")
            p.items.append(f'<path stroke="#14181d" stroke-width="1.5" d="M{x:.1f} {top + high / 2:.1f}h{pitch - 4:.1f}"/>')
            x += pitch
        if phone:
            button(p, 88, 172, .82)
            p.text(words[0], 168, 178, 17, "face", "b")
            p.text(words[1], 168, 197, 11, "low")
        else:
            button(p, 124, 88, 1.18)
            p.text(words[0], left, top + high + 34, 19, "face", "b")
            p.text(words[1], left + (len(words[0]) + 1) * ADV * 19, top + high + 34, 19, "low")
        p.save(f"press{'-phone' if phone else ''}.svg", height,
               f"{int(stars):,} stars on the projects with my code. {' '.join(words)}",
               "@media(prefers-reduced-motion:no-preference){.cap{animation:push 4s 1s infinite}}"
               "@keyframes push{0%,12%,100%{transform:none}4%{transform:translateY(17px)}6%{transform:translateY(17px)}}")


def button(p, x, y, k):
    p.items.append(
        f'<g transform="translate({x} {y}) scale({k})">'
        '<ellipse cy="34" rx="76" ry="36" fill="#05070a"/><ellipse cy="27" rx="76" ry="36" fill="#3d444d"/>'
        '<ellipse cy="26" rx="62" ry="28" fill="#0d1117"/>'
        '<g class="cap"><path fill="#8f1c10" d="M-56 -8v32a56 25 0 0 0 112 0v-32z"/>'
        '<ellipse cy="-8" rx="56" ry="25" fill="#d92d1a"/>'
        '<path fill="none" stroke="#ff8a78" stroke-width="3" stroke-linecap="round" d="M-42 -14a44 17 0 0 1 40 -12"/></g>'
        # the front of the ring covers the lower part of the cap
        '<path fill="#3d444d" d="M-76 27a76 36 0 0 0 152 0h-14a62 28 0 0 1 -124 0z"/></g>')


def main():
    owner = REPO.split("/")[0]
    found = presses()
    draw(len({i["user"]["login"] for i in found if i["user"] and i["user"]["login"] != owner}))
    if "--close" in sys.argv:
        for issue in found:
            if issue["state"] == "open":
                gh("issue", "close", str(issue["number"]), "-R", REPO, "-c",
                   OWN if (issue["user"] or {}).get("login") == owner else THANKS)


if __name__ == "__main__":
    main()
