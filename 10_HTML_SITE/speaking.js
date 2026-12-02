"use strict";

(() => {
  const worklet = new URL("speech-recorder.js", document.currentScript.src);
  const served = location.protocol !== "file:";
  const staticSite = Boolean(document.querySelector('meta[name="hiwamari-mode"][content="static"]'));
  const labels = {match: "Khớp", missing: "Thiếu", extra: "Thêm", different: "Khác"};
  const pronunciationLabels = {Omission: "Bỏ sót", Insertion: "Đọc thêm", Mispronunciation: "Cần luyện phát âm"};
  const micIcon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><rect x="9" y="3" width="6" height="12" rx="3"/><path d="M5 11v1a7 7 0 0 0 14 0v-1M12 19v3m-3 0h6"/></svg>';
  const layout = `
    <div class="speech-body">
      <div class="speech-selectors">
        <label>Câu mẫu<select data-sentence lang="en"></select></label>
        <label>Giọng<select data-locale><option value="en-US">Anh – Mỹ</option><option value="en-GB">Anh – Anh</option></select></label>
      </div>
      <p class="speech-translation" data-meaning></p>
      <div class="speech-mic-row">
        <button type="button" class="speech-mic" data-record aria-describedby="speech-mic-hint">
          ${micIcon}
          <span>Đọc và kiểm tra</span>
        </button>
        <p id="speech-mic-hint">Bấm micro, đợi báo đang nghe rồi đọc câu mẫu. Kết quả hiện khi bạn ngừng nói.</p>
      </div>
      <p data-speech-status role="status"></p>
      <div class="speech-actions">
        <button type="button" data-listen>▶ Nghe câu mẫu</button>
        <button type="button" data-clear disabled>Xóa bản ghi</button>
      </div>
      <audio data-replay controls preload="none" aria-label="Nghe lại bản ghi của bạn" hidden></audio>
      <p data-cloud role="status"></p>
      <details data-google hidden>
        <summary>Kiểm tra bằng Google Cloud</summary>
        <label class="speech-consent"><input type="checkbox" data-consent> Cho phép gửi bản ghi này đến Google Cloud để nhận dạng</label>
        <div class="speech-actions"><button type="button" data-assess disabled>Gửi bản ghi để đối chiếu</button></div>
      </details>
      <details data-azure hidden>
        <summary>Chấm phát âm từng âm</summary>
        <p data-azure-config></p>
        <label class="speech-consent" data-azure-consent-label><input type="checkbox" data-azure-consent> Cho phép gửi bản ghi này đến Azure Speech để chấm phát âm</label>
        <div class="speech-actions" data-azure-actions><button type="button" data-azure-assess disabled>Chấm phát âm bản ghi</button></div>
      </details>
      <details data-manual>
        <summary>Nhập bản chép để đối chiếu</summary>
        <label>Bản chép tiếng Anh<textarea data-transcript-text lang="en" maxlength="1000" rows="2"></textarea></label>
        <div class="speech-actions">
          <button type="button" data-compare>Đối chiếu từ đã nhập</button>
          <button type="button" data-translate>Dịch bản chép bằng Google</button>
        </div>
        <p data-google-translation hidden></p>
      </details>
      <div data-result hidden>
        <h3>Đối chiếu từng từ</h3>
        <p class="speech-score" data-score></p><p data-verdict></p>
        <p><strong>Bản chép</strong> <span lang="en" data-recognized></span></p>
        <div class="speech-table-wrap"><table>
          <thead><tr><th scope="col">Câu mẫu</th><th scope="col">Bản chép</th><th scope="col">Đối chiếu</th></tr></thead>
          <tbody></tbody>
        </table></div>
        <p data-feedback></p><p data-notice></p>
        <button type="button" data-save-speech hidden>Lưu vào Sổ tay</button>
      </div>
      <div class="speech-pronunciation" data-azure-result hidden>
        <h3>Phát âm từng từ và âm</h3>
        <p class="speech-score" data-azure-score></p>
        <p>Các âm dưới 60/100 được đánh dấu để luyện lại. Điểm do Azure Speech trả về.</p>
        <div class="speech-table-wrap"><table>
          <thead><tr><th scope="col">Từ</th><th scope="col">Độ chính xác</th><th scope="col">Âm cần luyện</th></tr></thead>
          <tbody></tbody>
        </table></div>
        <button type="button" data-save-azure hidden>Lưu điểm phát âm vào Sổ tay</button>
      </div>
    </div>`;

  const health = () => fetch("/api/health").then(response => response.ok ? response.json() : null).catch(() => null);
  async function post(path, body) {
    const form = body instanceof FormData;
    const response = await fetch(path, {
      method: "POST",
      headers: form ? {} : {"Content-Type": "application/json"},
      body: form ? body : JSON.stringify(body),
      signal: AbortSignal.timeout(50000),
    });
    const result = await response.json().catch(() => null);
    if (!response.ok || !result) throw new Error(result?.message || "Chưa kết nối được máy chủ Hiwamari.");
    return result;
  }

  function wav(chunks) {
    const size = chunks.reduce((total, chunk) => total + chunk.length * 2, 0);
    const header = new DataView(new ArrayBuffer(44));
    const mark = (offset, code) => header.setUint32(offset, code);
    mark(0, 0x52494646); mark(8, 0x57415645); mark(12, 0x666d7420); mark(36, 0x64617461);
    for (const [offset, value] of [[4, size + 36], [16, 16], [24, 16000], [28, 32000], [40, size]]) {
      header.setUint32(offset, value, true);
    }
    for (const [offset, value] of [[20, 1], [22, 1], [32, 2], [34, 16]]) header.setUint16(offset, value, true);
    return new Blob([header.buffer, ...chunks], {type: "audio/wav"});
  }

  function mount(panel) {
    const parent = panel.closest("article");
    const dialogue = Array.from(parent.querySelectorAll(".dialog .turn"), turn => ({
      row: turn,
      en: turn.querySelector('[lang="en"]').textContent,
      vi: turn.querySelector('[lang="vi"]').textContent,
    })).filter(turn => turn.en.length <= 300);
    const turns = [...dialogue];
    for (const button of parent.querySelectorAll("[data-practice-sentence]")) {
      turns.push({en: button.dataset.practiceSentence, vi: button.dataset.practiceMeaning});
    }
    if (!turns.length) return () => {};
    panel.insertAdjacentHTML("beforeend", layout);
    const find = selector => panel.querySelector(selector);
    const sentence = find("[data-sentence]");
    const vocabulary = document.createElement("optgroup");
    vocabulary.label = "Từ vựng A1";
    turns.forEach((turn, index) => {
      const option = new Option(turn.en, String(index));
      if (index < dialogue.length) sentence.add(option);
      else vocabulary.append(option);
    });
    if (vocabulary.children.length) sentence.add(vocabulary);
    const locale = find("[data-locale]");
    const replay = find("[data-replay]");
    const mic = find("[data-record]"), clear = find("[data-clear]");
    const listen = find("[data-listen]");
    const consent = find("[data-consent]"), assess = find("[data-assess]");
    const compare = find("[data-compare]"), translate = find("[data-translate]");
    const cloud = find("[data-cloud]"), resultPanel = find("[data-result]");
    const manual = find("[data-transcript-text]"), translation = find("[data-google-translation]");
    const save = find("[data-save-speech]");
    const azureConsent = find("[data-azure-consent]"), azureAssess = find("[data-azure-assess]");
    const azurePanel = find("[data-azure-result]"), azureSave = find("[data-save-azure]");
    const micAvailable = served && Boolean(navigator.mediaDevices?.getUserMedia && window.AudioWorkletNode);
    let phase = "idle", capture = null, recording = null, objectUrl = null;
    let google = false, azure = false, local = false, active = true;
    let result = null, pronunciation = null, utterance = null, seekEnd = null;
    const message = text => { find("[data-speech-status]").textContent = text; };
    const turn = () => turns[Number(sentence.value)];
    const dialogueMics = [];

    function sync() {
      const busy = phase !== "idle";
      listen.disabled = busy;
      mic.disabled = (busy && phase !== "recording") || !micAvailable;
      for (const button of dialogueMics) button.disabled = busy || !micAvailable;
      mic.dataset.recording = String(phase === "recording");
      mic.querySelector("span").textContent = staticSite
        ? (phase === "recording" ? "Dừng thu âm" : "Thu âm")
        : (phase === "recording" ? "Dừng và kiểm tra" : "Đọc và kiểm tra");
      sentence.disabled = locale.disabled = manual.disabled = busy;
      clear.disabled = busy || !recording;
      assess.disabled = busy || !recording || !google || !consent.checked;
      azureAssess.disabled = busy || !recording || !azure || !azureConsent.checked || locale.value !== "en-US";
      compare.disabled = busy || !served || !manual.value.trim();
      translate.disabled = busy || !google || !manual.value.trim();
    }

    function eraseRecording() {
      replay.pause();
      replay.removeAttribute("src");
      replay.load();
      replay.hidden = true;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
      recording = objectUrl = seekEnd = null;
      consent.checked = false;
      azureConsent.checked = false;
    }

    function release(entry) {
      if (!entry) return;
      clearTimeout(entry.timer);
      entry.stream?.getTracks().forEach(track => track.stop());
      if (entry.context && entry.context.state !== "closed") entry.context.close().catch(() => {});
      if (capture === entry) capture = null;
    }

    function resetResult() {
      resultPanel.hidden = true;
      translation.hidden = true;
      result = null;
      azurePanel.hidden = true;
      pronunciation = null;
    }

    function replayButton(item, label) {
      if (!Number.isFinite(item.start_seconds) || !Number.isFinite(item.end_seconds)) return "";
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = `▶ ${item.start_seconds.toFixed(1)} s`;
      button.setAttribute("aria-label", label);
      button.onclick = () => {
        if (!recording) return;
        seekEnd = Math.max(item.end_seconds, item.start_seconds + 0.15);
        replay.currentTime = item.start_seconds;
        replay.play().catch(() => message("Chưa phát được đoạn ghi âm."));
      };
      return button;
    }

    function highlightSound(hint) {
      if (hint.homophone) return "Hai từ có cách đọc trùng nhau trong từ điển.";
      if (!hint.recognized) return `Gợi ý luyện lại âm /${hint.target}/ trong từ mẫu.`;
      if (!hint.target) return `Gợi ý nghe lại âm /${hint.recognized}/ xuất hiện trong từ máy nhận dạng.`;
      return `Gợi ý đối chiếu /${hint.target}/ trong từ mẫu và /${hint.recognized}/ trong từ máy nhận dạng.`;
    }

    function show(data, fromRecording) {
      result = data;
      resultPanel.hidden = false;
      const score = data.metrics.content_match_percent;
      const verdict = score === 100
        ? (fromRecording ? "Máy nghe khớp câu mẫu" : "Bản chép khớp câu mẫu")
        : "Hãy nghe lại những từ được đánh dấu";
      find("[data-score]").textContent = `${fromRecording ? "Điểm đọc theo nội dung" : "Điểm khớp văn bản"} ${score}/100`;
      find("[data-verdict]").textContent = verdict;
      find("[data-recognized]").textContent = data.recognized_text;
      find("[data-feedback]").textContent = data.feedback_vi.join(" ");
      find("[data-notice]").textContent = data.notice;
      const table = resultPanel.querySelector("tbody");
      table.replaceChildren();
      for (const item of data.word_alignment) {
        const row = table.insertRow();
        row.dataset.issue = item.issue;
        const expected = row.insertCell(), spoken = row.insertCell();
        expected.lang = spoken.lang = "en";
        expected.textContent = item.target ?? "—";
        spoken.textContent = item.recognized ?? "—";
        const issue = row.insertCell();
        issue.textContent = labels[item.issue];
        if (fromRecording) issue.append(" ", replayButton(item, `Nghe lại từ ${item.recognized}`));
        if (fromRecording && item.issue !== "match" && item.target) {
          const example = document.createElement("button");
          example.type = "button";
          example.textContent = "Nghe từ mẫu";
          example.setAttribute("aria-label", `Nghe từ mẫu ${item.target}`);
          example.onclick = () => speak(item.target);
          issue.append(" ", example);
        }
        if (item.sound_hint) {
          const hint = document.createElement("small");
          hint.className = "speech-word-hint";
          hint.textContent = highlightSound(item.sound_hint);
          issue.append(hint);
        }
      }
      save.hidden = !parent.matches("#reader");
    }

    function showPronunciation(data) {
      pronunciation = data;
      azurePanel.hidden = false;
      find("[data-azure-score]").textContent = `Điểm phát âm ${data.score}/100`;
      const table = azurePanel.querySelector("tbody");
      table.replaceChildren();
      for (const word of data.words) {
        const row = table.insertRow();
        const low = word.phones.filter(phone => phone.score < 60);
        if (low.length || pronunciationLabels[word.issue]) row.dataset.issue = "different";
        const name = row.insertCell();
        name.lang = "en";
        name.textContent = word.word;
        name.append(" ", replayButton(word, `Nghe lại phát âm từ ${word.word}`));
        row.insertCell().textContent = word.score === null ? "—" : `${word.score}/100`;
        const issues = row.insertCell();
        if (pronunciationLabels[word.issue]) issues.append(pronunciationLabels[word.issue], " ");
        for (const phone of low) {
          const span = document.createElement("span");
          span.className = "speech-word-hint";
          span.append(`/${phone.phone}/ · ${phone.score}/100 `, replayButton(phone, `Nghe lại âm ${phone.phone}`));
          issues.append(span);
        }
        if (!issues.textContent.trim()) issues.textContent = word.phones.length ? "—" : "Chưa có chi tiết âm";
      }
      azureSave.hidden = !parent.matches("#reader");
      azurePanel.scrollIntoView({block: "nearest"});
    }

    replay.ontimeupdate = () => {
      if (seekEnd !== null && replay.currentTime >= seekEnd) {
        seekEnd = null;
        replay.pause();
      }
    };
    replay.onpause = () => { seekEnd = null; };
    sentence.onchange = locale.onchange = () => {
      if (utterance) speechSynthesis.cancel();
      find("[data-meaning]").textContent = turn().vi;
      eraseRecording();
      manual.value = "";
      resetResult();
      message("");
      sync();
    };
    consent.onchange = azureConsent.onchange = sync;
    manual.oninput = () => { translation.hidden = true; sync(); };

    const practiceButtons = Array.from(parent.querySelectorAll("[data-practice-sentence]"));
    function selectPractice(index) {
      sentence.value = String(index);
      sentence.onchange();
      const control = micAvailable ? mic : listen;
      control.scrollIntoView({block: "center"});
      control.focus({preventScroll: true});
    }

    dialogue.forEach(({row, en}, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "turn-mic";
      button.hidden = !served;
      button.setAttribute("aria-label", `${staticSite ? "Thu âm câu" : "Đọc và kiểm tra câu"} ${en}`);
      button.innerHTML = micIcon;
      button.onclick = () => { selectPractice(index); mic.click(); };
      row.append(button);
      dialogueMics.push(button);
    });

    for (const button of practiceButtons) {
      button.onclick = () => {
        if (phase !== "idle") {
          message("Hãy kết thúc lượt thu âm hiện tại trước khi chọn câu mới.");
          mic.scrollIntoView({block: "center"});
        } else {
          selectPractice(turns.findIndex(turn => turn.en === button.dataset.practiceSentence));
        }
      };
    }

    function speak(text) {
      const engine = window.speechSynthesis;
      const voices = engine?.getVoices().filter(voice => voice.localService) || [];
      const voice = voices.find(voice => voice.lang.toLowerCase() === locale.value.toLowerCase());
      if (!voice) {
        message("Máy chưa có giọng đọc cho lựa chọn này. Hãy thử giọng còn lại hoặc nghe tệp MP3 hội thoại ở trên.");
        return;
      }
      engine.cancel();
      replay.pause();
      utterance = new SpeechSynthesisUtterance(text.replace(/\bVyVy\b/g, "Vee Vee"));
      utterance.lang = locale.value;
      utterance.voice = voice;
      utterance.rate = 0.88;
      utterance.onerror = event => {
        if (active && !["canceled", "interrupted"].includes(event.error)) message("Chưa phát được câu mẫu. Hãy nghe tệp MP3 hội thoại ở trên.");
      };
      engine.speak(utterance);
    }
    listen.onclick = () => speak(turn().en);
    window.speechSynthesis?.getVoices();

    mic.onclick = async () => {
      if (phase === "recording") { finishCapture(); return; }
      phase = "opening";
      if (utterance) speechSynthesis.cancel();
      parent.querySelector(".listening-player audio")?.pause();
      message("Đang mở microphone…");
      sync();
      const entry = {chunks: [], speechChunks: 0, quietChunks: 0};
      capture = entry;
      try {
        entry.stream = await navigator.mediaDevices.getUserMedia({audio: {channelCount: 1, echoCancellation: true}, video: false});
        if (!active) { release(entry); return; }
        entry.context = new AudioContext({sampleRate: 16000});
        await entry.context.audioWorklet.addModule(worklet.href);
        if (!active) { release(entry); return; }
        const source = entry.context.createMediaStreamSource(entry.stream);
        entry.node = new AudioWorkletNode(entry.context, "wave-recorder", {numberOfOutputs: 1, channelCount: 1});
        entry.node.port.onmessage = ({data}) => {
          if (capture !== entry) return;
          if (data !== "done") {
            entry.chunks.push(data);
            if (local && phase === "recording") {
              let squares = 0;
              for (const sample of data) squares += sample * sample;
              const voiced = Math.sqrt(squares / data.length) > 300;
              entry.speechChunks += Number(voiced);
              entry.quietChunks = voiced ? 0 : entry.quietChunks + 1;
              if ((entry.speechChunks >= 2 && entry.quietChunks >= 11) || entry.chunks.length >= 63 && entry.speechChunks < 2) {
                finishCapture();
              }
            }
            return;
          }
          release(entry);
          phase = "idle";
          recording = entry.chunks.length ? wav(entry.chunks) : null;
          if (recording) {
            objectUrl = URL.createObjectURL(recording);
            replay.src = objectUrl;
            replay.hidden = false;
          }
          if (recording && local) {
            const form = recordingForm();
            run("/api/speech/check", form, data => showRecordingResult(data));
          } else {
            message(recording ? "Đã thu âm. Bạn có thể nghe lại bản ghi." : "Chưa có dữ liệu từ microphone.");
            sync();
          }
        };
        entry.node.onprocessorerror = () => {
          if (capture !== entry) return;
          release(entry);
          phase = "idle";
          message("Ghi âm bị gián đoạn. Hãy thu lại.");
          sync();
        };
        await entry.context.resume();
        if (!active) { release(entry); return; }
        eraseRecording();
        resetResult();
        source.connect(entry.node).connect(entry.context.destination);
        phase = "recording";
        entry.timer = setTimeout(finishCapture, 45000);
        message("Đang nghe. Hãy đọc câu mẫu.");
        sync();
      } catch (error) {
        release(entry);
        if (!active) return;
        phase = "idle";
        message(error.name === "NotAllowedError" ? "Microphone chưa được cấp quyền. Hãy kiểm tra quyền trong trình duyệt." :
          error.name === "NotFoundError" ? "Không tìm thấy microphone. Hãy kết nối mic rồi thử lại." : "Chưa mở được microphone. Hãy kiểm tra thiết bị và thử lại.");
        sync();
      }
    };

    function finishCapture() {
      if (phase !== "recording" || !capture) return;
      phase = "stopping";
      const entry = capture;
      clearTimeout(entry.timer);
      entry.timer = setTimeout(() => {
        if (capture !== entry) return;
        release(entry);
        phase = "idle";
        message("Microphone chưa trả về bản ghi. Hãy thử lại.");
        sync();
      }, 2000);
      entry.node.port.postMessage("stop");
      sync();
    }
    clear.onclick = () => { eraseRecording(); resetResult(); message("Đã xóa bản ghi."); sync(); };

    async function run(path, body, onSuccess) {
      phase = "processing";
      message("Đang xử lý…");
      sync();
      try {
        const data = await post(path, body);
        if (!active) return;
        onSuccess(data);
        message("");
      } catch (error) {
        if (active) message(error.name === "TimeoutError" ? "Phản hồi quá lâu. Hãy thử lại." :
          error instanceof TypeError ? "Chưa kết nối được máy chủ Hiwamari." : error.message);
      } finally {
        if (active) { phase = "idle"; sync(); }
      }
    }

    function recordingForm() {
      const form = new FormData();
      form.set("audio", recording, "recording.wav");
      form.set("target_text", turn().en);
      form.set("locale", locale.value);
      return form;
    }

    function showRecordingResult(data) {
      manual.value = data.recognized_text;
      show(data, true);
      resultPanel.scrollIntoView({block: "nearest"});
    }

    assess.onclick = () => {
      if (!consent.checked || !recording) return;
      const form = recordingForm();
      form.set("consent_to_cloud", "true");
      consent.checked = false;
      resetResult();
      run("/api/speech/assess", form, showRecordingResult);
    };
    azureAssess.onclick = () => {
      if (!azureConsent.checked || !recording) return;
      const form = recordingForm();
      form.set("consent_to_cloud", "true");
      azureConsent.checked = false;
      azurePanel.hidden = true;
      pronunciation = null;
      run("/api/speech/pronunciation", form, showPronunciation);
    };
    compare.onclick = () => {
      resetResult();
      run("/api/speech/map", {target_text: turn().en, recognized_text: manual.value}, data => show(data, false));
    };
    translate.onclick = () => {
      translation.hidden = true;
      run("/api/translate", {text: manual.value, source_language: "en", target_language: "vi", consent_to_cloud: true}, data => {
        translation.textContent = data.translated_text;
        translation.hidden = false;
      });
    };
    save.onclick = () => {
      if (!result) return;
      const differences = result.word_alignment.filter(item => item.issue !== "match")
        .map(item => `${labels[item.issue]} (${item.target ?? "—"} → ${item.recognized ?? "—"})`);
      panel.dispatchEvent(new CustomEvent("hiwamari:speech-note", {
        bubbles: true,
        detail: [
          `Câu mẫu — ${result.target_text}`,
          `Bản chép — ${result.recognized_text}`,
          `Độ khớp nội dung ${result.metrics.content_match_percent}%`,
          differences.join(", "),
        ].filter(Boolean).join("\n"),
      }));
    };
    azureSave.onclick = () => {
      if (!pronunciation) return;
      const weak = pronunciation.words.flatMap(word => word.phones.filter(phone => phone.score < 60)
        .map(phone => `${word.word} /${phone.phone}/ (${phone.score}/100)`));
      panel.dispatchEvent(new CustomEvent("hiwamari:speech-note", {
        bubbles: true,
        detail: [`Câu mẫu — ${pronunciation.target_text}`, `Điểm phát âm (Azure Speech) ${pronunciation.score}/100`,
          weak.length ? `Âm cần luyện — ${weak.join(", ")}` : ""].filter(Boolean).join("\n"),
      }));
    };

    find("[data-meaning]").textContent = turn().vi;
    mic.hidden = clear.hidden = !served;
    find("[data-manual]").hidden = !served || staticSite;
    const micHint = find("#speech-mic-hint");
    if (!served) micHint.textContent = "Bạn có thể nghe câu mẫu và MP3 hội thoại ngay từ tệp HTML.";
    if (staticSite && served) micHint.textContent = micAvailable
      ? "Bấm micro để thu âm rồi dừng để nghe lại."
      : "Trình duyệt này chưa hỗ trợ thu âm. Bạn vẫn có thể nghe câu mẫu.";
    cloud.textContent = staticSite ? "Chấm điểm tự động cần bản chạy bằng Python." :
      served ? "Đang kiểm tra bộ nhận dạng…" : "Chạy Start-Hiwamari.ps1 để bật micro và chấm điểm đọc.";
    if (served && !staticSite) health().then(data => {
      if (!active) return;
      google = data?.stt_provider === "google";
      azure = data?.pronunciation_provider === "azure";
      local = data?.local_stt === true;
      find("[data-google]").hidden = !google;
      find("[data-azure]").hidden = false;
      find("[data-azure-consent-label]").hidden = find("[data-azure-actions]").hidden = !azure;
      const azureConfig = find("[data-azure-config]");
      azureConfig.textContent = azure ? "Chọn giọng Anh–Mỹ và thu một câu trong tối đa 30 giây." : "Mục này cần kết nối Azure Speech. ";
      if (!azure) {
        const guide = document.createElement("a");
        guide.href = "/11_PYTHON_SPEECH/PRONUNCIATION_SETUP.md";
        guide.textContent = "Cách bật điểm phát âm";
        azureConfig.append(guide);
      }
      cloud.textContent = local ? "Nhận dạng tiếng Anh trên máy." :
        "Bộ nhận dạng trên máy chưa sẵn sàng. Bạn có thể thu âm, nghe lại và nhập bản chép.";
      sync();
    });
    sync();
    return () => {
      active = false;
      release(capture);
      eraseRecording();
      if (utterance) speechSynthesis.cancel();
      for (const button of practiceButtons) button.onclick = null;
      for (const button of dialogueMics) button.remove();
      find(".speech-body").remove();
    };
  }

  let dispose = null;
  window.hiwamariSpeaking = panel => {
    dispose?.();
    dispose = panel ? mount(panel) : null;
  };
  const standalone = document.querySelector(".single [data-speaking]");
  if (standalone) window.hiwamariSpeaking(standalone);
  window.addEventListener("pagehide", () => window.hiwamariSpeaking(null));
  window.addEventListener("pageshow", event => {
    if (event.persisted) window.hiwamariSpeaking(document.querySelector(".single [data-speaking], #lesson:not([hidden]) [data-speaking]"));
  });
})();
