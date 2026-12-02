"use strict";
const $ = id => document.getElementById(id);
const links = Array.from(document.querySelectorAll(".daylink"));
const total = links.length;
const categories = Array.from($("category").options, o => o.value);
const key = "hiwamari.english.v1";
const empty = () => ({version: 1, learner: "", minutes: 60, last: 1, lastNoted: null, lessons: {}, wordTarget: 1500, words: Object.create(null)});
const validDay = n => Number.isInteger(n) && n >= 1 && n <= total;
const cleanName = name => name.trim().replace(/\s+/g, " ");
let state = empty(), day = 0, limit = 32, timer, savedLearner = false;
function validate(data) {
  if (!data || data.version !== 1 || !validDay(data.last) || ![60,120].includes(data.minutes) ||
      !data.lessons || typeof data.lessons !== "object" || Array.isArray(data.lessons)) throw Error();
  const clean = empty();
  if (data.learner !== undefined) {
    if (typeof data.learner !== "string" || data.learner.length > 80) throw Error();
    clean.learner = cleanName(data.learner);
  }
  clean.minutes = data.minutes;
  clean.last = data.last;
  if (validDay(data.lastNoted)) clean.lastNoted = data.lastNoted;
  const vocabulary = hiwamariVocabulary.validate(data.words ?? {}, data.wordTarget);
  clean.words = vocabulary.words;
  clean.wordTarget = vocabulary.target;
  for (const [id, record] of Object.entries(data.lessons)) {
    if (!validDay(Number(id)) || String(Number(id)) !== id || !record || typeof record.done !== "boolean" ||
        !record.notes || typeof record.notes !== "object" || Array.isArray(record.notes)) throw Error();
    const notes = {};
    for (const [category, value] of Object.entries(record.notes)) {
      if (!categories.includes(category) || typeof value !== "string") throw Error();
      notes[category] = value;
    }
    const checks = record.checks ?? [];
    if (!Array.isArray(checks) || checks.some(v=>!Number.isInteger(v) || v<0 || v>2)) throw Error();
    const skillChecks = record.skillChecks ?? [];
    if (!Array.isArray(skillChecks) || skillChecks.some(v=>!Number.isInteger(v) || v<0 || v>2)) throw Error();
    clean.lessons[id] = {done: record.done, notes, checks: [...new Set(checks)], skillChecks: [...new Set(skillChecks)]};
    if (categories.includes(record.noteCategory)) clean.lessons[id].noteCategory = record.noteCategory;
  }
  return clean;
}
function status(message) {
  clearTimeout(timer);
  $("status").textContent = message;
  timer = setTimeout(() => $("status").textContent = "", 5500);
}
try {
  const saved = localStorage.getItem(key);
  if (saved) state = validate(JSON.parse(saved));
  savedLearner = Boolean(saved && state.learner);
} catch { status("Chưa đọc được dữ liệu đã lưu. Bạn có thể nhập bản sao trong Sổ tay."); }
function save(data = state) {
  try {
    if (savedLearner && localStorage.getItem(key) === null) {
      resetView();
      return false;
    }
    localStorage.setItem(key, JSON.stringify(data));
    savedLearner = Boolean(data.learner);
    return true;
  }
  catch { status("Trình duyệt chưa lưu được. Hãy xuất bản sao JSON trong Sổ tay trước khi đóng trang."); return false; }
}
const record = () => state.lessons[day] ||= {done: false, notes: {}, checks: [], skillChecks: []};
function updatePlan() {
  $("minutes").value = state.minutes;
  $("reader").querySelectorAll("[data-plan]").forEach(el => {
    el.hidden = Number(el.dataset.plan) !== state.minutes;
  });
}
function updateButton() {
  const done = !!state.lessons[day]?.done;
  $("complete").textContent = done ? "✓ Đã hoàn thành" : "Đánh dấu hoàn thành";
  $("complete").setAttribute("aria-pressed", done);
}
function notesFor(n) {
  return Object.entries(state.lessons[n]?.notes || {}).filter(([, value]) => value.trim());
}
function showNote() {
  $("note").value = state.lessons[day]?.notes[$("category").value] || "";
}
function showPreviousNote() {
  const earlier = Object.keys(state.lessons).map(Number).filter(n => n < day).reverse();
  const previous = [state.lastNoted, state.last, ...earlier].find(n => validDay(n) && n !== day && notesFor(n).length);
  $("previous-note").hidden = !previous;
  $("previous-note-content").replaceChildren();
  if (!previous) return;
  $("previous-note").open = true;
  $("previous-note-title").textContent = "Ghi chú ngày " + String(previous).padStart(4, "0");
  $("previous-note-link").href = "#day-" + previous;
  for (const [category, value] of notesFor(previous)) {
    const line = document.createElement("p");
    line.textContent = category + " — " + value;
    $("previous-note-content").append(line);
  }
}
function storeNote(category, value) {
  const current = record();
  current.notes[category] = value;
  current.noteCategory = category;
  if (value.trim()) state.lastNoted = day;
  if ($("category").value === category && $("note").value !== value) $("note").value = value;
  if (category === "Bài viết") {
    const draft = $("reader").querySelector("[data-draft]");
    if (draft.value !== value) draft.value = value;
  }
  return save();
}
function lesson(n) {
  day = n;
  const template = $("day-" + day);
  $("reader").innerHTML = template.textContent;
  window.hiwamariSpeaking($("reader").querySelector("[data-speaking]"));
  const draft = $("reader").querySelector("[data-draft]");
  draft.value = state.lessons[day]?.notes["Bài viết"] || "";
  const saveDraft = $("reader").querySelector(".save-draft");
  saveDraft.hidden = false;
  draft.oninput = () => storeNote("Bài viết", draft.value);
  saveDraft.onclick = () => {
    if (storeNote("Bài viết", draft.value)) status("Đã lưu bài viết vào Sổ tay.");
  };
  $("reader").querySelectorAll("[data-check]").forEach(box => {
    const index = Number(box.dataset.check);
    box.checked = state.lessons[day]?.skillChecks?.includes(index) || false;
    box.onchange = () => {
      const values = new Set(record().skillChecks);
      if (box.checked) values.add(index); else values.delete(index);
      record().skillChecks = [...values];
      save();
    };
  });
  const sections = Array.from($("reader").querySelectorAll("section h2"));
  const contents = document.createElement("details");
  contents.className = "contents";
  const summary = document.createElement("summary");
  summary.textContent = "Mục lục buổi học";
  contents.append(summary);
  for (const heading of sections) {
    const button = document.createElement("button");
    button.textContent = heading.textContent;
    button.onclick = () => {
      contents.open = false;
      const plan = heading.closest("[data-plan]");
      if (plan && plan.hidden) { state.minutes = Number(plan.dataset.plan); updatePlan(); save(); }
      const parent = heading.closest(".more-practice");
      if (parent) parent.open = true;
      heading.tabIndex = -1;
      heading.focus({preventScroll:true});
      heading.scrollIntoView({block:"start"});
    };
    contents.append(button);
  }
  $("reader").querySelector(".more-practice").before(contents);
  $("back").href = "#level-" + template.dataset.level;
  for (const [id, target] of [["prev", day-1], ["next", day+1]]) {
    $(id).hidden = !validDay(target);
    $(id).href = "#day-" + target;
  }
  $("lesson-learner").textContent = "Người học: " + state.learner;
  $("category").value = state.lessons[day]?.noteCategory || notesFor(day)[0]?.[0] || categories[0];
  showNote();
  showPreviousNote();
  updatePlan();
  updateButton();
  state.last = day;
  save();
}
const fold = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replaceAll("đ","d");
const vocabularyView = hiwamariVocabulary.mount({state: () => state, save, status, fold});
const titles = links.map(a => fold(a.textContent));
function filter() {
  const query = fold($("search").value.trim());
  const number = query.match(/^(?:ngay\s*|day[_ -]?)?0*(\d+)$/);
  let count = 0;
  links.forEach((link, i) => {
    const match = (!$("level").value || link.dataset.level === $("level").value) &&
      (number ? i+1 === Number(number[1]) : titles[i].includes(query));
    if (match) count++;
    link.hidden = !match || count > limit;
  });
  $("matches").textContent = count ? `Đang hiện ${Math.min(limit,count)} / ${count} bài` : "Không tìm thấy bài. Thử tên chủ đề hoặc số ngày khác.";
  $("more").hidden = count <= limit;
  $("showall").hidden = count <= limit;
}
function journal() {
  const entries = Object.entries(state.lessons).filter(([,r]) => r.done || r.checks?.length || r.skillChecks?.length || Object.values(r.notes).some(Boolean));
  $("stats").textContent = `${entries.filter(([,r])=>r.done).length} / ${total} bài đã hoàn thành.`;
  $("notebook-learner").textContent = "Ghi chú của " + state.learner;
  $("entries").replaceChildren();
  if (!entries.length) $("entries").textContent = "Ghi chú và các bài bạn đánh dấu hoàn thành sẽ xuất hiện ở đây.";
  for (const [id,r] of entries) {
    const section = document.createElement("div"), link = document.createElement("a");
    section.className = "entry";
    link.href = "#day-" + id;
    link.textContent = `Ngày ${id} · ${links[id-1].querySelector("strong").textContent}${r.done ? " ✓" : ""}`;
    section.append(link);
    for (const [c,v] of Object.entries(r.notes)) {
      if (!v) continue;
      const p = document.createElement("p");
      p.textContent = c + " — " + v;
      section.append(p);
    }
    $("entries").append(section);
  }
}
function resumeDay() {
  if (!state.lessons[state.last]?.done) return state.last;
  return links.findIndex((_, i) => i + 1 > state.last && !state.lessons[i + 1]?.done) + 1 ||
    links.findIndex((_, i) => !state.lessons[i + 1]?.done) + 1 || state.last;
}
function openSavedLesson() {
  if (!location.hash && state.learner && (state.last !== 1 || Object.hasOwn(state.lessons, 1))) {
    history.replaceState(null, "", "#day-" + resumeDay());
  }
}
function route() {
  const hash = location.hash.slice(1);
  const result = /^day-(\d+)$/.exec(hash);
  const selected = result && Number(result[1]);
  let page = "home";
  window.hiwamariSpeaking(null);
  $("reader").querySelector("audio")?.pause();
  day = 0;
  if (!state.learner) { page = "welcome"; }
  else if (validDay(selected)) { page = "lesson"; lesson(selected); }
  else if (hash === "library" || hash.startsWith("level-")) {
    page = "library";
    $("level").value = hash.startsWith("level-") ? hash.slice(6) : "";
    $("search").value = "";
    limit = 32;
    filter();
  } else if (hash === "topics") { page = hash; vocabularyView.renderTopics(); }
  else if (hash === "vocabulary" || hash.startsWith("words-")) {
    page = "vocabulary";
    vocabularyView.openVocabulary(hash.startsWith("words-") ? hash.slice(6) : "");
  } else if (hash === "c2") { page = hash; }
  else if (hash === "notebook") { page = hash; journal(); }
  else {
    const resume = document.querySelector(".resume");
    const next = resumeDay();
    resume.href = "#day-" + next;
    resume.textContent = (next === 1 && !state.lessons[1] ? "Bắt đầu ngày " : "Vào học ngày ") + next + "　 →";
  }
  for (const id of ["welcome","home","library","lesson","topics","vocabulary","c2","notebook"]) $(id).hidden = id !== page;
  document.querySelector("header nav").hidden = page === "welcome";
  document.querySelectorAll("nav a").forEach(a => {
    if (a.hash === "#" + (page === "lesson" ? "library" : page)) a.setAttribute("aria-current","page");
    else a.removeAttribute("aria-current");
  });
  document.title = (day ? "Ngày " + day + " · " : "") + $(page).querySelector("h1").textContent + " | Hiwamari";
  if (page === "welcome") $("learner-name").focus({preventScroll:true});
  else if (document.activeElement !== document.body) $("main").focus({preventScroll:true});
  window.scrollTo(0,0);
}

