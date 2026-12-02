"""Index the editable course vocabulary and topic speaking goals."""

import csv
import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ROOT / "03_TOPICS"


def read_tsv(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def vocabulary_id(term):
    return " ".join(unicodedata.normalize("NFKC", term).lower()
                    .replace("’", "'").replace("‘", "'").strip().rstrip(".!?…").split())


@lru_cache(maxsize=1)
def speaking_goals():
    metadata = {}
    for row in read_tsv(TOPICS / "speaking_goals.tsv"):
        if not row["prompt"] or row["topic"] in metadata:
            raise ValueError(f"Invalid speaking goal: {row['topic']}")
        metadata[row["topic"]] = row["prompt"]
    return metadata


def course_tables(days):
    by_topic = defaultdict(list)
    for day in days:
        by_topic[day["topic_id"]].append(day)
    metadata = speaking_goals()
    if set(by_topic) != set(metadata):
        raise ValueError("Every topic needs a speaking goal")

    catalogue = {}
    for filename in ("TOPICS_120.md", "TOPIC_OUTPUT_MATRIX.md"):
        actual = {}
        for line in (TOPICS / filename).read_text(encoding="utf8").splitlines():
            match = re.match(r"^\| ([A-Z0-9_]+-\d+) \| (\S+) \| (.*?) \| (\d+)–(\d+)", line)
            if match:
                ident, level, name, first, last = match.groups()
                actual[ident] = (level, name, int(first), int(last))
        if catalogue and actual != catalogue:
            raise ValueError(f"Topic names or date ranges differ in {filename}")
        catalogue = actual
    if len(catalogue) != 120 or set(catalogue) != set(by_topic):
        raise ValueError("The topic catalogue and lesson index must contain the same 120 topics")

    result = {}
    for ident, lesson_list in by_topic.items():
        first = int(lesson_list[0]["day"].removeprefix("DAY_"))
        last = int(lesson_list[-1]["day"].removeprefix("DAY_"))
        level, name = lesson_list[0]["level"], lesson_list[0]["topic"]
        if (catalogue.get(ident) != (level, name, first, last)
                or len(lesson_list) != last - first + 1
                or any((day["level"], day["topic"]) != (level, name) for day in lesson_list)):
            raise ValueError(f"Invalid course metadata or lesson range for {ident}")
        result[ident] = {"level": level, "name": name, "first": first, "last": last,
                         "prompt": metadata[ident]}
    return result


def manuscript_words(body):
    rows = [line for line in body.splitlines() if line.startswith("|")]
    for line in rows[2:]:
        term, _, meaning, example, _ = (value.strip() for value in line.strip("|").split("|"))
        yield term, meaning, example


@lru_cache(maxsize=1)
def authored_words():
    rows = defaultdict(list)
    for row in read_tsv(TOPICS / "active_vocabulary.tsv"):
        rows[row["topic"]].append((row["term"], row["meaning"]))
    return dict(rows)


def build_vocabulary(topics, manuscripts, a1_bank):
    entries = {}
    counts = defaultdict(set)

    def add(topic, term, meaning, example, day):
        key = vocabulary_id(term)
        if not key or not meaning:
            raise ValueError(f"Incomplete vocabulary entry in {topic}: {term}")
        counts[topic].add(key)
        item = entries.setdefault(key, {"term": term, "senses": {}})
        senses = item["senses"]
        candidate = {"meaning": meaning, "example": example, "day": day}
        if topic not in senses or (example and not senses[topic]["example"] and meaning == senses[topic]["meaning"]):
            senses[topic] = candidate

    authored = defaultdict(set)
    for topic, rows in authored_words().items():
        for term, meaning in rows:
            ident = vocabulary_id(term)
            if topic not in topics or topic in a1_bank or ident in authored[topic]:
                raise ValueError(f"Duplicate or invalid authored vocabulary: {topic} {term}")
            authored[topic].add(ident)
            add(topic, term, meaning, "", topics[topic]["first"])
    if set(authored) | set(a1_bank) != set(topics) or any(len(group) != 12 for group in authored.values()):
        raise ValueError("All topics need 12 authored vocabulary items")

    for topic, rows in a1_bank.items():
        for term, meaning, example in rows:
            add(topic, term, meaning, example, topics[topic]["first"])
    for topic, day, body in manuscripts:
        for term, meaning, example in manuscript_words(body):
            add(topic, term, meaning, example, day)
    if len(entries) < 1500:
        raise ValueError(f"Only {len(entries)} unique words and phrases")
    for ident, info in topics.items():
        info["count"] = len(counts[ident])
    return {"topics": topics, "entries": entries}


def render_c2():
    items = read_tsv(ROOT / "05_ASSESSMENT/c2_speaking.tsv")
    if len(items) != 8 or any(not all(item.values()) for item in items):
        raise ValueError("Incomplete C2 practice")
    cards = []
    for item in items:
        title, skill, task, challenge, check = (escape(item[key]) for key in ("title", "skill", "task", "challenge", "check"))
        cards.append(
            f'<section class="course-card"><p class="course-label">{skill}</p><h2>{title}</h2>'
            f'<p lang="en">{task}</p><details><summary>Câu hỏi bất ngờ</summary><p lang="en">{challenge}</p>'
            f'</details><p class="c2-check"><strong>Tự kiểm tra</strong> {check}</p></section>'
        )
    return "".join(cards)
