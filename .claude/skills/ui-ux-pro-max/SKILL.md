---
name: ui-ux-pro-max
description: "Searchable local database of UI styles, palettes, font pairings, chart types, landing-page structures and per-stack guidelines (React, Vue, Svelte, SwiftUI, Flutter). Optional idea source while planning a UI. It does not drive a build (impeccable does)."
---
# UI/UX Pro Max

An optional idea source. The project's brand doc and `references/ui-anti-slop.md` win over anything it returns, including its fonts, palettes and icon sets. Results are keyword matches against stock templates, so read them as raw options. A plausible query can still return the wrong page type, palette or fonts for the product.

Whatever a template shows, `references/ui-anti-slop.md` section 1 decides capitals and label styles.

## Search

Run from the repo root:

```bash
python3 .claude/skills/ui-ux-pro-max/scripts/search.py "<keywords>" --domain <domain> [-n <max_results>]
python3 .claude/skills/ui-ux-pro-max/scripts/search.py "<keywords>" --stack <stack>
```

| Domain | Holds |
|--------|-------|
| `product` | Style recommendations by product type (SaaS, portfolio, healthcare, service) |
| `style` | UI styles and effects (minimalism, brutalism, dark mode) |
| `typography` | Font pairings by mood |
| `color` | Palettes by product type |
| `landing` | Page structures and CTA placement |
| `chart` | Chart types and libraries by data type |
| `ux` | Best practices and anti-patterns (accessibility, z-index, loading) |
| `icons` | Icon suggestions by meaning |
| `react` | React and Next.js performance (waterfalls, bundles, memo) |
| `web` | Web interface guidelines (aria, focus, keyboard, virtualize) |

Stacks: `html-tailwind`, `react`, `nextjs`, `astro`, `vue`, `nuxtjs`, `nuxt-ui`, `svelte`, `swiftui`, `react-native`, `flutter`, `shadcn`, `jetpack-compose`.

`--design-system` combines five domains into one recommendation (`-f markdown` for a readable form). It is useful for a project with no brand doc yet. Do not use `--persist`: it writes a second source of truth beside the project's brand doc.
