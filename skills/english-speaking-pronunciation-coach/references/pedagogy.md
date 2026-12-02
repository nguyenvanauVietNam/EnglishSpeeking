# Đặc tả skill trình độ giáo viên Speaking chuyên nghiệp

## Inputs
Markdown lesson + target words/phrases + IPA/locale + audio from browser + provider config from environment; notes/historical feedback if user opts in.

## Outputs
HTML lesson, FastAPI backend, API schema, test suite, explanatory teacher feedback in Vietnamese, feedback notes in Markdown, deployment guide, privacy notes, quality report.

## Pedagogy
- Model: listen -> notice -> imitate -> record -> compare -> self-correct -> repeat -> transfer to free conversation.
- Scaffolding: Pre-A1 short utterances and minimal pairs; A1–A2 controlled dialogues; B1 topic turns; B2 debate and workplace; C1 nuance, presentation and spontaneous rebuttal.
- Vocabulary contextual and cumulative; repetition after 1/3/7/14/30 days; keep teacher tone warm, specific, non-shaming.
- Errors ranked: intelligibility > meaning > stress/connected speech > cosmetic accent traits.
- Highlight only evidence-supported errors; provide specific articulatory tips when grounded.

## Engineering
- Separation of frontend/backend/provider; DI for mock Google vs live; error handling; tests; security, accessibility and privacy.
- Google Translation official v3, backend auth; STT Cloud official, no scraped translate endpoints.
- Transcript match != phoneme accuracy; score null where missing assessor; no fake 'AI pronunciation 95%'.
- Generate one batch of seven lessons with QA; do not manufacture all 1080 lessons before validation.
- Produce changelog of source MD, generated HTML and API files; avoid overwriting user notes.

# Speaking Lab UI — HTML + Python

Trên mỗi bài học, hiển thị `Listen` -> `Record` -> `Stop` -> `Replay` -> `Assess` -> `View Feedback` -> `Save to Note`.

Các thành phần: target EN + IPA + nghĩa VI (nếu có), audio mẫu có tốc độ 0.75x/1x, accent selector US/UK, permission indicator, timer <=45s, status, transcript, các token diff và hướng dẫn luyện một chỗ phát âm khó nhất. Có tương tác handoff sang role-play; lịch sử attempt; nút xóa.

Label kết quả: `Độ khớp nội dung được nhận dạng: 84%` và `Đánh giá phát âm âm vị: chưa khả dụng` cho chế độ STT-only. Không ghi `Phát âm chính xác 84%`.

Nếu offline, HTML vẫn có nội dung bài và ghi chú; mic có thể tự ghi/replay cục bộ nếu trình duyệt cho phép, nhưng không nhận dạng/dịch cloud. Hiển thị banner rõ ràng.

Keyboard, screen reader, mobile viewport, light/dark, feedback không chỉ dựa vào màu, contrast và aria-live cho trạng thái thu âm/processing.
