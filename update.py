"""Refreshes the accepted pull requests in README.md and the pictures in assets.

Only pull requests in other people's public repositories count: merged ones, and closed ones whose change
a maintainer put on the main branch under the same title and author.
fixes.json holds a sentence for each; a new one shows its own title until it gets a sentence.
Run: python update.py (needs the GitHub CLI, signed in or with GH_TOKEN)
"""
import json
import re
import subprocess
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import cv
import draw
import keyboard
import press
import widgets

LOGIN = "iskhakovzak"
VISIBLE = 5  # projects; the rest is folded
# marked red on the keyboard and on the board; add new AI projects by hand
AI = {"harry0703/MoneyPrinterTurbo", "thedotmack/claude-mem", "zhayujie/CowAgent", "linshenkx/prompt-optimizer",
      "Yeachan-Heo/oh-my-codex", "modelscope/FunASR", "jarrodwatts/claude-hud", "chidiwilliams/buzz",
      "infiniflow/ragflow", "micro/go-micro", "l0ng-ai/openidea",
      "HKUDS/RAG-Anything", "w-okada/voice-changer", "harvard-edge/cs249r_book",
      "OthmanAdi/planning-with-files", "stablyai/orca", "ultraworkers/claw-code", "ollama/ollama",
      "Shubhamsaboo/awesome-llm-apps", "heygen-com/hyperframes", "CherryHQ/cherry-studio", "AlexsJones/llmfit",
      "Yuan1z0825/nature-skills", "Thysrael/Horizon", "openclaw/openclaw",
      "ai-job-search-dev/ai-job-search", "ruvnet/ruflo", "DeusData/codebase-memory-mcp", "HKUDS/DeepTutor",
      "microsoft/ai-agents-for-beginners", "career-ops-hq/career-ops", "microsoft/SkillOpt"}
README = Path(__file__).with_name("README.md")
MARK = '<img src="assets/ai.svg" width="24" align="absmiddle" alt="AI">'
QUERY = """query($q: String!, $after: String) {
  search(query: $q, type: ISSUE, first: 100, after: $after) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes { ... on PullRequest {
      number title url closedAt
      repository { name nameWithOwner stargazerCount isPrivate primaryLanguage { name color } }
    } }
  }
}"""


def search(state):
    found, after = [], None
    while True:
        args = ["gh", "api", "graphql", "-f", f"query={QUERY}",
                "-f", f"q=is:pr {state} is:public author:{LOGIN} -user:{LOGIN}"]
        if after:
            args += ["-f", f"after={after}"]
        out = subprocess.run(args, check=True, capture_output=True, encoding="utf-8").stdout
        page = json.loads(out)["data"]["search"]
        found += [n for n in page["nodes"] if n and not n["repository"]["isPrivate"]]
        if not page["pageInfo"]["hasNextPage"]:
            return found
        after = page["pageInfo"]["endCursor"]


def landed(pr):
    """Is the change of this closed pull request on the main branch, with LOGIN as its author or, when it came with other changes, as a co-author?"""
    closed = datetime.fromisoformat(pr["closedAt"])
    since, until = (f"{closed + timedelta(days=d):%Y-%m-%dT%H:%M:%SZ}" for d in (-1, 2))
    # GitHub's own ?author= filter misses new commits, so the author is compared here
    path = f"repos/{pr['repository']['nameWithOwner']}/commits?since={since}&until={until}&per_page=100"
    out = subprocess.run(["gh", "api", "--paginate", "--slurp", path],
                         check=True, capture_output=True, encoding="utf-8").stdout
    title = pr["title"].replace("`", "").casefold()

    def holds(commit):
        message = commit["commit"]["message"].replace("`", "").casefold()
        if (commit["author"] or {}).get("login") == LOGIN:
            return message.startswith(title)
        return f"#{pr['number']} " in message and f"co-authored-by: {LOGIN} <" in message

    return any(holds(c) for page in json.loads(out) for c in page)


def merged():
    return search("is:merged") + [pr for pr in search("is:closed is:unmerged") if landed(pr)]


