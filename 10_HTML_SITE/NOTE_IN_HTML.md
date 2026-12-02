# Mapping NOTES.md to HTML

- Each lesson has a Notes panel with 4 tabs: New phrases, My mistakes, Pronunciation, Reflection.
- Buttons: Save locally, Export Markdown, Export JSON, Import JSON, Reset with confirmation.
- Save as localStorage key `speaking:v3:notes:DAY_XXXX` and include schema version in exported data.
- Never send personal notes to remote services automatically.
- If storage quota is exceeded, show a warning and offer export.
- Existing Markdown notes from `09_NOTES/` are reference templates; learner-entered HTML notes do not overwrite Markdown without explicit export.
- If building a filesystem-aware app later, require explicit authorization before write-back; static file:// HTML cannot silently update source `.md` files.
