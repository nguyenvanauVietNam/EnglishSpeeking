"""Publish the 1,080 editable day manuscripts as an offline course and standalone pages."""
import csv
import hashlib
import json
import re
from functools import lru_cache
from html import escape
from pathlib import Path
from build_vocabulary import authored_words, build_vocabulary, course_tables, render_c2, speaking_goals

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "10_HTML_SITE"
BOOK = ROOT / "LESSONS"
LEVELS = {"PRE_A1":"Những lời đầu tiên", "A1":"Giao tiếp hằng ngày", "A2":"Tình huống thực tế", "B1":"Kể chuyện và giải thích", "B2":"Thảo luận và lập luận", "C1":"Trình bày chuyên sâu"}
REQUIRED = ["Mục tiêu đo được","Khởi động","Từ và cụm từ","Cấu trúc và ngữ pháp","Phát âm","Hội thoại Anh–Việt","Shadowing theo cụm","Luyện phản xạ","Role-play A và B","Thử thách nói độc lập","Ghi âm và tự sửa","Lịch 60 phút","Lịch 120 phút","Ôn cách quãng","Tự đánh giá","Lời nhắc cho đối tác hội thoại","Checklist hoàn thành"]
HEADINGS = [
    "Four skills", "Warm-up", "Vocabulary", "Grammar", "Pronunciation",
    "Dialogue · Hội thoại Anh–Việt", "Shadowing", "Quick responses", "Role-play",
    "Speaking challenge", "Record and revise", "60-minute plan", "120-minute plan",
    "Spaced review", "Self-assessment", "Conversation partner", "Completion checklist",
]
SCENES = {
    "classroom": (0, "Các bạn thỏ trong lớp học"),
    "family": (1, "Gia đình gấu mèo trong phòng khách"),
    "library": (2, "Bạn cú đọc sách trong thư viện"),
    "office": (3, "Bạn cáo làm việc với máy tính"),
    "map": (4, "Bản đồ khu phố và la bàn"),
    "meal": (5, "Gia đình cáo dùng bữa"),
    "cafe": (6, "Bạn thỏ pha cà phê tại quầy"),
    "grocery": (7, "Quầy rau củ ở cửa hàng"),
    "clothing": (8, "Áo và khăn trong cửa hàng quần áo"),
    "train": (9, "Bạn cáo chờ tàu ở nhà ga"),
    "clinic": (10, "Bạn thỏ làm bác sĩ tại phòng khám"),
    "hotel": (11, "Các bạn gấu mèo ở quầy khách sạn"),
    "desk": (11, "Các bạn gấu mèo ở quầy lễ tân"),
    "meeting": (12, "Các bạn thú họp quanh bàn"),
    "presentation": (13, "Bạn cú thuyết trình trước lớp"),
    "seminar": (13, "Bạn cú trình bày tại buổi hội thảo"),
    "debate": (14, "Các bạn thú trao đổi ý kiến"),
    "environment": (15, "Công viên và thùng rác tái chế"),
}
LEVEL_SCENES = {
    "PRE_A1": ["classroom","classroom","classroom","classroom","family","classroom","family","meal","family","classroom"],
    "A1": ["classroom","family","library","office","family","library","map","meal","cafe","grocery","clothing","map","family","train","map","classroom","clinic","library","map","library"],
    "A2": ["library","library","cafe","map","hotel","train","desk","clothing","clinic","clinic","office","cafe","library","grocery","map","map","library","cafe","office","desk"],
    "B1": ["office","office","meeting","office","meeting","meeting","office","meeting","meeting","office","meeting","debate","debate","presentation","office","office","meeting","office","classroom","office","classroom","environment","grocery","library","debate"],
    "B2": ["office","meeting","office","office","office","office","office","meeting","meeting","meeting","desk","meeting","presentation","meeting","meeting","office","office","office","seminar","environment","debate","library","debate","debate","presentation"],
    "C1": ["meeting","meeting","meeting","meeting","seminar","debate","seminar","seminar","debate","office","seminar","office","office","office","meeting","presentation","meeting","presentation","debate","seminar"],
}

