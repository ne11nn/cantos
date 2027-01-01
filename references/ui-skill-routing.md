# UI Skill Routing

pylon consults this before any UI task. Use one aesthetic skill, one workflow driver and one motion engine at most. "Use the UI skills" means route per this table, never bulk-invoke the whole pile, because the aesthetic skills issue contradictory mandates.

Load mode: on-demand.

## Decision table

| Task type | Primary (drives) | Support | Notes |
|-----------|------------------|---------|-------|
| New UI build from scratch | `impeccable` for a full build with a direction gate; `frontend-design` (an Anthropic plugin skill, not shipped here) for a single page or a quick build, when it is in the session's skill list | one aesthetic skill only if a direction is named | `ui-ux-pro-max` is optional up front for palette, style and stack ideas. If the project has a brand doc, that doc sets the look. |
| Polish / harden existing build | `impeccable` (polish/harden) | none | Impeccable's strongest native lane. |
| Redesign a shipped site | `impeccable` | one aesthetic skill as the target look; `ux-heuristics` if usability is in scope | |
| Tactical fix (spacing/color/hierarchy) | no skill: edit directly against `ui-anti-slop.md` | `ux-heuristics` if the cause is unclear | Do not escalate to an aesthetic skill for a localized fix. |
| Usability / heuristic audit | `ux-heuristics` | none | Pure audit; no aesthetic skill. |
| Motion / scroll choreography | `motion-animations` | `motion-design` for a starting number | Pick exactly one motion engine. |
| Logo, icon, or brand mark | `svg-design` | one aesthetic skill only if a direction is named | The logo-design engine, and it must load BEFORE the first mark is drawn, never as a review pass. Carries the ideation process (domain mining, literal→abstract→unexpected branching, forced category diversity, industry-cliche rejection) and a Logo File Checklist — monochrome, dark-ground, viewBox tightness — that no build gate can see. |
| Video made in code | `remotion-video` | `motion-design` | |
| Several directions to choose between | `comparison-lab` | `localsummary` to show finished work | Ask for a pick before you build the winner. |
| Slide deck | no skill | `references/ui-anti-slop.md`, Decks and slides | |

## Aesthetic-skill selection

At most one per session: `design-taste-frontend` (Vercel-core React, dial-driven, Framer) or `frontend-design` when it is in the session's skill list. Pick by named direction. When no direction is named, read the intended aesthetic from `projects/<name>/context.md`.

`ux-heuristics` and `motion-animations` (within the Framer path) never conflict with the primary, so either can be added.

## Every UI task

Obeys `references/ui-anti-slop.md` regardless of which skills route in.

A UI task type missing from this table is a gap in the table. Grep `.claude/skills/` for it, use what you find, and add the row in the same session.
