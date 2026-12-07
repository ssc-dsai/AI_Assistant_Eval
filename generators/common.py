"""Shared helpers: paths, filler prose and headless rendering."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))
sys.dont_write_bytecode = True
from filler import Filler, SITES, TOPICS  # noqa: E402,F401

UI, API = ROOT / "assistant-tests", ROOT / "api-tests"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def test_dir(step):
    """Return the directory of a step, for example test_dir('UI-02.1') or test_dir('API-03.1')."""
    hits = [p for p in (API if step.startswith("API") else UI).glob(step + "-*") if p.is_dir()]
    if len(hits) != 1:
        raise SystemExit(f"{step}: expected one directory, found {hits}")
    return hits[0]


def screenshot(html, out, width, height, scale=2):
    """Render an HTML string to PNG with headless Chrome."""
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/profile",
                        f"--force-device-scale-factor={scale}", f"--window-size={width},{height}",
                        f"--screenshot={out}", page.as_uri()], check=True, capture_output=True, timeout=90)