def read_source(path):
    source = path.read_text(encoding="utf8")
    front, body = source.removeprefix("---\n").split("\n---\n",1)
    meta = {}
    for line in front.splitlines():
        key, value = line.split(": ",1)
        meta[key] = json.loads(value)
    title, *parts = re.split(r"^## (?!#)",body.strip(), flags=re.M)
    sections = [part.rstrip().split("\n",1) for part in parts]
    if [p[0] for p in sections] != REQUIRED:
        raise ValueError(f"{path}: thiếu hoặc sai thứ tự mục")
    return meta, title.strip().removeprefix("# "), sections

def block(raw):
    lines = raw.strip().splitlines()
    if not lines:
        return ""
    if lines[0].startswith("|"):
        rows = [[escape(cell.strip()) for cell in ln.strip("|").split("|")] for ln in lines]
        focus, review = [], []
        for term, ipa, meaning, example, purpose in rows[2:]:
            card = (f'<div class="word"><strong lang="en">{term}</strong> <small>{ipa}</small>'
                    f'<p lang="en">{example}</p><small lang="vi">{meaning}</small></div>')
            (focus if purpose == "Trọng tâm" else review).append(card)
        return "".join(focus) + '<details><summary>Review words</summary>' + "".join(review) + "</details>"
    if lines[0].startswith("- [ ] "):
        return '<ul class="checks">'+"".join(f'<li><label><input type="checkbox" data-check="{i}">{escape(s[6:])}</label></li>' for i,s in enumerate(lines))+"</ul>"
    ordered = bool(re.match(r"^\d+\. ",lines[0]))
    if ordered or lines[0].startswith("- "):
        tag = "ol" if ordered else "ul"
        values = [re.sub(r"^(?:\d+\.|-) ", "", s) for s in lines]
        return f"<{tag}>"+"".join(f"<li>{escape(s)}</li>" for s in values)+f"</{tag}>"
    if raw.startswith("### "):
        return "<h3>"+escape(raw[4:])+"</h3>"
    return "<p>"+escape(raw.strip())+"</p>"

def dialogue_parts(body):
    turns, practice = body.strip().split("\n\n", 1)
    result = []
    for line in turns.splitlines():
        role, sentence = line.removeprefix("- ").split(": ", 1)
        english, vietnamese = sentence.split(" — ", 1)
        result.append((role, english, vietnamese))
    return result, practice

def audio_name(turns):
    key = "\n".join(english for _, english, _ in turns)
    return hashlib.sha256(key.encode("utf8")).hexdigest()[:16] + ".mp3"

def practice_cards(body):
    groups = re.split(r"^### ", body.strip(), flags=re.M)[1:]
    listening, reading, support = [g.split("\n\n", 1)[1].strip() for g in groups]
    listen_tasks, listen_answer = listening.split("\n\n> ", 1)
    read_tasks, write_sample = reading.split("\n\n> ", 1)
    return (
        '<div class="skill-grid"><div class="skill-card"><h3 lang="en">Listen &amp; Speak</h3>'
        f'<div lang="en">{blocks(listen_tasks)}<details><summary>Check what you heard</summary>'
        f'<p>{escape(listen_answer)}</p></details></div></div>'
        '<div class="skill-card"><h3 lang="en">Read &amp; Write</h3>'
        f'<div lang="en">{blocks(read_tasks)}'
        '<label>Your draft<textarea data-draft rows="4" placeholder="Write your response here…"></textarea></label>'
        '<button class="save-draft" type="button" hidden>Save to notebook</button>'
        f'<details><summary>See a model opening</summary><p>{escape(write_sample)}</p></details></div></div></div>'
        f'<details><summary>Hướng dẫn tiếng Việt</summary>{blocks(support)}</details>'
    )


@lru_cache(maxsize=1)
def a1_vocabulary():
    source = (BOOK / "A1/VOCABULARY_SPRINT.md").read_text(encoding="utf8")
    parts = re.split(r"^## (A1-\d{2})\s*$", source, flags=re.M)
    bank = {}
    for topic, content in zip(parts[1::2], parts[2::2], strict=True):
        rows = [tuple(cell.strip() for cell in row.strip("|").split("|"))
                for row in content.splitlines() if row.startswith("|")][2:]
        if (len(rows) != 12 or len({row[0].casefold() for row in rows}) != 12
                or any(len(row) != 3 or not all(row) or len(row[2]) > 300 for row in rows)):
            raise ValueError(f"{topic}: cần 12 cụm khác nhau có nghĩa và câu mẫu")
        bank[topic] = rows
    if set(bank) != {f"A1-{index:02d}" for index in range(1, 21)}:
        raise ValueError("Cần đủ bộ từ vựng cho 20 chủ đề A1")
    return bank


