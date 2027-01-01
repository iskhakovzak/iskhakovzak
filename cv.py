"""Prints the CV: assets/cv/cv.html becomes a PDF of one page. Needs Google Chrome.

update.py runs this when the numbers of the CV have changed. Run after any other change: python cv.py
"""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from draw import OUT

PAGE = OUT / "cv" / "cv.html"
PDF = OUT / "cv" / "Zakir-Iskhakov-CV.pdf"
CHROMES = (os.environ.get("CHROME"), shutil.which("google-chrome"), "C:/Program Files/Google/Chrome/Application/chrome.exe")


def print_pdf():
    """Replaces the PDF and returns True, or leaves it as it is when Chrome fails or the text needs a second page."""
    chrome = next((c for c in CHROMES if c and Path(c).exists()), None)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        new = Path(folder) / "cv.pdf"
        try:
            subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-first-run", "--no-pdf-header-footer", "--font-render-hinting=none",
                            f"--user-data-dir={Path(folder) / 'profile'}", f"--print-to-pdf={new}", PAGE.as_uri()], check=True, capture_output=True, timeout=60)
            data = new.read_bytes()
        except (OSError, TypeError, subprocess.SubprocessError) as error:
            print(f"the CV was not printed: {error}")
            return False
    pages = len(re.findall(rb"/Type\s*/Page\b", data))
    if pages != 1:
        print(f"the CV takes {pages} pages, the PDF is left as it was")
        return False
    PDF.write_bytes(data)
    return True


if __name__ == "__main__":
    print(print_pdf())
