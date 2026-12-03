---
name: "astryx-ui"
description: "Use when Sean builds a React web app, website, dashboard, launcher, admin page, or a game's web pages (store page, account, leaderboard, settings, landing page) and wants it to look polished fast: Meta's Astryx design system (150+ components, 7 themes, page templates, agent CLI). Says when to use it and when not (Lovable apps, Godot/Wii U/canvas game screens)."
---

# Astryx UI (Meta's open-source design system)

Source: github.com/meta/astryx (MIT, Beta, 34k stars; docs astryx.atmeta.com, live demos in its Storybook and Sandbox). Grew inside Meta over 8 years: 150+ accessible components, 7 themes (neutral, butter, chocolate, matcha, stone, gothic, y2k), dark mode, page templates, and a CLI built for agents. Checked 2026-12-03 with CLI 0.7.17.

## Already installed in every cloud session
The setup script installs Meta's official plugin (`astryx@astryx`, whose skill holds the exact workflow) and the `astryx` CLI globally. If `astryx` is missing: `npm i -g @astryxdesign/cli`.

## When to use it
- New React web apps and sites Claude builds itself (Vite or Next.js): tools, dashboards, a game's website, launchers, admin panels, forms, settings, account pages.
- Needs **React 19+**. Install: `@astryxdesign/core @astryxdesign/theme-<name> @stylexjs/stylex` plus `-D @astryxdesign/cli`, then `astryx init` (writes its guide into AGENTS.md/CLAUDE.md).

## When NOT to use it
- **Lovable apps (TilePro and others):** Lovable is built on shadcn/ui + Tailwind; keep that stack unless Sean asks to switch (use lovable-feature-prompt).
- **In-game screens** for Godot, Unreal, Unity, Roblox, Wii U homebrew, or canvas/Three.js games: they don't use React components. Use the engine's own UI (and ui-ux-pro-max / anti-ai-slop for the look). Astryx can still be the reference for layout and spacing.
- An existing app on another UI kit: don't mix kits.

## The workflow (from Meta's skill)
1. `astryx build "<what the page is for>"`: names the closest template and the parts it lacks.
2. `astryx template <name> --type page <path>`: scaffold it; keep its layout and spacing; replace the content.
3. `astryx component <Name>` before using a component; `astryx search '<need>'` for anything else; `astryx docs <topic>` for theming.
4. Naming: buttons, badges, tabs take text in `label`; booleans start with `is`/`has`; inputs take `value` + `onChange`.
5. Before delivering: no raw div/span, no custom .css, no hard-coded hex or px; use components and tokens. Build the project, screenshot it on a phone width and desktop (Playwright), and show Sean the screenshots or a live link.

## Make it Sean's
Pick a theme, then override CSS variables for brand colors (it's a theme, not a fork). For a game site, match the game's palette and font; run anti-ai-slop and design-dna if he shares a look he likes.