def render_a1_vocabulary(topic, ident):
    rows = a1_vocabulary()[topic]
    start = ((int(ident.removeprefix("DAY_")) - 91) % 3) * 4

    def cards(items):
        result = []
        for term, meaning, example in items:
            phrase, gloss, sentence = escape(term), escape(meaning), escape(example)
            result.append(
                f'<li><strong lang="en">{phrase}</strong><p>{gloss}</p><p lang="en">{sentence}</p>'
                f'<button type="button" data-practice-sentence="{sentence}" data-practice-meaning="{gloss}" '
                f'aria-label="Luyện câu {sentence}">Luyện câu này</button></li>'
            )
        return '<ul class="vocabulary-sprint-cards">' + "".join(result) + "</ul>"

    return (
        '<div class="vocabulary-sprint"><h3>Từ vựng A1 cấp tốc</h3>'
        '<p>Đọc bốn câu hôm nay, rồi đổi một chi tiết trong mỗi câu để nói về bạn.</p>'
        + cards(rows[start:start + 4])
        + '<details><summary>Thêm 8 cụm của chủ đề</summary>'
        + cards(rows[:start] + rows[start + 4:]) + '</details></div>'
    )


def render_topic_words(topic, ident):
    rows = authored_words()[topic]
    start = ((int(ident.removeprefix("DAY_")) - 1) % 3) * 4

    def items(pairs):
        return '<dl class="topic-word-list">' + "".join(
            f'<div><dt lang="en">{escape(term)}</dt><dd>{escape(meaning)}</dd></div>'
            for term, meaning in pairs
        ) + "</dl>"

    return (
        '<div class="vocabulary-sprint" data-topic-vocabulary><h3>Cụm nói theo chủ đề</h3>'
        '<p>Chọn một cụm để dùng khi trả lời mục tiêu nói của bài.</p>'
        + items(rows[start:start + 4])
        + '<details><summary>Thêm 8 từ và cụm của chủ đề</summary>'
        + items(rows[:start] + rows[start + 4:]) + '</details></div>'
    )


