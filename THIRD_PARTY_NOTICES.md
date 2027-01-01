# Third-Party Notices

The MIT [LICENSE](LICENSE) in this repository covers the Cantos system's own files — `CLAUDE.md`, the assistant brain files, workflows, tools, references, rules, and templates authored for this project. It does **not** blanket-relicense the third-party skills vendored under `.claude/skills/`. Each bundled skill keeps whatever license and provenance it shipped with; this file catalogs what each one declares, taken directly from its `SKILL.md` frontmatter and credits.

Where a skill declares no license, it is bundled as-is, its provenance is unverified, and it is **not** covered by this repository's MIT grant. Treat those as "verify before reuse" — confirm the original source and license yourself before redistributing them or building a commercial product on top of them. If you are unsure about a skill, the safe move is to delete it from `.claude/skills/` before you publish or ship.

## Skills with a known license

Each skill folder holds its license text, except the five marketing skills, which share `.claude/skills/MARKETING_SKILLS_LICENSE`. Most of these were shortened or adapted for Cantos.

| Skill | License | Source |
| --- | --- | --- |
| `content-strategy`, `copywriting`, `marketing-ideas`, `social`, `video` | MIT | Corey Haines, [marketingskills](https://github.com/coreyhaines31/marketingskills) |
| `impeccable` | Apache 2.0 | Paul Bakaus, based on Anthropic's frontend-design skill |
| `llm-writing`, `scene-construction` | Apache 2.0 | [creative-writing-skills](https://github.com/haowjy/creative-writing-skills), modified |
| `motion-design` | MIT | LottieFiles |
| `playwright-cli` | Apache 2.0 | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli) |
| `svg-design` | MIT | OpenData, [skills](https://github.com/tryopendata/skills) |
| `ui-ux-pro-max` | MIT | Next Level Builder. The skill file declares nothing; its text matches the upstream repository |
| `ux-heuristics` | MIT | Wondel.ai, [skills](https://github.com/wondelai/skills). Based on principles from Steve Krug and Jakob Nielsen |
| `writing-plans` | MIT | Jesse Vincent, [superpowers](https://github.com/obra/superpowers), condensed |

## Skills bundled as-is (no declared license)

These declare no license in their files. Some were written for this project and some were adapted from elsewhere, and their provenance was not verified one by one. Check the source before commercial reuse:

`ai-detect`, `comparison-lab`, `crawl4ai`, `design-taste-frontend`, `generate-daily-schedule`, `llm-council` (adapted from Andrej Karpathy's LLM Council), `local-llm`, `localdisplay`, `localsummary`, `motion-animations`, `red-pen`, `remotion-video`, `resm`, `skill-builder`, `wrap`, `write-like-me`.

Naming a person or a framework is attribution, not a license grant.

## Runtime and external services

- The harness you run (Claude Code by Anthropic, Codex by OpenAI, Antigravity by Google, or another) is the runtime and has its own terms. Cantos is an architecture pattern on top of it, not a fork.
- `tools/cantos/tmux_bridge_mcp_wrap.py` starts [tmux-bridge-mcp](https://github.com/howardpen9/tmux-bridge) (MIT), which is not bundled. `npx` downloads it if you turn that feature on.
- Some tools and skills call services with their own terms: GPTZero for the optional AI-detection step, the NVIDIA NIM Flux endpoint for images, and OpenRouter for one seat of `llm-council`.

## Reporting

If you believe a bundled skill is misattributed or its license is stated incorrectly here, open an issue on the repository so it can be corrected.
