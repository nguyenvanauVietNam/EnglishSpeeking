"""Build a portable Windows x64 bundle from the published course and offline wheels."""

import argparse
import csv
import hashlib
import re
import tempfile
from collections import defaultdict
from email.parser import BytesHeaderParser
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = Path("11_PYTHON_SPEECH/models/vosk-model-small-en-us-0.15")
MODEL_FILES = (
    "README", "am/final.mdl", "conf/mfcc.conf", "conf/model.conf",
    "graph/Gr.fst", "graph/HCLr.fst", "graph/disambig_tid.int",
    "graph/phones/word_boundary.int", "ivector/final.dubm", "ivector/final.ie",
    "ivector/final.mat", "ivector/global_cmvn.stats", "ivector/online_cmvn.conf",
    "ivector/splice.conf",
)
ROOT_FILES = ("index.html", "README.md", "START_HERE.md", "Start-Hiwamari.ps1", "Start-Hiwamari.cmd")
COURSE_DIRS = (
    "00_START", "01_ROADMAP", "02_LEVELS", "03_TOPICS", "04_TEMPLATES", "05_ASSESSMENT",
    "06_CODEX", "07_TRACKING", "08_EXAMPLES", "09_NOTES", "10_HTML_SITE", "11_PYTHON_SPEECH",
    "12_SKILL_SPEC", "LESSONS", "BATCH_REPORTS", "scripts",
)
FILE_TYPES = {
    ".css", ".csv", ".html", ".in", ".js", ".md", ".mp3", ".png", ".py",
    ".tsv", ".txt", ".webp", ".woff2",
}
ALREADY_COMPRESSED = {".mp3", ".png", ".webp", ".whl", ".woff2"}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def wheel_lock(wheels):
    packages = defaultdict(list)
    versions = {}
    for wheel in wheels:
        with ZipFile(wheel) as archive:
            (metadata_path,) = [name for name in archive.namelist() if name.endswith(".dist-info/METADATA")]
            info = BytesHeaderParser().parsebytes(archive.read(metadata_path))
        name = re.sub(r"[-_.]+", "-", info["Name"]).lower()
        version = info["Version"]
        if versions.setdefault(name, version) != version:
            raise ValueError(f"Wheelhouse contains multiple versions of {name}")
        packages[name].append(f"--hash=sha256:{sha256(wheel)}")

    requirements = (ROOT / "11_PYTHON_SPEECH/requirements.txt").read_text(encoding="utf8").splitlines()
    for line in requirements:
        name, version = line.split("==")
        if versions.get(name) != version:
            raise ValueError(f"Wheelhouse is missing {line}")
    return "".join(f"{name}=={versions[name]} {' '.join(sorted(packages[name]))}\n" for name in sorted(packages))


def list_app_files():
    files = {ROOT / name for name in ROOT_FILES}
    for directory in COURSE_DIRS:
        files.update(
            path for path in (ROOT / directory).rglob("*")
            if path.is_file() and path.suffix.lower() in FILE_TYPES
            and all(not part.startswith(".") for part in path.relative_to(ROOT).parts)
        )
    files.update(ROOT / MODEL_DIR / name for name in MODEL_FILES)
    for file in files:
        if not file.is_file() or not file.resolve().is_relative_to(ROOT):
            raise ValueError(f"Missing or external file: {file}")

    with (ROOT / "01_ROADMAP/DAILY_INDEX_1080.csv").open(encoding="utf-8-sig", newline="") as source:
        days = list(csv.DictReader(source))
    if len(days) != 1080:
        raise ValueError("The portable bundle needs all 1,080 lessons")
    for row in days:
        day = row["day"]
        if not {
            ROOT / "LESSONS" / row["level"] / (day + ".html"),
            ROOT / "10_HTML_SITE/audio/by_day" / (day + ".mp3"),
        }.issubset(files):
            raise ValueError(f"Missing published HTML or audio for {day}")
    return sorted(files)


def package(output, wheelhouse):
    wheels = sorted(wheelhouse.glob("*.whl"))
    lock = wheel_lock(wheels)
    files = list_app_files()
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = tempfile.NamedTemporaryFile(prefix=output.stem + "-", suffix=".partial", dir=output.parent, delete=False)
    draft = Path(temporary.name)
    temporary.close()
    try:
        with ZipFile(draft, "w", compression=ZIP_DEFLATED, compresslevel=3) as bundle:
            for file in files:
                name = "Hiwamari/" + file.relative_to(ROOT).as_posix()
                mode = ZIP_STORED if file.suffix.lower() in ALREADY_COMPRESSED else ZIP_DEFLATED
                bundle.write(file, name, compress_type=mode)
            for wheel in wheels:
                bundle.write(wheel, "Hiwamari/wheelhouse/" + wheel.name, compress_type=ZIP_STORED)
            bundle.writestr("Hiwamari/wheelhouse/requirements.lock.txt", lock)
        with ZipFile(draft) as bundle:
            bad_entry = bundle.testzip()
            if bad_entry:
                raise ValueError(f"Archive integrity check failed: {bad_entry}")
        draft.replace(output)
    finally:
        draft.unlink(missing_ok=True)
    print(f"{output} ({output.stat().st_size / 2**20:.1f} MiB, {len(wheels)} wheels)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheelhouse", type=Path, default=ROOT / "wheelhouse")
    parser.add_argument("--output", type=Path, default=ROOT / "dist/Hiwamari-Windows-x64.zip")
    args = parser.parse_args()
    package(args.output.resolve(), args.wheelhouse.resolve())


if __name__ == "__main__":
    main()
