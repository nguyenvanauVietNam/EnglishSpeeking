"""Check every published lesson against its manuscript and roadmap; write per-day evidence."""
import csv
import re
from filecmp import cmp
from html import escape, unescape
from pathlib import Path
from urllib.parse import urldefrag
from build_html import ASSETS, ROOT, audio_name, dialogue_parts, read_source, render_article

book = ROOT/"LESSONS"
with (ROOT/"01_ROADMAP/DAILY_INDEX_1080.csv").open(encoding="utf-8-sig",newline="") as f:
    days = list(csv.DictReader(f))
index = (ROOT/"index.html").read_text(encoding="utf8")
entries = re.findall(r'<script type="text/plain" id="day-(\d+)" data-level="([^"]+)">(.*?)</script>', index, re.S)
routes = {int(n):(lv,body) for n,lv,body in entries}
catalog = re.findall(r'class="daylink" href="#day-(\d+)"',index)
if len(entries)!=1080 or catalog!=[str(i) for i in range(1,1081)]:
    raise SystemExit("Incomplete or duplicate index routes")
audio = ASSETS / "audio"
with (audio / "audio_index.csv").open(encoding="utf-8-sig", newline="") as f:
    audio_rows = list(csv.DictReader(f))
if [row["day"] for row in audio_rows] != [row["day"] for row in days]:
    raise SystemExit("Incomplete, duplicate or out-of-order audio index")
expected_audio = {row["day"] + ".mp3" for row in days}
if {path.name for path in (audio / "by_day").glob("*.mp3")} != expected_audio:
    raise SystemExit("Unexpected or missing daily MP3 files")
titles = set()
records = []
for n,(r,audio_row) in enumerate(zip(days,audio_rows,strict=True),1):
    path = book/r["level"]/(r["day"]+".md")
    page = path.with_suffix(".html")
    errors = []
    try:
        meta,title,sections = read_source(path)
        if (n, r["day"],r["topic_id"],r["level"],r["topic"],r["focus"]) != (meta["day"],meta["id"],meta["topic_id"],meta["level"],meta["topic"],meta["focus"]):
            errors.append("metadata")
        if title in titles:
            errors.append("duplicate title")
        titles.add(title)
        html = page.read_text(encoding="utf8")
        lv,body = routes[n]
        if lv!=r["level"] or "<h1>"+escape(title)+"</h1>" not in body:
            errors.append("route metadata")
        article = html.split("<article>",1)[1].split("</article>",1)[0]
        head = article.split('<div class="lesson-goal">', 1)[0]
        args = (head, sections, r["topic_id"], r["day"])
        if not body.startswith(render_article(*args)) or article != render_article(*args, "../../"):
            errors.append("HTML and manuscript differ")
        mp3 = f'by_day/{r["day"]}.mp3'
        if (audio_row["level"], audio_row["lesson"], audio_row["mp3"]) != (r["level"], title, mp3):
            errors.append("audio index metadata")
        turns, _ = dialogue_parts(dict(sections)["Hội thoại Anh–Việt"])
        daily_audio = audio / mp3
        if not daily_audio.stat().st_size or not cmp(daily_audio, audio / audio_name(turns), shallow=False):
            errors.append("MP3 does not match the lesson dialogue")
        if article.count("<section")!=18 or article.count("<summary>Gợi ý</summary>")!=8 or article.count("data-check=")!=3:
            errors.append("missing activities")
        if article.count('class="speaking-lab" data-speaking') != 1 or '10_HTML_SITE/speaking.js' not in html:
            errors.append("missing speaking lab")
        if article.count('data-practice-sentence=') != (12 if lv == "A1" else 0):
            errors.append("A1 vocabulary practice")
        if article.count('data-topic-vocabulary') != (0 if lv == "A1" else 1):
            errors.append("topic vocabulary")
        if article.count('class="scene cartoon-scene"') != 1:
            errors.append("missing cartoon dialogue scene")
        first_section = re.search(r"<section[^>]*><h2[^>]*>([^<]+)", article)
        if not first_section or not first_section[1].startswith("Dialogue") or not re.search(
            r'class="reference-grid".*?>Grammar</h2>.*?>Vocabulary</h2>', article, re.S
        ):
            errors.append("lesson layout")
        if article.count('class="turn"') != 4 or article.count('class="translation" lang="vi"') != 4:
            errors.append("bilingual dialogue")
        if any(marker not in article for marker in (
            "Listen &amp; Speak", "Read &amp; Write", "data-draft", "Check what you heard", "See a model opening"
        )):
            errors.append("four-skills practice")
        for name,raw in sections:
            if name.startswith("Lịch ") and sum(map(int,re.findall(r"^- (\d+) phút",raw,re.M)))!=int(name.split()[1]):
                errors.append(name)
        for href in re.findall(r'(?:href|src)="([^"]+)"',html):
            target=urldefrag(unescape(href)).url
            if not (page.parent/target).is_file():
                errors.append("missing "+href)
        for k in [n-1,n+1]:
            if 1<=k<=len(days):
                adj=days[k-1]
                if f'../{adj["level"]}/{adj["day"]}.html' not in html:
                    errors.append("adjacent link")
    except (ValueError,OSError,KeyError,IndexError) as ex:
        errors.append(str(ex))
    records.append((r["day"],r["level"],r["topic_id"],r["topic"],path.relative_to(ROOT).as_posix(),page.relative_to(ROOT).as_posix(),"FAIL" if errors else "PASS"," | ".join(errors)))
report = ROOT/"BATCH_REPORTS/lesson_inventory.csv"
with report.open("w",encoding="utf-8-sig",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["day","level","topic_id","topic","markdown","html","structural_check","error"])
    writer.writerows(records)
failed=sum(r[-2]=="FAIL" for r in records)
print(f"Checked {len(records)} lessons. Distinct titles: {len(titles)}. Failures: {failed}. Report: {report.name}")
raise SystemExit(bool(failed))
