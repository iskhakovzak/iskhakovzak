"""Refreshes the list of merged pull requests in README.md.

Only merged pull requests in other people's public repositories count.
fixes.json holds a sentence for each; a new one shows its own title until it gets a sentence.
Run: python update.py (needs the GitHub CLI, signed in or with GH_TOKEN)
"""
import json
import re
import subprocess
from pathlib import Path

LOGIN = "iskhakovzak"
VISIBLE = 20  # the rest is folded
README = Path(__file__).with_name("README.md")
QUERY = """query($q: String!, $after: String) {
  search(query: $q, type: ISSUE, first: 100, after: $after) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes { ... on PullRequest {
      number title url
      repository { name nameWithOwner stargazerCount isPrivate }
    } }
  }
}"""


def merged():
    found, after = [], None
    while True:
        args = ["gh", "api", "graphql", "-f", f"query={QUERY}",
                "-f", f"q=is:pr is:merged is:public author:{LOGIN} -user:{LOGIN}"]
        if after:
            args += ["-f", f"after={after}"]
        out = subprocess.run(args, check=True, capture_output=True, encoding="utf-8").stdout
        page = json.loads(out)["data"]["search"]
        found += [n for n in page["nodes"] if n and not n["repository"]["isPrivate"]]
        if not page["pageInfo"]["hasNextPage"]:
            return found
        after = page["pageInfo"]["endCursor"]


def stars(n):
    if n < 1000:
        return str(n)
    return f"{n / 1000:.1f}".removesuffix(".0") + "k" if n < 10_000 else f"{n // 1000}k"


def plain(title):
    title = re.sub(r"^\W*\w+(\([^)]*\))?!?:\s*", "", title)
    title = re.sub(r"([\\`*_\[\]<>#|@])", r"\\\1", title)
    return title[:1].upper() + title[1:]


def put(text, name, value):
    pattern = rf"(<!-- {name} -->).*?(<!-- /{name} -->)"
    text, count = re.subn(pattern, lambda m: m[1] + value + m[2], text, flags=re.S)
    assert count == 1, f"marker {name} found {count} times"
    return text


def main():
    words = json.loads(README.with_name("fixes.json").read_text(encoding="utf-8"))
    prs = merged()
    text = README.read_text(encoding="utf-8")
    shown = int(re.search(r"<!-- count -->(\d*)", text)[1] or 0)
    if len(prs) < shown:
        raise SystemExit(f"search returned {len(prs)} pull requests, the page shows {shown}; left as it is")
    prs.sort(key=lambda p: (-p["repository"]["stargazerCount"], p["repository"]["nameWithOwner"], -p["number"]))
    lines = []
    for p in prs:
        repo = p["repository"]
        sentence = words.get(f"{repo['nameWithOwner']}#{p['number']}") or plain(p["title"])
        lines.append(f"- **{repo['name']}** ★ {stars(repo['stargazerCount'])}<br>{sentence} "
                     f"[#{p['number']}]({p['url']})")
    text = put(text, "count", str(len(prs)))
    text = put(text, "projects", str(len({p["repository"]["nameWithOwner"] for p in prs})))
    listed = "\n".join(lines[:VISIBLE])
    if lines[VISIBLE:]:
        listed += (f"\n\n<details><summary>{len(lines) - VISIBLE} more</summary>\n\n"
                   + "\n".join(lines[VISIBLE:]) + "\n\n</details>")
    text = put(text, "list", f"\n\n{listed}\n\n")
    README.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
