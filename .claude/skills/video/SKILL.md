---
name: video
description: "AI video tools for footage that code cannot draw (Flow, Veo, Runway, Kling, HeyGen), and long video into clips. Not for video made in code (remotion-video). Triggers: 'AI video', 'AI avatar'."
metadata:
  version: 2.0.1
---

# Video

AI video tools: which to use, and how to prompt them. A video built in code belongs to `.claude/skills/remotion-video/SKILL.md`.

Read the project's `context.md` first. Ask only what it does not answer and the video depends on. Never use generative video for a product's own interface, because it invents details: record the screen instead. Say that a person is AI-made where a viewer could take them for a real customer or employee.

## Choose the approach

| Approach | Best for | Tools |
|----------|----------|-------|
| Code | Templated, data-driven or batch video, anything with readable text | Remotion |
| AI generation | B-roll, hero shots, scenes you cannot film | Google Flow (Veo), Runway, Kling, Seedance |
| AI avatar | A presenter without filming, many languages | HeyGen, Synthesia |
| Editing | Long recordings into short clips | Descript, Opus Clip, CapCut |

## AI generation

Ask which tool the user already pays for, and use that one first. Check its terms before commercial use. Never buy credits without the user's yes.

Model names, lengths and prices change every few months. Check the vendor's page before you recommend another tool or quote a limit. OpenAI's Sora is closed (the app on 26 April 2026, the API on 24 September 2026, from OpenAI's help page).

What each is known for: Veo for realism with sound, Runway for motion control and consistency inside a shot, Kling for longer takes, Hailuo for one character across shots, Hunyuan Video and Wan for self-hosting with open weights.

A good prompt names subject, action, camera, style and mood. Do not ask a model for readable text: add text in code afterwards. Prompt patterns, camera terms and per-model tips: [references/ai-video-prompting.md](references/ai-video-prompting.md).

Use stock footage for recognizable real places. Use a real capture for a product screen.

## AI avatars

HeyGen has an official MCP server, so an agent can call it directly. Synthesia suits corporate training. Check [heygen.com/pricing](https://www.heygen.com/pricing) for current plans. An avatar suits recurring or multilingual explainers. For founder content, film the person. For a product walkthrough, record the screen.

## Editing and formats

- Descript edits a recording by its transcript. Opus Clip pulls candidate clips from a long video. CapCut adds captions.
- 9:16 for social, 16:9 for YouTube and sites, 1:1 or 4:5 for feeds.
- Add captions where the viewer may have no sound, unless the project's style file says otherwise.

<!-- From Corey Haines' marketing skills, MIT (.claude/skills/MARKETING_SKILLS_LICENSE), shortened for Cantos. -->
