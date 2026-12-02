# Component inventory

| Component | Source | Interaction | Storage |
|---|---|---|---|
| LevelNavigator | roadmap MD | select level/day | none |
| DurationToggle | lesson frontmatter | 60 vs 120 min | localStorage |
| LessonReader | MD | navigate anchor sections | none |
| VocabCard | word table | reveal, self-rate | localStorage |
| DialoguePlayer | dialogue content | line reveal, voice playback if supported | none |
| SpeakingPrompt | prompt blocks | timer (optional), reveal hint | localStorage completion |
| Roleplay | lesson scenarios | role switch, next question | optional |
| Recorder | microphone on click | record, stop, local download | not automatic |
| TeacherNotes | 09_NOTES | edit, export/import | localStorage |
| MistakeLog | personal note | before/after/follow-up | localStorage |
| WeeklyReview | week plan | reflection, checkpoint | localStorage |
| ProgressDashboard | daily index | days completed & next day | localStorage |

Create honest empty states and fallback on unsupported browser APIs. HTML must remain readable without JavaScript.
