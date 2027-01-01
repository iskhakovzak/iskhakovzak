"""The counter of the red button on the page: how many people have pressed it.

A press is an issue in this repository with the title below; press.yml runs this file for each of them.
Only the number gets onto the page. Nothing that a visitor writes is shown or run.
numbers.json keeps both numbers of the counter: this file brings the presses, update.py the stars.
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


def draw(**new):
    """Keeps a new number and draws the exact number of stars on large flaps and how many people have pressed the button."""
    file = OUT / "numbers.json"
    numbers = json.loads(file.read_text(encoding="utf-8")) | new
    file.write_text(json.dumps(numbers) + "\n", encoding="utf-8", newline="\n")
    stars, count = str(numbers["stars"]), numbers["presses"]
    words = (("Be the first", "to press the button") if not count else
             (f"{count:,} {'person' if count == 1 else 'people'}", f"{'has' if count == 1 else 'have'} pressed the button"))
    for phone in (False, True):
        # as tall as the picture of the button that stands next to it
        width, height, left, top, small, wide = (340, 176, 18, 44, 12.5, 7) if phone else (520, 272, 26, 74, 16, 11)
        p = Sheet(width, "dark")
        p.c.update(face="#f0f3f6", low="#9198a1")
        p.items.append(f'<rect width="{width}" height="{height}" rx="8" fill="#05070a"/>'
                       f'<rect width="{width}" height="{height - 7}" rx="8" fill="#14181d"/>')
        # the flaps, with a wider gap before every three digits
        gaps = (len(stars) - 1) // 3
        pitch = (width - 2 * left + 4 - wide * gaps) / max(len(stars), 7)
        high, size = pitch * 1.36, pitch * .98
        p.text("stars on the projects with my code", left, top - small * 1.1, small, "low")
        x = left
        for i, ch in enumerate(stars):
            if i and (len(stars) - i) % 3 == 0:
                x += wide
            p.items.append(f'<rect x="{x:.1f}" y="{top}" width="{pitch - 4:.1f}" height="{high:.1f}" rx="5" fill="#23282f"/>')
            p.text(ch, x + (pitch - 4) / 2, top + high / 2 + size * .345, size, "face", "b", "middle")
            p.items.append(f'<path stroke="#14181d" stroke-width="1.5" d="M{x:.1f} {top + high / 2:.1f}h{pitch - 4:.1f}"/>')
            x += pitch
        y, large = top + high + (34 if phone else 52), 17 if phone else 23
        p.text(words[0], left, y, large, "face", "b")
        p.text(words[1], left + (len(words[0]) + 1) * ADV * large, y, large * .78, "low")
        p.save(f"press{'-phone' if phone else ''}.svg", height, f"{int(stars):,} stars on the projects with my code. {' '.join(words)}")


def main():
    owner = REPO.split("/")[0]
    found = presses()
    draw(presses=len({i["user"]["login"] for i in found if i["user"] and i["user"]["login"] != owner}))
    if "--close" in sys.argv:
        for issue in found:
            if issue["state"] == "open":
                gh("issue", "close", str(issue["number"]), "-R", REPO, "-c",
                   OWN if (issue["user"] or {}).get("login") == owner else THANKS)


if __name__ == "__main__":
    main()
