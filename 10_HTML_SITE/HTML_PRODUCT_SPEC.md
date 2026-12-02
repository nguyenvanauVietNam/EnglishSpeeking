# HTML Product Specification — Offline Speaking Academy

## Outcome
Convert lesson Markdown into a professional, accessible, responsive bilingual learning website. Use original pedagogical design inspired by excellent language teachers: short explanations, scaffolding, deliberate practice, guided feedback and retrieval practice. Do not impersonate a named teacher or copy a teacher's proprietary lessons.

## UX: desktop + mobile
- Home: learning path (Pre-A1 to C1), next lesson, daily duration chooser 60/120, practice history.
- Level pages: units, topic progression, skill check, lock/unlock only as optional self-set goals (never pretend certification).
- Lesson: sticky contents, objectives, vocabulary with IPA, audio example where available, dialogues, grammar in speech, shadowing, practice, recording checklist, notes, homework.
- Workspace: two-column lesson and notes on desktop, one column and bottom controls on mobile.
- Accessibility: semantic headings, visible focus, keyboard navigation, sufficient contrast, reduced-motion mode, ARIA only where necessary.

## Interactions (no external account)
- Vocabulary flashcards + self-rated recall.
- Question prompts and show/hide suggested answers; do not show model answers before learner tries.
- Browser speechSynthesis for optional demonstration; voices vary and synthetic voice is not proof of correct phonetics.
- Optional microphone recording through MediaRecorder only when supported and permitted; clear error fallback if unavailable; audio stays local unless explicitly exported.
- Personal notes saved to localStorage with export/import JSON, and Markdown copy/export.
- Mark steps complete; store per-day progress, export/import backup; no implicit cloud sync.
- Offline browser opening via index.html where supported. Features requiring secure contexts may be disabled on file://; provide fallback without microphone.

## Content contract
- Markdown source is the single source of truth; generated HTML never edits original Markdown.
- Stable frontmatter: id, day, level, topic_id, kind, minutes_short, minutes_full, prerequisites, review_tags.
- Optional `<!-- block: speaking-prompt -->` markers for structured interactions.
- Text encoded UTF-8; source is Vietnamese explanatory text with clear English examples.
- Sanitize or escape user and Markdown HTML; never execute arbitrary script embedded in user content.
- All links relative, no external CDN; avoid external fonts, analytics and network requirements.
- No invented audio links or fabricated scores/assessment.

## Production quality gate
1. Index links resolve; each day has unique ID and valid level.
2. No placeholder TODO visible in published HTML unless explicitly flagged as draft.
3. Every lesson has speak-first task, >50% active spoken practice time in each schedule, reflection notes.
4. On desktop 1440 and mobile 375: no horizontal scroll or clipped controls.
5. Keyboard only navigation; controls announce purpose; contrast verified.
6. Local save/export/import tested; failed storage permissions handled.
7. Build 7-day sample, visually review it, then build incremental batches.
