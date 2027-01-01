"""Collects the code of my accepted pull requests: its characters stand on the keys of the wall.

Run before make.py to get the code of new ones too: python render/accepted_code.py
"""
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "assets/code.json"
LONGEST = 620  # characters kept from one pull request
SKIP = re.compile(r"(^|/)(tests?|specs?|__tests__|testdata|docs?|dist|changelog|\.changeset|fixtures)(/|_|$)"
                  r"|[._-](test|spec)s?\.|(^|/)test_|tests?\.\w+$|_spec\.rb$|\.(md|rst|txt|qmd|ya?ml|json|lock|test)$|changes", re.I)
COMMENT = re.compile(r"^(//|#|/?\*|--|<!--|\"\"\"|''')")


def fetch(key):
    repo, number = key.split("#")
    out = subprocess.run(["gh", "api", f"repos/{repo}/pulls/{number}/files?per_page=100"],
                         check=True, capture_output=True, encoding="utf-8").stdout
    lines = []
    for file in json.loads(out):
        if SKIP.search(file["filename"]):
            continue
        for line in file.get("patch", "").splitlines():
            line = re.sub(r"\s+", " ", line[1:]).strip() if line.startswith("+") else ""
            # one width for every character, and no addresses of people
            if len(line) > 3 and line.isascii() and line.isprintable() and not COMMENT.match(line) \
                    and not re.search(r"\w@\w+\.\w", line):
                lines.append(line)
    text = ""
    for line in lines:
        if len(text) + len(line) > LONGEST:
            break
        text += line + " "
    return text.strip()


def collect(keys):
    """{"owner/repo#1": "code"} for the given pull requests; only new ones are asked for."""
    known = json.loads(STORE.read_text(encoding="utf-8")) if STORE.exists() else {}
    new = [key for key in keys if key not in known]
    with ThreadPoolExecutor(6) as pool:
        known.update(zip(new, pool.map(fetch, new)))
    known = {key: known[key] for key in keys}
    STORE.write_text(json.dumps(known, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return known


if __name__ == "__main__":
    print(sum(map(len, collect(json.loads((ROOT / "fixes.json").read_text(encoding="utf-8"))).values())), "characters")
