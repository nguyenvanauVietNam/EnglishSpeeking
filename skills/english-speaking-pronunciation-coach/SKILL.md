---
name: english-speaking-pronunciation-coach
description: Build or upgrade a Vietnamese-first English speaking learning website from Markdown (Pre-A1 to C1) using HTML/CSS/JavaScript plus a Python FastAPI backend, microphone recording, Google Cloud Speech-to-Text recognition, translation through official Cloud Translation API, and evidence-based feedback. Use when generating speaking lessons, pronunciation practice, learner notes, speech feedback dashboards, voice assessment, Google integration, or quality reviews of the resulting site.
---

# English Speaking Pronunciation Coach

## Mission
Create a professional English speaking coach website that follows the 1080-day Pre-A1 to C1 curriculum. Preserve Markdown as source of truth and learner notes as user-owned content. Build progressive lessons for 60–120 minutes/day, emphasizing listening, shadowing, recording, self-correction, role-play, and free conversation.

## Workflow
1. Read project `README.md`, `06_CODEX/MASTER_PROMPT_V4_SPEECH_PYTHON.md`, and skill references as needed. Do not rewrite the roadmap or generate all lessons prematurely.
2. Read `references/architecture.md` before implementing speech endpoints, audio recording or providers.
3. Read `references/pedagogy.md` when authoring lesson exercises or spoken feedback.
4. Read `references/security.md` before sending microphone recordings to any cloud service.
5. Build backend mock-mode first; implement real official Google Cloud Speech-to-Text and Cloud Translation as optional providers. Keep credentials server-side.
6. Build HTML speaking lab: listen, record, stop, replay, assess, target/transcript diff, actionable teacher feedback, save Markdown notes and progress. Gracefully handle permission denied, silence, offline, and cloud errors.
7. Keep `content_match_percent` separate from `pronunciation.score`. A transcript similarity score or STT confidence is **not** a phoneme-level pronunciation score. Return null for pronunciation score until an independently evaluated pronunciation assessor exists.
8. Generate lessons in batches of seven, start Pre-A1, test 60/120 minute lesson totals, accessibility, mobile responsiveness, security, API mocks and manual microphone behavior. Write an evidence-based QA report.

## Quality gates
- No external audio transmission without clear learner consent; no automatic recording.
- No credentials in JS/HTML or repository; no unofficial Google Translate scraping endpoint.
- Do not claim pronunciation diagnosis from mere transcript differences; explain uncertainty in Vietnamese.
- Preserve existing notes and avoid destructive writes.
- Do not claim Google API calls or speech quality tests passed unless actually executed.
- Provide actual files, setup commands, tests and a list of outstanding steps for any required cloud credentials.

## References
- `references/architecture.md`: endpoint and backend provider contracts, mock tests.
- `references/pedagogy.md`: CEFR progression, learner feedback and speaking exercises.
- `references/security.md`: consent, privacy, rate limits, translation rules.