def render_section(name, body, topic, ident, asset_prefix=""):
    attr = ""
    heading = HEADINGS[REQUIRED.index(name)]
    if name.startswith("Lịch "):
        attr = f' data-plan="{int(name.split()[1])}"'
    if name == "Mục tiêu đo được":
        text = practice_cards(body)
    elif name == "Từ và cụm từ":
        topic_words = render_a1_vocabulary(topic, ident) if topic.startswith("A1-") else render_topic_words(topic, ident)
        text = topic_words + blocks(body)
    elif name == "Cấu trúc và ngữ pháp":
        english, support = body.split("### Vietnamese help", 1)
        text = f'<div lang="en">{blocks(english)}</div><details><summary>Giải thích tiếng Việt</summary>{blocks(support)}</details>'
    elif name == "Luyện phản xạ":
        cues,answers = body.split("### Gợi ý đối chiếu")
        intro, items = cues.strip().split("\n\n")
        def unpack(s):
            return [re.sub(r"^\d+\. ","",v) for v in s.strip().splitlines()]
        pairs = list(zip(unpack(items),unpack(answers),strict=True))
        if len(pairs)!=8:
            raise ValueError("Mỗi buổi cần tám bài phản xạ")
        text = block(intro)+'<ol class="drills">'+ "".join(f'<li>{escape(q)}<details><summary>Gợi ý</summary><p>{escape(a)}</p></details></li>' for q,a in pairs)+"</ol>"
    elif name == "Thử thách nói độc lập":
        cue, clue = body.split("### Câu mẫu cho tình huống")
        text = blocks(cue)+"<details><summary>Xem câu mẫu cho tình huống</summary>"+blocks(clue)+"</details>"
    elif name == "Hội thoại Anh–Việt":
        attr = ' class="dialogue-section"'
        level, number = topic.split("-")
        scene = LEVEL_SCENES[level][int(number)-1]
        turns, practice = dialogue_parts(body)
        audio = asset_prefix + f"10_HTML_SITE/audio/by_day/{ident}.mp3"
        tile, description = SCENES[scene]
        dialogue = "".join(
            f'<div class="turn"><b>{escape(role)}</b><p lang="en">{escape(en)}</p><p class="translation" lang="vi">{escape(vi)}</p></div>'
            for role, en, vi in turns
        )
        text = (
            '<div class="listening-player"><div class="listen-actions">'
            '<button type="button" class="primary" data-play-audio>▶ Nghe hội thoại</button>'
            f'<a href="{audio}">Mở MP3</a></div>'
            f'<audio controls preload="none" src="{audio}" aria-label="Nghe hội thoại tiếng Anh"></audio>'
            '<p class="audio-status" role="status" hidden></p></div>'
            '<div class="dialogue-layout"><div class="dialogue-main"><div class="audio-tools">'
            '<button type="button" data-transcript lang="en">Hide transcript</button>'
            '<button type="button" data-translation lang="en">Hide Vietnamese</button></div>'
            f'<div class="dialog">{dialogue}</div><div class="listen-tip" lang="en">{blocks(practice)}</div></div>'
            f'<div class="scene cartoon-scene" data-tile="{tile}" role="img" '
            f'aria-label="{escape(description)}"></div></div>'
        )
    else:
        text = blocks(body)
    return f'<section{attr}><h2 lang="en">{escape(heading)}</h2>{text}</section>'

def blocks(text):
    return "".join(block(p) for p in text.strip().split("\n\n"))

def render_article(head, sections, topic, ident, asset_prefix=""):
    rendered = [render_section(*section, topic, ident, asset_prefix) for section in sections]
    goal = (
        '<div class="lesson-goal"><div><strong>Mục tiêu nói của chủ đề</strong>'
        f'<p lang="en">{escape(speaking_goals()[topic])}</p></div>'
        f'<a href="{asset_prefix + "index.html" if asset_prefix else ""}#words-{topic}">Lưu từ vựng chủ đề →</a></div>'
    )
    speaking = (
        '<section class="speaking-lab" data-speaking>'
        '<div class="speech-header"><div><h2>Luyện nói</h2>'
        '<p>Chọn một câu trong hội thoại, nghe mẫu rồi đọc lại.</p></div>'
        f'<img src="{asset_prefix}10_HTML_SITE/scenes/cartoon-speaking.png" '
        'alt="Bạn gấu mèo đeo tai nghe và luyện nói trước micro" width="1536" height="1024" loading="lazy">'
        '</div></section>'
    )
    extension = (
        f'<p class="lesson-goal"><a href="{asset_prefix + "index.html" if asset_prefix else ""}#c2">'
        'Tiếp tục với các tình huống luyện nói C2 →</a></p>' if ident == "DAY_1080" else ""
    )
    return (
        head + goal + rendered[5] + speaking
        + '<div class="reference-grid">' + rendered[3] + rendered[2] + "</div>"
        + rendered[0] + '<details class="more-practice"><summary lang="en">More practice &amp; study plan</summary>'
        + "".join(rendered[i] for i in range(len(rendered)) if i not in {0, 2, 3, 5, 16})
        + "</details>" + rendered[16] + extension
    )