$("reader").addEventListener("hiwamari:speech-note", event => {
  if (!validDay(day)) return;
  const category = "Phát âm";
  const previous = state.lessons[day]?.notes[category];
  const text = previous?.split("\n\n").includes(event.detail)
    ? previous : [previous, event.detail].filter(Boolean).join("\n\n");
  if (storeNote(category, text)) status("Đã lưu kết quả đối chiếu vào Sổ tay.");
});
$("learner-name").oninput = () => $("learner-name").setCustomValidity("");
$("learner-form").onsubmit = event => {
  event.preventDefault();
  const input = $("learner-name");
  const name = cleanName(input.value);
  if (!name || name.length > 80) {
    input.setCustomValidity("Nhập tên người học từ 1 đến 80 ký tự.");
    input.reportValidity();
    return;
  }
  state.learner = name;
  save();
  openSavedLesson();
  route();
};
$("level").onchange = () => { limit=32; filter(); };
$("search").oninput = () => { limit=32; filter(); };
$("more").onclick = () => {
  const firstHidden = new Set(links.filter(a=>a.hidden));
  limit+=32; filter();
  links.find(a=>firstHidden.has(a) && !a.hidden)?.focus();
};
$("showall").onclick = () => {
  limit = total;
  filter();
  links.find(link => !link.hidden)?.focus();
};
$("minutes").onchange = () => {state.minutes = Number($("minutes").value); updatePlan(); save();};
$("open-lesson-notes").onclick = event => {
  event.preventDefault();
  $("lesson-notes").scrollIntoView({block: "start"});
  $("lesson-notes").focus({preventScroll: true});
};
$("category").onchange = () => { record().noteCategory = $("category").value; showNote(); save(); };
$("note").oninput = () => storeNote($("category").value, $("note").value);
$("savenote").onclick = () => {if (storeNote($("category").value, $("note").value)) status("Đã lưu ghi chú ngày " + day);};
$("complete").onclick = () => {const r = record(); r.done = !r.done; updateButton(); save();};
function download(name, type, value) {
  const url = URL.createObjectURL(new Blob([value], {type})), a = document.createElement("a");
  a.href=url; a.download=name; a.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
}
$("export").onclick = () => download("hiwamari-backup.json","application/json",JSON.stringify(state,null,2));
$("md").onclick = () => {
  const rows = ["# Sổ tay Hiwamari", "Người học: " + state.learner];
  for (const [id,r] of Object.entries(state.lessons)) {
    rows.push("## Ngày " + id + (r.done ? " · Đã hoàn thành" : ""));
    for (const [c,v] of Object.entries(r.notes)) if (v) rows.push("### " + c,v);
  }
  const vocabulary = vocabularyView.exportLines();
  if (vocabulary.length) rows.push("## Từ vựng", ...vocabulary);
  download("hiwamari-notes.md","text/markdown;charset=utf-8",rows.join("\n\n"));
};
$("import").onchange = async e => {
  const file = e.target.files[0];
  if (!file) return;
  try {
    const incoming = validate(JSON.parse(await file.text()));
    if (confirm("Khôi phục ghi chú và tiến độ từ bản sao này? Dữ liệu hiện tại sẽ được thay thế.")) {
      if (!incoming.learner) incoming.learner = state.learner;
      if (save(incoming)) {
        state = incoming;
        journal();
        status("Đã khôi phục sổ tay và tiến độ.");
      }
    }
  } catch { status("Tệp sao lưu chưa hợp lệ."); }
  e.target.value="";
};
function resetView() {
  state = empty();
  savedLearner = false;
  $("learner-name").value = "";
  $("learner-name").setCustomValidity("");
  $("note").value = "";
  $("entries").replaceChildren();
  if ($("reset-dialog").open) $("reset-dialog").close("cancel");
  history.replaceState(null, "", "#home");
  route();
  $("reader").replaceChildren();
}
const resetDialog = $("reset-dialog");
$("reset-learning").onclick = () => {
  resetDialog.returnValue = "";
  resetDialog.showModal();
};
resetDialog.onclose = () => {
  if (resetDialog.returnValue !== "reset") return;
  try {
    localStorage.removeItem(key);
    resetView();
    status("Đã xóa tên và toàn bộ dữ liệu học tập.");
  } catch {
    status("Trình duyệt chưa cho phép xóa dữ liệu. Hãy kiểm tra quyền lưu trữ.");
  }
};
window.addEventListener("storage", event => {
  if (event.key === key && event.newValue === null && savedLearner) resetView();
});
document.querySelector(".skip").onclick = e => {e.preventDefault(); $("main").focus();};
window.addEventListener("hashchange",route);
openSavedLesson();
route();
