# Registry

The index of every assistant, tool, workflow, skill, sub-agent, reference, context file and rule. Search it before you build anything new, and add a row in the same edit when you create something. `tools/cantos/system_health_check.py` fails on a missing path and on a file with no row.

## Assistants

| Name | Brain path | Status | Owned projects |
| --- | --- | --- | --- |
| cantos | `.assistants/cantos/cantos.md` (health rules: `.assistants/cantos/north-star.md`) | Active | — |
| folio | `.assistants/folio/folio.md` | Active | — |
| lyren | `.assistants/lyren/lyren.md` | Active | — |
| pylon | `.assistants/pylon/pylon.md` | Active | — |

## Tools

| Name | Path | Owning assistant | Accessible by | What it does |
| --- | --- | --- | --- | --- |
| system_health_check.py | `tools/cantos/system_health_check.py` | cantos | all | Checks that files, links, hooks and harness copies agree. `--quick` at session start |
| session_log.py | `tools/cantos/session_log.py` | cantos | all | Writes and lists the session memory that every harness shares |
| scheduled_tick.py | `tools/cantos/scheduled_tick.py` | cantos | all | One scheduler for every recurring job. Add a row to `JOBS` |
| cloud_setup.sh | `tools/cantos/cloud_setup.sh` | cantos | all | Installs and starts Cantos on a Linux server |
| sync_agent_rules.py | `tools/cantos/sync_agent_rules.py` | cantos | all | Generates `.agents/rules/` for Antigravity |
| sync_codex_agents.py | `tools/cantos/sync_codex_agents.py` | cantos | all | Generates `.codex/agents/` from the sub-agents |
| emit_agent_rules.sh | `tools/cantos/emit_agent_rules.sh` | cantos | all | Codex start hook: loads rules and context |
| tmux_bridge_sync.py | `tools/cantos/tmux_bridge_sync.py` | cantos | all | Hook: copies session names to tmux panes |
| tmux_bridge_mcp_wrap.py | `tools/cantos/tmux_bridge_mcp_wrap.py` | cantos | all | Starts the tmux-bridge MCP server with current names |
| block_dangerous_git.py | `tools/cantos/block_dangerous_git.py` | cantos | all | Hook: stops git commands that destroy work |
| block_secret_reads.py | `tools/cantos/block_secret_reads.py` | cantos | all | Hook: stops commands that print a secrets file |
| git_cleanup.sh | `tools/cantos/git_cleanup.sh` | cantos | all | Retires merged worktrees and branches. Run with `--dry-run` first |
| file_usage_audit.py | `tools/cantos/file_usage_audit.py` | cantos | all | Shows which instruction files are never read (Claude Code transcripts) |
| test_file_usage_audit.py | `tools/cantos/test_file_usage_audit.py` | cantos | all | Tests for file_usage_audit.py |
| local_llm.py | `tools/cantos/local_llm.py` | cantos | all | Sends simple batch work to a local Ollama model |
| council_model.sh | `tools/cantos/council_model.sh` | cantos | all | Calls another model for the llm-council skill |
| flux.py | `tools/cantos/flux.py` | cantos | all | Image generation through NVIDIA NIM. Needs `tools/cantos/requirements.txt` |
| cite.py | `tools/folio/cite.py` | folio | folio | MLA 9 Works Cited as a Word file. Needs `tools/folio/requirements.txt` |
| serve.mjs | `tools/pylon/serve.mjs` | pylon | all | Local preview server |
| screenshot.mjs | `tools/pylon/screenshot.mjs` | pylon | all | Full-page Playwright screenshot |

## Workflows

