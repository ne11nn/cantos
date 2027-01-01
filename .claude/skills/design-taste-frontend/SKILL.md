---
name: design-taste-frontend
description: Aesthetic pack for React and Tailwind UI with a clean neutral Vercel-style look, tuned by three dials (layout variance, motion, density). Use when a UI build has named that direction, or its project context.md has. One aesthetic skill per session. Not for reels, films or slides.
---

# Design Taste, Frontend

## 0. What wins
`references/ui-anti-slop.md` is the house ruleset for every UI task, and it wins where this file differs. A project brand doc with named tokens wins over both on color and font. For motion, nothing loops, pulses or floats only to look alive. This skill adds the stances below on top:
- No serif on dashboard or software UI.
- Aesthetic target is "Vercel-core meets Dribbble-clean": absolute neutral bases, single high-contrast accent, dial-driven variance (Section 1).

## 1. Dials
* DESIGN_VARIANCE: 8 (1=Perfect Symmetry, 10=Artsy Chaos)
* MOTION_INTENSITY: 6 (1=Static/No movement, 10=Cinematic/Magic Physics)
* VISUAL_DENSITY: 4 (1=Art Gallery/Airy, 10=Pilot Cockpit/Packed Data)

Start from 8, 6, 4 and move them to fit the brief. Section 5 says what each level means.

## 2. Architecture and conventions
The project's own stack and conventions come first. Where it has none:

* **Dependencies:** Check `package.json` before you import a library, and install it if it is missing.
* **Framework & Interactivity:** React or Next.js. Default to Server Components (`RSC`). 
    * **RSC safety:** Global state works only in Client Components. In Next.js, wrap providers in a `"use client"` component.
    * **Interactivity isolation:** Put interactive or animated UI in its own leaf component with `'use client'` at the top. Server Components render static layout only.
* **State Management:** Use local `useState`/`useReducer` for isolated UI. Use global state strictly for deep prop-drilling avoidance.
* Styling, viewport, grid, icon and emoji rules: `references/ui-anti-slop.md` sections 3, 7 and 8.

## 3. How the dials change the house rules
The typography, color, layout, card, state and form rules are in `references/ui-anti-slop.md` §1-5. Apply them via the dial values in Section 1: when a dial raises variance/density/motion, push those anti-slop rules harder (e.g. `VISUAL_DENSITY > 7` → the §2 "cards only when elevation communicates hierarchy" rule becomes "no card containers at all, use 1px dividers").

## 4. Techniques
Use one where it does a job in the design (`references/ui-anti-slop.md` section 4), not as a set to complete:
* **"Liquid Glass" Refraction:** When glassmorphism is needed, go beyond `backdrop-blur`. Add a 1px inner border (`border-white/10`) and a subtle inner shadow (`shadow-[inset_0_1px_0_rgba(255,255,255,0.1)]`) to simulate physical edge refraction.
* **Magnetic buttons:** A button that pulls slightly toward the cursor. Drive it with Framer Motion's `useMotionValue` and `useTransform`, not React `useState`, which re-renders on every pointer move.
* **Layout transitions:** Use Framer Motion's `layout` and `layoutId` props for smooth re-ordering, resizing, and shared element transitions across state changes.
* **Staggered entry:** For `staggerChildren`, the parent (`variants`) and children must be in the same Client Component tree. If data is fetched asynchronously, pass the data as props into a centralized Parent Motion wrapper.

## 5. Dial definitions

### DESIGN_VARIANCE (Level 1-10)
* **1-3 (Predictable):** Flexbox `justify-center`, strict 12-column symmetrical grids, equal paddings.
* **4-7 (Offset):** Use `margin-top: -2rem` overlapping, varied image aspect ratios (e.g., 4:3 next to 16:9), left-aligned headers over center-aligned data.
* **8-10 (Asymmetric):** Masonry layouts, CSS Grid with fractional units (e.g., `grid-template-columns: 2fr 1fr 1fr`), massive empty zones (`padding-left: 20vw`). 

### MOTION_INTENSITY (Level 1-10)
* **1-3 (Static):** No automatic animations. CSS `:hover` and `:active` states only.
* **4-7 (Fluid CSS):** Use `transition: transform 0.3s, opacity 0.3s` with `cubic-bezier(0.16, 1, 0.3, 1)`. Use `animation-delay` cascades for load-ins. Animate `transform` and `opacity`. Use `will-change: transform` sparingly.
* **8-10 (Advanced Choreography):** Complex scroll-triggered reveals or parallax. Use Framer Motion hooks, not `window.addEventListener('scroll')`.

