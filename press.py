"""The red button on the page: counts the people who pressed it and draws the counter.

A press is an issue in this repository with the title below; press.yml runs this file for each of them.
Only the number gets onto the page. Nothing that a visitor writes is read, shown or run.
"""
import json
import subprocess
import sys

from draw import Sheet

REPO = "iskhakovzak/iskhakovzak"
TITLE = "Press the red button"
THANKS = "Counted, thank you! The number on the page changes within a few minutes. One press per person counts."
OWN = "The button works. The owner's own press is not counted."


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, encoding="utf-8").stdout


def presses():
    pages = json.loads(gh("api", "--paginate", "--slurp", f"repos/{REPO}/issues?state=all&per_page=100"))
    return [i for page in pages for i in page if i["title"].strip() == TITLE and "pull_request" not in i]


def draw(count):
    p = Sheet(480, "dark")
    p.c.update(face="#f0f3f6", low="#9198a1", digit="#ff6a55")
    p.items.append('<rect width="480" height="164" rx="12" fill="#05070a"/><rect width="480" height="156" rx="12" fill="#14181d"/>')
    x, y = 100, 74
    p.items.append(
        f'<ellipse cx="{x}" cy="{y + 34}" rx="76" ry="36" fill="#05070a"/><ellipse cx="{x}" cy="{y + 27}" rx="76" ry="36" fill="#3d444d"/>'
        f'<ellipse cx="{x}" cy="{y + 26}" rx="62" ry="28" fill="#0d1117"/>'
        f'<g class="cap"><path fill="#8f1c10" d="M{x - 56} {y - 8}v32a56 25 0 0 0 112 0v-32z"/>'
        f'<ellipse cx="{x}" cy="{y - 8}" rx="56" ry="25" fill="#d92d1a"/>'
        f'<path fill="none" stroke="#ff8a78" stroke-width="3" stroke-linecap="round" d="M{x - 42} {y - 14}a44 17 0 0 1 40 -12"/></g>'
        # the front of the ring covers the lower part of the cap
        f'<path fill="#3d444d" d="M{x - 76} {y + 27}a76 36 0 0 0 152 0h-14a62 28 0 0 1 -124 0z"/>')
    p.text("Press it", 208, 42, 22, "face", "b")
    digits = f"{count:05}"
    for i, ch in enumerate(digits):
        left = 208 + i * 40
        p.items.append(f'<rect x="{left}" y="56" width="37" height="52" rx="4" fill="#23282f"/>')
        p.text(ch, left + 18.5, 95, 36, "digit" if i >= 5 - len(str(count)) and count else "low", "b", "middle")
        p.items.append(f'<path stroke="#14181d" stroke-width="1.5" d="M{left} 82h37"/>')
    p.text("person has pressed it" if count == 1 else "people have pressed it" if count else "nobody has pressed it yet",
           208, 131, 14, "low")
    p.save("press.svg", 164, f"A red button. Pressed by {count} people",
           "@media(prefers-reduced-motion:no-preference){.cap{animation:push 4s 1s infinite}}"
           "@keyframes push{0%,12%,100%{transform:none}4%{transform:translateY(17px)}6%{transform:translateY(17px)}}")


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