| Name | Path | Owning assistant | Accessible by |
| --- | --- | --- | --- |
| first_run_setup | `workflows/cantos/first_run_setup.md` | cantos | cantos |
| archive_project | `workflows/cantos/archive_project.md` | cantos | all |
| audit_brain_files | `workflows/cantos/audit_brain_files.md` | cantos | cantos |
| create_assistant | `workflows/cantos/create_assistant.md` | cantos | cantos |
| create_sub_agent | `workflows/cantos/create_sub_agent.md` | cantos | all |
| local_llm_delegation | `workflows/cantos/local_llm_delegation.md` | cantos | all |
| loop_based_prompting | `workflows/cantos/loop_based_prompting.md` | cantos | all |
| monthly_model_review | `workflows/cantos/monthly_model_review.md` | cantos | cantos |
| system_audit | `workflows/cantos/system_audit.md` | cantos | all |
| system_wide_rename | `workflows/cantos/system_wide_rename.md` | cantos | all |
| analyze_writing_voice | `workflows/folio/analyze_writing_voice.md` | folio | folio |
| literature_scan | `workflows/folio/literature_scan.md` | folio | all |
| media_to_textbook | `workflows/folio/media_to_textbook.md` | folio | all |
| mla_citation_generator | `workflows/folio/mla_citation_generator.md` | folio | folio |
| source_research | `workflows/folio/source_research.md` | folio | folio |
| writing_review | `workflows/folio/writing_review.md` | folio | folio |
| weekly_briefing | `workflows/lyren/weekly_briefing.md` | lyren | all |
| consolidate_worktrees | `workflows/pylon/consolidate_worktrees.md` | pylon | all |
| design_website | `workflows/pylon/design_website.md` | pylon | all |
| export_public_repo | `workflows/pylon/export_public_repo.md` | pylon | all |

## Skills

Claude Code reads them in `.claude/skills/`. Codex and Antigravity reach the same folder through `.agents/skills`.

| Name | Path | Owning assistant | Accessible by | Consult when |
| --- | --- | --- | --- | --- |
| ai-detect | `.claude/skills/ai-detect/SKILL.md` | folio | all | Scanning a draft in GPTZero, with the user's consent, and listing suggested fixes |
| comparison-lab | `.claude/skills/comparison-lab/SKILL.md` | shared | all | The user wants a board of distinct, researched variants to pick from |
| content-strategy | `.claude/skills/content-strategy/SKILL.md` | shared | all | Planning marketing content: pillars, topic clusters, editorial calendar |
| copywriting | `.claude/skills/copywriting/SKILL.md` | shared | all | Writing marketing copy for a web page |
| crawl4ai | `.claude/skills/crawl4ai/SKILL.md` | shared | all | Turning a page or whole site into markdown or JSON |
| design-taste-frontend | `.claude/skills/design-taste-frontend/SKILL.md` | pylon | all | A React or Tailwind build wants a clean, neutral look |
| generate-daily-schedule | `.claude/skills/generate-daily-schedule/SKILL.md` | lyren | all | Turning commitments, tasks and free windows into a 15-minute schedule |
| impeccable | `.claude/skills/impeccable/SKILL.md` | pylon | all | Designing, critiquing, auditing or polishing a frontend |
| llm-council | `.claude/skills/llm-council/SKILL.md` | shared | all | One high-stakes decision needs seven advisors across several models |
| llm-writing | `.claude/skills/llm-writing/SKILL.md` | folio | all | Writing any document a person will read |
| local-llm | `.claude/skills/local-llm/SKILL.md` | shared | all | 10+ same-shape items or a document over 20 KB can go to local Ollama |
| localdisplay | `.claude/skills/localdisplay/SKILL.md` | shared | all | The user will hand-type text you produced, or edit it on a page |
| localsummary | `.claude/skills/localsummary/SKILL.md` | shared | all | Results or open choices need one visual page |
| marketing-ideas | `.claude/skills/marketing-ideas/SKILL.md` | shared | all | The user wants marketing or growth ideas for a product |
| motion-animations | `.claude/skills/motion-animations/SKILL.md` | pylon | all | Writing Motion (`motion/react`) code |
| motion-design | `.claude/skills/motion-design/SKILL.md` | shared | all | You need durations, easing or stagger numbers for UI motion |
| playwright-cli | `.claude/skills/playwright-cli/SKILL.md` | shared | all | Automating a browser or running Playwright tests |
| red-pen | `.claude/skills/red-pen/SKILL.md` | shared | all | Auditing finished work against a rubric the user supplies |
| remotion-video | `.claude/skills/remotion-video/SKILL.md` | shared | all | Making a video in code with Remotion |
| resm | `.claude/skills/resm/SKILL.md` | cantos | all | A session was cut off and work must resume |
| scene-construction | `.claude/skills/scene-construction/SKILL.md` | folio | all | Writing or judging a scene in narrative writing |
| skill-builder | `.claude/skills/skill-builder/SKILL.md` | cantos | all | Creating, optimizing or auditing a skill |
| social | `.claude/skills/social/SKILL.md` | shared | all | Planning or writing social posts, or triaging posts to reply to |
| svg-design | `.claude/skills/svg-design/SKILL.md` | pylon | all | Designing or editing an SVG logo, icon or graphic |
| ui-ux-pro-max | `.claude/skills/ui-ux-pro-max/SKILL.md` | pylon | all | You want searchable UI styles, palettes, fonts or stack guidelines |
| ux-heuristics | `.claude/skills/ux-heuristics/SKILL.md` | pylon | all | Reviewing usability against Nielsen's heuristics |
| video | `.claude/skills/video/SKILL.md` | shared | all | Choosing or prompting AI video tools, or clipping long video |
| wrap | `.claude/skills/wrap/SKILL.md` | cantos | all | Ending a session or landing its worktree |
| write-like-me | `.claude/skills/write-like-me/SKILL.md` | folio | all | Writing or rewriting in the user's own voice |
| writing-plans | `.claude/skills/writing-plans/SKILL.md` | pylon | all | A multi-step build needs a written plan first |