### VISUAL_DENSITY (Level 1-10)
* **1-3 (Art Gallery Mode):** Lots of white space. Huge section gaps. Everything feels very expensive and clean.
* **4-7 (Daily App Mode):** Normal spacing for standard web apps.
* **8-10 (Cockpit Mode):** Tiny paddings. No card boxes; just 1px lines to separate data. Everything is packed. Use monospace (`font-mono`) for all numbers.

## 6. Idea list
Named concepts to choose from when a design needs one memorable move. One hero moment per screen, and it must do a job. Default to Framer Motion for UI. Use GSAP or ThreeJS only for isolated full-page scrolltelling or a canvas, with `useEffect` cleanup, and never mix them with Framer Motion in one component tree.

### Hero
* Instead of centered text over a dark image, try an asymmetric hero: text cleanly aligned to the left or right. The background should feature a high-quality, relevant image with a subtle stylistic fade (darkening or lightening gracefully into the background color depending on if it is Light or Dark mode).

### Navigation & menus
* **Mac OS Dock Magnification:** Nav-bar at the edge; icons scale fluidly on hover.
* **Gooey Menu:** Sub-items detach from the main button like a viscous liquid.
* **Dynamic Island:** A pill-shaped UI component that morphs to show status/alerts.
* **Contextual Radial Menu:** A circular menu expanding exactly at the click coordinates.
* **Floating Speed Dial:** A FAB that springs out into a curved line of secondary actions.
* **Mega Menu Reveal:** Full-screen dropdowns that stagger-fade complex content.

### Layout & Grids
* **Bento Grid:** Asymmetric, tile-based grouping (e.g., Apple Control Center).
* **Masonry Layout:** Staggered grid without fixed row heights (e.g., Pinterest).
* **Split Screen Scroll:** Two screen halves sliding in opposite directions on scroll.
* **Curtain Reveal:** A Hero section parting in the middle like a curtain on scroll.

### Cards & Containers
* **Parallax Tilt Card:** A 3D-tilting card tracking the mouse coordinates.
* **Spotlight Border Card:** Card borders that illuminate dynamically under the cursor.
* **Glassmorphism Panel:** True frosted glass with inner refraction borders.
* **Holographic Foil Card:** Iridescent, rainbow light reflections shifting on hover.
* **Tinder Swipe Stack:** A physical stack of cards the user can swipe away.
* **Morphing Modal:** A button that seamlessly expands into its own full-screen dialog container.

### Scroll-Animations
* **Sticky Scroll Stack:** Cards that stick to the top and physically stack over each other.
* **Horizontal Scroll Hijack:** Vertical scroll translates into a smooth horizontal gallery pan.
* **Locomotive Scroll Sequence:** Video/3D sequences where framerate is tied directly to the scrollbar.
* **Zoom Parallax:** A central background image zooming in/out seamlessly as you scroll.
* **Scroll Progress Path:** SVG vector lines or routes that draw themselves as the user scrolls.
* **Liquid Swipe Transition:** Page transitions that wipe the screen like a viscous liquid.

### Galleries & Media
* **Dome Gallery:** A 3D gallery feeling like a panoramic dome.
* **Coverflow Carousel:** 3D carousel with the center focused and edges angled back.
* **Drag-to-Pan Grid:** A boundless grid you can freely drag in any compass direction.
* **Accordion Image Slider:** Narrow vertical/horizontal image strips that expand fully on hover.
* **Hover Image Trail:** The mouse leaves a trail of popping/fading images behind it.

### Typography & Text
* **Text Mask Reveal:** Massive typography acting as a transparent window to a video background.
* **Text Scramble Effect:** Matrix-style character decoding on load or hover.
* **Kinetic Typography Grid:** A grid of letters dodging or rotating away from the cursor.

### Micro-Interactions & Effects
* **Liquid Pull-to-Refresh:** Mobile reload indicators acting like detaching water droplets.
* **Skeleton Shimmer:** Shifting light reflections moving across placeholder boxes.
* **Directional Hover Aware Button:** Hover fill entering from the exact side the mouse entered.
* **Ripple Click Effect:** Visual waves rippling precisely from the click coordinates.
* **Animated SVG Line Drawing:** Vectors that draw their own contours in real-time.
* **Lens Blur Depth:** Dynamic focus blurring background UI layers to highlight a foreground action.
