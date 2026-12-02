# Triển khai Codex: tasks theo batch

## Batch 0 — Thiết lập
Đọc README và toàn bộ V4 docs; scan project để bảo toàn 1080-day index và notes. Kiểm tra skill hiện hữu; nếu trùng tên phải merge cẩn thận. Chốt dữ liệu nguồn là `.md`; sinh HTML không sửa nội dung học.

## Batch 1 — Python scaffolding
Tạo `backend/app/main.py`, `backend/app/providers/speech.py`, `backend/app/providers/translation.py`, `backend/app/services/alignment.py`, `backend/tests`; `.env.example`, `requirements.txt`, README chạy Windows/PowerShell + Linux; configure CORS origin localhost; mock providers.

## Batch 2 — UI microphone + feedback
Build pages Lesson/Speaking Lab; Record/Stop/Replay/Assess/Retry; progress bar; selected en-US/en-GB; render transcript recognized + target diff, clear content score label, teacher tips, save notes.

## Batch 3 — Cloud APIs
Use Google Speech-to-Text and Cloud Translation official backend SDK, ADC; normalize audio codec; implement throttling, quotas, cache, graceful missing keys. Test real only if credentials are provided explicitly.

## Batch 4 — Pronunciation advanced (optional)
Research/evaluate a true pronunciation-assessment provider or acoustic scorer; define score calibration, dialect support and provenance. Only then enable phoneme/stress scores. Explicitly label preview/beta if not validated.

## Batch 5 — End-to-end QA
Microphone browser test, security/privacy regression, accessibility, mock and live API testing; run curriculum validator; generate `BATCH_REPORTS/V4_SPEECH_QA.md` including limitations and remaining TODOs.

## Output policy
Every batch must produce files, test outputs and concise PASS/FAIL summary. Do not claim successful cloud integration or pronunciation accuracy without real credentials, samples and verification.
