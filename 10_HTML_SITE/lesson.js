"use strict";

document.addEventListener("click", event => {
  const playButton = event.target.closest("[data-play-audio]");
  if (playButton) {
    const player = playButton.closest(".listening-player");
    const audio = player.querySelector("audio");
    const status = player.querySelector(".audio-status");
    if (audio.paused) {
      status.hidden = true;
      audio.play().catch(error => {
        if (error.name === "AbortError") return;
        status.textContent = "Không phát được trong trang. Hãy thử mở tệp qua liên kết Mở MP3.";
        status.hidden = false;
      });
    } else {
      audio.pause();
    }
    return;
  }

  const button = event.target.closest("button[data-transcript], button[data-translation]");
  if (!button) return;

  const section = button.closest(".dialogue-section");
  const transcript = section.querySelector(".dialog");
  const translation = section.querySelector("[data-translation]");
  if (button.hasAttribute("data-transcript")) {
    transcript.hidden = !transcript.hidden;
    translation.disabled = transcript.hidden;
    button.textContent = transcript.hidden ? "Show transcript" : "Hide transcript";
    return;
  }

  const hide = !transcript.classList.contains("hide-translation");
  transcript.classList.toggle("hide-translation", hide);
  button.textContent = hide ? "Show Vietnamese" : "Hide Vietnamese";
});

for (const type of ["play", "pause", "ended"]) {
  document.addEventListener(type, event => {
    const audio = event.target;
    if (!(audio instanceof HTMLAudioElement)) return;
    const player = audio.closest(".listening-player");
    if (!player) return;
    player.querySelector("[data-play-audio]").textContent =
      audio.paused || audio.ended ? "▶ Nghe hội thoại" : "⏸ Tạm dừng";
  }, true);
}