def stars(n):
    if n >= 1_000_000:
        return f"{n // 100_000 / 10}M"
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


def refresh_cv(**live):
    """Puts the new numbers into the CV and prints it again; while they stay the same, so does the PDF."""
    old = cv.PAGE.read_text(encoding="utf-8")
    text = old
    for name, value in live.items():
        text = put(text, name, value)
    if text == old and cv.PDF.exists():
        return
    cv.PAGE.write_text(put(text, "day", f"{datetime.now().day} {datetime.now():%B %Y}"), encoding="utf-8", newline="\n")
    if not cv.print_pdf():  # the next update tries again
        cv.PAGE.write_text(old, encoding="utf-8", newline="\n")


def main():
    words = json.loads(README.with_name("fixes.json").read_text(encoding="utf-8"))
    prs = merged()
    text = README.read_text(encoding="utf-8")
    shown = int(re.search(r"<!-- count -->(\d*)", text)[1] or 0)
    if len(prs) < shown:
        raise SystemExit(f"search returned {len(prs)} pull requests, the page shows {shown}; left as it is")
    projects = {}
    for p in sorted(prs, key=lambda p: -p["number"]):
        projects.setdefault(p["repository"]["nameWithOwner"], []).append(p)
    ranked = sorted(projects.items(), key=lambda item: (-item[1][0]["repository"]["stargazerCount"], item[0]))
    order = {p["url"]: i for i, p in enumerate(sorted(prs, key=lambda p: (p["closedAt"], p["number"])))}
    rows, drawn = [], []
    for full, group in ranked:
        repo = group[0]["repository"]
        done = "<br>".join(f"{words.get(f'{full}#{p['number']}') or plain(p['title'])} [#{p['number']}]({p['url']})"
                           for p in group)
        rows.append(f"- **{draw.called(full)}** ★ {stars(repo['stargazerCount'])}{f' {MARK}' if full in AI else ''}<br>{done}")
        drawn.append((full, repo["stargazerCount"], full in AI, sorted(order[p["url"]] for p in group)))
    text = put(text, "count", str(len(prs)))
    text = put(text, "projects", str(len(projects)))
    text = put(text, "ai", str(sum(ai for _, _, ai, _ in drawn)))
    waiting = len(search("is:open draft:false"))
    text = put(text, "waiting", str(waiting))
    listed = "\n".join(rows[:VISIBLE])
    if rows[VISIBLE:]:
        listed += (f"\n\n<details>{draw.fold('more', f'{len(rows) - VISIBLE} more projects')}\n\n"
                   + "\n".join(rows[VISIBLE:]) + "\n\n</details>")
    text = put(text, "list", f"\n\n{listed}\n\n")
    ours = subprocess.run(["git", "ls-files", "*.py"], check=True, capture_output=True, encoding="utf-8", cwd=README.parent).stdout.split()
    lines = sum(len((README.parent / f).read_text(encoding="utf-8").splitlines()) for f in ours)
    text = put(text, "lines", f"{lines:,}")
    total = sum(count for _, count, _, _ in drawn)
    press.draw(stars=total)
    draw.numbers(len(prs), stars(total), len(projects), waiting)
    refresh_cv(count=str(len(prs)), projects=str(len(projects)), ai=str(sum(ai for _, _, ai, _ in drawn)), stars=stars(total))
    keyboard.everything(drawn, stars)
    repos = [group[0]["repository"] for _, group in ranked]
    spoken = Counter((r["primaryLanguage"]["name"], r["primaryLanguage"]["color"] or "#8c959f") for r in repos if r["primaryLanguage"])
    languages = [(name, color[1:], n) for (name, color), n in sorted(spoken.items(), key=lambda i: (-i[1], i[0]))]
    widgets.everything([(draw.called(r["nameWithOwner"]), (r["primaryLanguage"] or {}).get("name"), r["stargazerCount"], r["nameWithOwner"] in AI)
                        for r in repos], languages, stars)
    README.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