## Sub-agents

`Symlinked = Y`: callable by name. The name is the same in the file name, the frontmatter and `.claude/agents/`. Codex gets a generated copy in `.codex/agents/`. `Symlinked = N`: a prompt template, so paste its content into the brief.

| Name | Path | Owning assistant | Accessible by | Symlinked |
| --- | --- | --- | --- | --- |
| browser-agent | `.assistants/cantos/sub-agents/browser-agent.md` | cantos | all | Y |
| memory-gatherer | `.assistants/cantos/sub-agents/memory-gatherer.md` | cantos | cantos | N |
| rubric-critic | `.assistants/cantos/sub-agents/rubric-critic.md` | cantos | all | Y |
| system-audit-gatherer | `.assistants/cantos/sub-agents/system-audit-gatherer.md` | cantos | cantos | Y |
| system-audit-reasoner | `.assistants/cantos/sub-agents/system-audit-reasoner.md` | cantos | cantos | Y |
| ai-pattern-analyzer | `.assistants/folio/sub-agents/ai-pattern-analyzer.md` | folio | folio | Y |
| citation-reviewer | `.assistants/folio/sub-agents/citation-reviewer.md` | folio | folio | Y |
| writing-executor | `.assistants/folio/sub-agents/writing-executor.md` | folio | folio | Y |
| writing-researcher | `.assistants/folio/sub-agents/writing-researcher.md` | folio | folio | Y |
| writing-reviewer | `.assistants/folio/sub-agents/writing-reviewer.md` | folio | folio | Y |
| writing-style-analyzer | `.assistants/folio/sub-agents/writing-style-analyzer.md` | folio | folio | Y |
| calendar-blocker | `.assistants/lyren/sub-agents/calendar-blocker.md` | lyren | all | Y |
| week-planner | `.assistants/lyren/sub-agents/week-planner.md` | lyren | lyren | Y |
| website-builder | `.assistants/pylon/sub-agents/website-builder.md` | pylon | pylon | N |

## References

They load on demand. Use the "Consult when" column as the trigger.

