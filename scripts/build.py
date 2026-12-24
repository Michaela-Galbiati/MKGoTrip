"""Create a minimal static artifact from the six existing destination images."""
from pathlib import Path
from html.parser import HTMLParser
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"

class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.files = set()
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "img" or tag == "script":
            self.files.add(attrs["src"])
        elif tag == "link" and attrs.get("rel") == "stylesheet":
            self.files.add(attrs["href"])

parser = Assets()
parser.feed((ROOT / "index.html").read_text(encoding="utf-8"))
if OUT.exists():
    shutil.rmtree(OUT)
for path in sorted(parser.files | {"index.html", "LICENSE"}):
    source = ROOT / path
    dest = OUT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
files = [f for f in OUT.rglob("*") if f.is_file()]
print(f"Built {len(files)} files ({sum(f.stat().st_size for f in files):,} bytes) in {OUT}")
