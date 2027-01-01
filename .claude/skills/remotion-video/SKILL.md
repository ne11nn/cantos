---
name: remotion-video
description: "Making a video in code with Remotion (React): reel, data-driven or batch video, tutorial, 3D clip, and the traps that fail silently. Not for AI-generated footage (video) or web UI animation (motion-animations). Triggers: 'Remotion', 'programmatic video', 'video in code'."
---

# Remotion video

Before the first frame, settle what the motion is for (`references/ui-anti-slop.md` section 4) and take colours, type and logo from the project's own brand doc. For durations and easing, use the number tables in `.claude/skills/motion-design/SKILL.md`. For footage that code cannot draw, use `.claude/skills/video/SKILL.md`. If the repo already has a Remotion project, reuse it before you start a new one.

API reference: https://www.remotion.dev/docs

## Rendering

- For a long render, bundle once, render frame ranges in the background, join them with ffmpeg, and delete the bundle after. Each `npx remotion still` call makes its own bundle in the temp folder, which can be hundreds of megabytes, so bundle once for many stills too.
- Start with stills or `--scale=0.5`. Look at frames before you commit to a full render.
- `--gl` matters only for WebGL (`@remotion/three`). Use `angle` on a Mac, `angle-egl` on a Linux machine with a GPU, and `swangle` on Linux without one, where it is slow. `angle` leaks memory on long renders, so split them.
- Give each video its own entry file. One module that throws in the shared `Root.tsx` stops every render.

## Traps that produce a wrong frame and no error

- **Frames are the only clock.** Drive everything from `useCurrentFrame()`. No CSS transitions, timers, `Math.random()` or state that carries over from the frame before.
- **Inside a `<Sequence>`, `useCurrentFrame()` counts from the sequence's start**, not from the start of the video.
- **Clamp `interpolate`.** Set `extrapolateLeft` and `extrapolateRight` to `"clamp"`, or a value keeps going past its range. Clamp a hand-written progress value the same way.
- **Do not chase a target** (`position += (target - position) * 0.1`). It depends on the frame before and never arrives, so the camera shakes. Compute the position from the frame.
- **Take scene lengths from the audio.** Measure each clip and derive the frame counts from it in one config file that the scenes and the audio both read.
- **Mount only the 3D scenes near the current frame.** Chrome limits the number of WebGL contexts, and too many `ThreeCanvas` elements give `Error creating WebGL context`.
- **Grid data drawn in 3D turns 90 degrees** if you map rows to x. Column is x, row is y, and y is flipped.
- **Use `<OffthreadVideo>`** for video inside a render, and `useOffthreadVideoTexture()` for video on a 3D surface. Load files with `staticFile()` from `public/`.
- **Load fonts before the first frame** (`@remotion/google-fonts`, or a local font with `delayRender`).

Remotion is free for individuals and small teams, and a company above its size limit needs a licence: https://www.remotion.dev/license