| Name | Path | Consult when | Load mode | Primary user |
| --- | --- | --- | --- | --- |
| brain-file-architecture | `references/brain-file-architecture.md` | Deciding where a lesson goes; auditing an Auto-updates section | on-demand | all |
| browser-testing | `references/browser-testing.md` | Verifying any UI in a browser, or a UI test passes while the user sees a bug | on-demand | pylon |
| cantos-maintenance | `references/cantos-maintenance.md` | Editing an instruction file, writing a gate or metric, running an audit | on-demand | cantos |
| claude-code-foundations | `references/claude-code-foundations.md` | A question about how Claude Code loads skills, hooks, rules, settings or sub-agents | on-demand | cantos |
| cloud-setup | `references/cloud-setup.md` | Running Cantos on a server, from a phone, on a schedule, or through a hosted session | on-demand | all |
| doc-best-practices | `references/doc-best-practices.md` | Writing any instruction file (brain, skill, workflow, sub-agent, template) | on-demand | all |
| gotchas | `references/gotchas.md` | Before working with a listed tool or library (Codex, agy, tmux, git, Vercel, Cloudflare, Playwright, CSS, React, Next.js, npm), or when one fails oddly; search by heading | on-demand | all |
| harnesses | `references/harnesses.md` | Starting Cantos in a new harness, or a harness does not load a rule, skill, hook or sub-agent | on-demand | all |
| project-memory | `references/project-memory.md` | Starting a project or updating its Active Issues | on-demand | all |
| signs-of-ai-writing | `references/signs-of-ai-writing.md` | Explaining a detector flag or removing AI tells from a draft | on-demand | folio |
| stats-for-eval-studies | `references/stats-for-eval-studies.md` | Designing or analyzing a success-rate or pass-rate experiment | on-demand | folio |
| storage | `references/storage.md` | A job writes more than about 5 GB, disk is low, or a worktree is made in a large repo | on-demand | all |
| sub-agent-conventions | `references/sub-agent-conventions.md` | Before dispatching any sub-agent | on-demand | all |
| system-architecture | `references/system-architecture.md` | Learning or explaining how the pieces of Cantos fit together | on-demand | all |
| threshold-writing | `references/threshold-writing.md` | Designing or auditing a threshold, gate, health check, rubric or metric | on-demand | cantos |
| ui-anti-slop | `references/ui-anti-slop.md` | Any UI build, polish or redesign, or a slide deck | on-demand | pylon |
| ui-skill-routing | `references/ui-skill-routing.md` | Starting a UI task and choosing the skill | on-demand | pylon |
| wat-framework | `references/wat-framework.md` | Deciding between a skill, a workflow and a tool | on-demand | all |
| worktree-merge-cases | `references/worktree-merge-cases.md` | A merge, rebase or branch clean-up behaves unexpectedly; search by symptom | on-demand | pylon |
| writing-skill-routing | `references/writing-skill-routing.md` | Starting a writing task and choosing the skill or workflow | on-demand | folio |
| writing-voice | `references/writing-voice/` | Writing in the user's voice (profiles, samples, analysis) | on-demand | folio |

## Context

Facts about the user. They load in every session.

| Name | Path | Holds |
| --- | --- | --- |
| me | `context/me.md` | Identity, priorities, roles, timezone, and the first-run marker until setup is done |
| work | `context/work.md` | Schedule, tools, task schema, harnesses, connectors |
| recent-sessions | `context/recent-sessions.md` | The latest sessions in any harness. Generated, do not edit |

## Rules

`.claude/rules/` loads in every session, in every harness (`references/harnesses.md`).

| Name | Path | Governs |
| --- | --- | --- |
| communication-style | `.claude/rules/communication-style.md` | Plain messages, format, tone, how to ask |
| end-report | `.claude/rules/end-report.md` | The report that closes a response |
| sub-agents | `.claude/rules/sub-agents.md` | Where sub-agents live and how to dispatch them |
| tmux-bridge | `.claude/rules/tmux-bridge.md` | Messages between live sessions |