def main():
    with (ROOT/"01_ROADMAP/DAILY_INDEX_1080.csv").open(encoding="utf-8-sig",newline="") as f:
        days=list(csv.DictReader(f))
    if len(days)!=1080:
        raise ValueError("Lộ trình cần 1.080 ngày")
    topics = course_tables(days)
    cards, links, payload, by_level, audio_index = [], [], [], {}, []
    manuscripts = []
    for n,d in enumerate(days,1):
        lv, ident, topic = d["level"], d["day"], d["topic_id"]
        path=BOOK/lv/(ident+".md")
        meta, title, sections = read_source(path)
        if (meta["day"],meta["id"],meta["level"],meta["topic_id"],meta["focus"]) != (n,ident,lv,topic,d["focus"]):
            raise ValueError(f"Metadata không khớp CSV: {path}")
        by_level.setdefault(lv,[]).append(n)
        manuscripts.append((topic, n, dict(sections)["Từ và cụm từ"]))
        head=f'<p class="eyebrow">{lv.replace("_","-")}　/　NGÀY {n:04}</p><h1>{escape(title)}</h1><p class="lead">{escape(d["topic"])} · {escape(meta["focus"])}</p>'
        article = render_article(head, sections, topic, ident)
        audio_index.append((ident, lv, title, f"by_day/{ident}.mp3"))
        rel=path.relative_to(ROOT).with_suffix(".html").as_posix()
        review_days = [n-gap for gap in (1,3,7,14,30) if n>gap]
        review = " · ".join(f'<a href="#day-{j}">Ngày {j:04}</a>' for j in review_days)
        review = f'<p>Bài đến mốc ôn theo lộ trình · {review}</p>' if review else ""
        extra=f'{review}<p><a href="{rel}">Mở bản HTML riêng</a> · <a href="{path.relative_to(ROOT).as_posix()}">Giáo án Markdown</a></p>'
        # Escaped manuscript text is inert. Parse only the article selected by the learner.
        payload.append(f'<script type="text/plain" id="day-{n}" data-level="{lv}">{article}{extra}</script>')
        links.append(f'<a class="daylink" href="#day-{n}" data-level="{lv}" data-topic="{topic}"><span>{n:04}</span><strong>{escape(title)}</strong><small>{escape(d["topic"])}</small></a>')
        nav=[f'<a href="../../index.html#day-{n}">Học bài này trong phòng học</a>', f'<a href="{ident}.md">Giáo án Markdown</a>']
        for j,label in [(n-1,"← Bài trước"),(n+1,"Bài sau →")]:
            if 1<=j<=len(days):
                r=days[j-1]
                nav.append(f'<a href="../{r["level"]}/{r["day"]}.html">{label}</a>')
        standalone = render_article(head, sections, topic, ident, "../../")
        page=f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{ident} · {escape(title)} | Hiwamari</title><link rel="stylesheet" href="../../10_HTML_SITE/academy.css"><script src="../../10_HTML_SITE/lesson.js" defer></script><script src="../../10_HTML_SITE/speaking.js" defer></script></head><body><header><div class="bar"><a class="brand" href="../../index.html"><i aria-hidden="true"></i>Hiwamari</a><a href="../../index.html#library">Thư viện</a></div></header><main class="single"><nav>{" ".join(nav)}</nav><article>{standalone}</article><nav>{" ".join(nav)}</nav></main></body></html>'
        path.with_suffix(".html").write_text(page,encoding="utf8")
    for lv,ns in by_level.items():
        cards.append(f'<a class="level" href="#level-{lv}"><span>{lv.replace("_","-")}</span><strong>{LEVELS[lv]}</strong><small>Ngày {ns[0]}–{ns[-1]}　 →</small></a>')
    layout=(ASSETS/"layout.html.in").read_text(encoding="utf8")
    vocab = build_vocabulary(topics, manuscripts, a1_vocabulary())
    vocabulary_json = json.dumps(vocab, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    for token,val in {"LEVELS":"".join(cards),"DAYS":"".join(links),"LESSONS":"\n".join(payload),"OPTIONS":"".join(f'<option value="{lv}">{lv.replace("_","-")}</option>' for lv in by_level), "VOCABULARY": vocabulary_json, "C2": render_c2(), "VOCAB_COUNT": f'{len(vocab["entries"]):,}'.replace(",", ".")}.items():
        layout=layout.replace("{{"+token+"}}",val)
    (ROOT/"index.html").write_text(layout,encoding="utf8")
    with (ASSETS/"audio"/"audio_index.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["day", "level", "lesson", "mp3"])
        writer.writerows(audio_index)
    print(f"{len(days)} Markdown -> {len(payload)} HTML + index.html")
    print(f"{len(topics)} reviewed topics, {len(vocab['entries'])} unique vocabulary entries")

if __name__ == "__main__":
    main()
