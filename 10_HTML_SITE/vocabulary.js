"use strict";

window.hiwamariVocabulary = (() => {
  const data = JSON.parse(document.getElementById("vocabulary-data").textContent);
  const number = new Intl.NumberFormat("vi-VN");
  const goals = [1500, 2000, 2500, 3000];
  const idFor = term => term.normalize("NFKC").toLowerCase().replace(/[’‘]/g, "'")
    .trim().replace(/[.!?…]+$/u, "").trim().replace(/\s+/g, " ");
  const get = id => document.getElementById(id);
  const element = (tag, text, css) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (css) node.className = css;
    return node;
  };
  const link = (url, text) => Object.assign(element("a", text), {href: url});

  function validate(saved, target) {
    const words = Object.create(null);
    if (!saved || typeof saved !== "object" || Array.isArray(saved)) throw Error();
    for (const [id, record] of Object.entries(saved)) {
      if (!id || !record || typeof record.used !== "boolean" || typeof record.note !== "string" || record.note.length > 1800) throw Error();
      const item = {used: record.used, note: record.note};
      if (Object.hasOwn(record, "term")) {
        if (typeof record.term !== "string" || record.term.length > 100 || idFor(record.term) !== id ||
            typeof record.meaning !== "string" || !record.meaning.trim() || record.meaning.length > 200) throw Error();
        item.term = record.term;
        item.meaning = record.meaning;
      }
      words[id] = item;
    }
    return {words, target: goals.includes(target) ? target : 1500};
  }

  function mount({state, save, status, fold}) {
    const wordsView = get("word-list"), topicView = get("topic-list");
    const wordLevel = get("word-level"), topicSelect = get("word-topic"), target = get("word-target");
    const topicRows = Object.entries(data.topics);
    const catalogue = Object.entries(data.entries);
    let limit = 24;

    function renderTopics() {
      const query = fold(get("topic-search").value.trim());
      const level = get("topic-level").value;
      const rows = topicRows.filter(([id, row]) =>
        (!level || row.level === level) && fold(`${id} ${row.name} ${row.prompt}`).includes(query));
      get("topic-status").textContent = rows.length ? `${rows.length} / ${topicRows.length} chủ đề` : "Chưa tìm thấy chủ đề.";
      topicView.replaceChildren(...rows.map(([id, info]) => {
        const card = element("section", "", "course-card");
        const label = `${info.level.replace("_", "-")} · Ngày ${info.first}–${info.last}`;
        const prompt = element("p", info.prompt);
        prompt.lang = "en";
        const actions = element("div", "", "course-card-actions");
        actions.append(link("#day-" + info.first, "Bài đầu →"), link("#words-" + id, `Từ vựng (${info.count}) →`));
        card.append(element("p", label, "course-label"), element("h2", info.name), prompt, actions);
        return card;
      }));
    }

    function populateTopics(selected = "") {
      const options = topicRows.filter(([, row]) => !wordLevel.value || row.level === wordLevel.value)
        .map(([id, row]) => new Option(row.name, id));
      topicSelect.replaceChildren(new Option("Tất cả chủ đề", ""), ...options);
      topicSelect.value = options.some(option => option.value === selected) ? selected : "";
    }

    function progress() {
      const {words, wordTarget} = state();
      const count = Object.values(words).filter(word => word.used).length;
      get("word-progress").textContent = `${number.format(count)} / ${number.format(wordTarget)}`;
      const meter = get("word-meter");
      meter.max = wordTarget;
      meter.value = count;
      target.value = String(wordTarget);
    }

    function wordCard(id, term, sense, topic) {
      const card = element("article", "", "course-card word-card");
      const title = element("h2", term);
      title.lang = "en";
      card.append(element("p", data.topics[topic]?.name || "Mục của bạn", "course-label"),
        title, element("p", sense.meaning, "word-meaning"));
      if (sense.example) {
        const example = element("p", sense.example, "word-example");
        example.lang = "en";
        card.append(example);
      }
      const actions = element("div", "", "course-card-actions");
      const saveWord = Object.assign(element("button", "Lưu từ"), {type: "button"});
      const used = Object.assign(document.createElement("input"), {type: "checkbox"});
      const toggle = element("label", "", "word-used");
      toggle.append(used, " Dùng được khi nói");
      actions.append(saveWord, toggle);
      if (sense.day) actions.append(link("#day-" + sense.day, "Bài chủ đề →"));
      const details = document.createElement("details");
      details.append(element("summary", "Ghi chú hoặc tự đặt câu"));
      const note = Object.assign(document.createElement("textarea"), {rows: 2, maxLength: 1800, placeholder: "Viết câu của bạn…"});
      note.setAttribute("aria-label", "Ghi chú cho " + term);
      const saveNote = Object.assign(element("button", "Lưu ghi chú"), {type: "button"});
      details.append(note, saveNote);
      card.append(actions, details);

      function current() { return state().words[id]; }
      function refresh() {
        const saved = current();
        saveWord.disabled = Boolean(saved);
        saveWord.textContent = saved ? "Đã lưu" : "Lưu từ";
        used.checked = Boolean(saved?.used);
      }
      function write(changes, message) {
        state().words[id] = {...(current() || {used: false, note: ""}), ...changes};
        if (save()) status(message);
        progress();
        refresh();
      }
      note.value = current()?.note || "";
      saveWord.onclick = () => write({}, "Đã lưu từ vào Sổ tay.");
      used.onchange = () => {
        write({used: used.checked}, used.checked ? "Đã cập nhật tiến độ." : "Đã bỏ đánh dấu dùng được.");
        if (get("word-state").value === "known" && !used.checked) renderWords();
      };
      saveNote.onclick = () => write({note: note.value.trim()}, "Đã lưu ghi chú từ vựng.");
      refresh();
      return card;
    }

    function renderWords() {
      const query = fold(get("word-search").value.trim());
      const level = wordLevel.value, selected = topicSelect.value, filter = get("word-state").value;
      const saved = state().words;
      const filtered = [];
      const push = (id, term, sense, topic) => {
        if (!query || fold(term + " " + sense.meaning).includes(query)) filtered.push([id, term, sense, topic]);
      };
      for (const [id, entry] of catalogue) {
        if ((filter === "saved" && !saved[id]) || (filter === "known" && !saved[id]?.used)) continue;
        for (const [topic, sense] of Object.entries(entry.senses)) {
          if ((selected && topic !== selected) || (level && data.topics[topic].level !== level)) continue;
          const before = filtered.length;
          push(id, entry.term, sense, topic);
          if (filtered.length > before) break;
        }
      }
      if (!level && !selected) {
        for (const [id, entry] of Object.entries(saved)) {
          if (entry.term && !Object.hasOwn(data.entries, id) && (filter !== "known" || entry.used)) push(id, entry.term, entry);
        }
      }
      get("word-status").textContent = filtered.length
        ? `Đang hiện ${number.format(Math.min(limit, filtered.length))} / ${number.format(filtered.length)} mục`
        : "Chưa có từ hoặc cụm từ phù hợp.";
      wordsView.replaceChildren(...filtered.slice(0, limit).map(row => wordCard(...row)));
      get("word-more").hidden = filtered.length <= limit;
      progress();
    }

    const resetWords = () => { limit = 24; renderWords(); };
    get("topic-search").oninput = renderTopics;
    get("topic-level").onchange = renderTopics;
    get("word-search").oninput = resetWords;
    get("word-state").onchange = topicSelect.onchange = resetWords;
    wordLevel.onchange = () => { populateTopics(); resetWords(); };
    get("word-more").onclick = () => { limit += 24; renderWords(); };
    target.onchange = () => { state().wordTarget = Number(target.value); save(); progress(); };
    get("word-add").onsubmit = event => {
      event.preventDefault();
      const form = event.currentTarget;
      const inputs = new FormData(form);
      const term = inputs.get("term").trim(), meaning = inputs.get("meaning").trim(), id = idFor(term);
      if (!/[a-z]/i.test(id) || !meaning) { status("Nhập từ tiếng Anh và nghĩa tiếng Việt."); return; }
      const saved = state().words;
      if (!saved[id]) {
        saved[id] = Object.hasOwn(data.entries, id) ? {used: false, note: ""} : {used: false, note: "", term, meaning};
        if (save()) status("Đã thêm mục vào Sổ tay.");
      } else status("Mục này đã có trong Sổ tay.");
      form.reset();
      wordLevel.value = "";
      populateTopics();
      get("word-state").value = "saved";
      get("word-search").value = Object.hasOwn(data.entries, id) ? data.entries[id].term : term;
      resetWords();
    };

    populateTopics();
    return {
      renderTopics,
      openVocabulary(topic) {
        if (topic && Object.hasOwn(data.topics, topic)) {
          wordLevel.value = data.topics[topic].level;
          populateTopics(topic);
          get("word-search").value = "";
          get("word-state").value = "";
        }
        resetWords();
      },
      exportLines() {
        return Object.entries(state().words).map(([id, entry]) => {
          const term = entry.term || (Object.hasOwn(data.entries, id) ? data.entries[id].term : id);
          return `- ${term}${entry.meaning ? " — " + entry.meaning : ""}${entry.used ? " · Dùng được" : ""}${entry.note ? "\n\n  " + entry.note.replaceAll("\n", "\n  ") : ""}`;
        });
      },
    };
  }

  return {validate, mount};
})();
