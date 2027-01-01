# Writing Skill Routing

Folio reads this before a substantive writing task. Match the brief or rubric first, then the user's voice. Choose the one row that fits. "Use the writing skills" means that row, not the whole set.

| Task | Use | Notes |
| --- | --- | --- |
| Any text that people will read | `llm-writing` skill | The general drafting rules |
| Text in the user's own voice | `write-like-me` skill | Needs a voice profile. If there is none, run `workflows/folio/analyze_writing_voice.md` first |
| Fiction, narrative or a script | `scene-construction` skill | Entry, dialogue, pacing, transitions |
| Essay or research piece | `workflows/folio/source_research.md`, then draft | Structure comes from the argument and the rubric. Do not put fiction structure on an argument |
| Review a draft and fix it | `workflows/folio/writing_review.md` | One issue list, one fresh reader, fixes on a copy |
| Grade against a rubric only | `rubric-critic` sub-agent | `.assistants/cantos/sub-agents/rubric-critic.md`. It never edits |
| Audit linked work, with a board to tick | `red-pen` skill | Needs a rubric from the user |
| Check what is already published on a topic | `workflows/folio/literature_scan.md` | Run it again before you commit to a claim |
| Citations | `workflows/folio/mla_citation_generator.md` | MLA 9 Works Cited |
| Remove AI tells | `references/signs-of-ai-writing.md` | Works locally |
| Detector score | `ai-detect` skill, only when the user asks | It uploads the draft to a third party |
| Page copy, posts | `copywriting` or `social` skill | Marketing, not essays |

Feedback from any reader is a suggestion, and the user decides. A published rubric or prompt is a criterion.
