"""Package the generated Hiwamari course for static hosting."""

import csv
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from build_html import ROOT

OUTPUT = ROOT / "dist/Hiwamari-GitHub-Pages.zip"
ASSET_DIR = Path("10_HTML_SITE")
ASSETS = (
    "academy.css", "academy.js", "lesson.js", "speaking.js",
    "speech-recorder.js", "vocabulary.js", "BUILD_RUN_GUIDE.md",
    "fonts/source-serif-4.woff2", "fonts/source-serif-4-italic.woff2",
    "fonts/LICENSE-Source-Serif-4.md", "scenes/cartoon-scenes.png",
    "scenes/cartoon-speaking.png", "scenes/hiwamari-home.png",
)
COMPRESSED = {".mp3", ".png", ".woff2"}


def site_files():
    yield Path("index.html")
    yield from (ASSET_DIR / name for name in ASSETS)
    roadmap = ROOT / "01_ROADMAP/DAILY_INDEX_1080.csv"
    with roadmap.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            day = row["day"]
            lesson = Path("LESSONS") / row["level"] / day
            yield lesson.with_suffix(".html")
            yield lesson.with_suffix(".md")
            yield ASSET_DIR / "audio" / "by_day" / f"{day}.mp3"


def main():
    OUTPUT.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUTPUT.parent) as temp:
        package = Path(temp) / OUTPUT.name
        with ZipFile(package, "w", ZIP_DEFLATED) as archive:
            for relative in site_files():
                source = ROOT / relative
                name = relative.as_posix()
                if relative.suffix == ".html":
                    html = source.read_text(encoding="utf-8")
                    html = html.replace("<head>", '<head><meta name="hiwamari-mode" content="static">', 1)
                    archive.writestr(name, html.encode("utf-8"))
                else:
                    compression = ZIP_STORED if relative.suffix in COMPRESSED else ZIP_DEFLATED
                    archive.write(source, name, compress_type=compression)
        package.replace(OUTPUT)
    print(f"{OUTPUT} ({OUTPUT.stat().st_size / 2**20:.1f} MiB)")


if __name__ == "__main__":
    main()
