"""Draws what maintainers wrote under my pull requests: a white key for each, the name stands on its front side.

The words are theirs, letter for letter; "…" stands where a sentence is shortened. README.md links every key to its comment.
Run after a change: python quotes.py
"""
from textwrap import wrap

from draw import ADV, Sheet

# file, the width of the key, the words, who wrote them and where; the longest one lies at the bottom like a space bar
QUOTES = (
    ("ollama", 272, "LGTM. Thanks!", "Jeffrey Morgan, ollama"),
    ("cs249r", 520, "Thank you, this was a real gap between what we told students and what we saved.", "Vijay Janapa Reddi, Harvard’s cs249r_book"),
    ("llmfit", 520, "…checking the numbers against the tensors in three real checkpoints is the best argument you could bring.", "Alex Jones, llmfit"),
    ("styled-components", 272, "Brilliant thank you!", "Evan Jacobs, styled-components"),
    ("docx", 272, "Thanks @iskhakovzak, this is a careful fix.", "Dolan, docx"),
    ("hop", 520, "This is a clear fix, and the PR says plainly what changes for existing pipelines.", "Bart Maertens, Apache Hop"),
    ("ai-job-search", 800, "Thanks @iskhakovzak, this is a real bug and a good fix. I checked it with live web search results, and it did hide postings.", "Mads Lorentzen, ai-job-search"),
)
TOP, FRONT, EDGE, INK, SOFT = "#eef1f4", "#c3cbd4", "#ffffff", "#1f2328", "#3d444d"


def key(name, width, words, who, rows):
    """A key whose words are as large as they can be in so many rows, or in one row more if they do not fit."""
    pad, front = 18, 30
    words = f"“{words}”"
    size, lines = next((size, lines) for most in (rows, rows + 1) for size in (21, 19, 17, 16, 15, 14.2, 13.4)
                       for lines in [wrap(words, int((width - 2 * pad) / ADV / size))] if len(lines) <= (1 if size > 17 else most))
    step = size * 1.42
    high = max(78, len(lines) * step + 26)
    p = Sheet(width, "light")
    p.c.update(words=INK, who=SOFT)
    p.items.append(f'<rect width="{width}" height="{high + front:.1f}" rx="10" fill="{FRONT}"/>'
                   f'<rect x=".5" y=".5" width="{width - 1}" height="{high - 1:.1f}" rx="9.5" fill="{TOP}" stroke="{EDGE}"/>')
    y = high / 2 - step * (len(lines) - 1) / 2 + size * .34
    for i, line in enumerate(lines):
        p.text(line, pad, y + i * step, size, "words", "b")
    small = min(12.5, (width - 2 * pad - 20) / len(who) / ADV)
    p.text(who, pad, high + front * .5 + small * .36, small, "who")
    x, y = width - pad - 8, high + front / 2 - 4
    p.items.append(f'<path fill="none" stroke="{SOFT}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" d="M{x} {y + 8:.1f}l8-8m-6.5 0h6.500v6.500"/>')
    p.save(f"quotes/{name}.svg", high + front, f"{words} {who}".replace("&", "&amp;"))


def everything():
    for name, width, words, who in QUOTES:
        key(name, width, words, who, 2)
        key(f"{name}-phone", 340, words, who, 3)


if __name__ == "__main__":
    everything()
