---
name: "Ten-Story Spire RPG"
description: "A classic 2D pixel-art top-down RPG interface system with warm stone, natural wood, desaturated moss green, amber lantern light, dark charcoal panels, and cream typography."
---

## Overview

The **Ten-Story Spire RPG** design system powers an atmospheric, mystery-driven 2D top-down RPG simulation set inside an enigmatic ten-floor building. The interface evokes the tactile craft of classic 16-bit and modern indie pixel-art RPGs—grounded, restrained, and legible—while avoiding dark horror tropes, neon sci-fi glow, or modern web dashboard conventions.

- **Personality:** Mysterious, composed, tactile, and quietly tense.
- **Target Audience:** Players of classic turn-based and narrative indie RPGs on 16:9 desktop displays (1920 × 1080).
- **Design Style:** Classic 2D Pixel-Art RPG UI with crisp stepped borders, warm lantern-lit stone and wood framing, dark charcoal HUD panels, and high-contrast cream typography.

## Colors

The palette balances warm architectural tones (stone, beige, natural wood, desaturated moss green, and amber lantern light) against subtle dark charcoal HUD surfaces (`#141311`, `#1C1B19`, `#201F1D`) and cream-colored text (`#E6E2DE`, `#D5C4B0`) for effortless readability.

- **Primary (Warm Amber Lantern):** `#FDBA54` / `#D99B38` — reserved for active turn indicators, player selection frames, interactive focus states, and key floor markers.
- **Secondary (Desaturated Moss Green):** `#B0CEB7` / `#3A5442` — used for allied/cooperative status, healthy vitality bars, and calm environmental accents.
- **Tertiary (Natural Wood & Stone):** `#E6BEA9` / `#765846` — used for structural dividers, wooden/stone trim, and neutral character badges.
- **Surface (Dark Charcoal):** `#141311` to `#2B2A28` — matte, non-translucent charcoal panels that frame the pixel-art game world without competing with it.

```yaml
colors:
  accent: "#D99B38"
  amber-glow: "#FDBA54"
  moss-green: "#3A5442"
  warm-stone: "#D5C4B0"
  natural-wood: "#6B4E3D"
  light:
    primary: "#815500"
    on-primary: "#FFFFFF"
    primary-container: "#D99B38"
    on-primary-container: "#543600"
    secondary: "#4A6452"
    on-secondary: "#FFFFFF"
    secondary-container: "#C9E7CF"
    on-secondary-container: "#4E6956"
    tertiary: "#765846"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#C49F8B"
    on-tertiary-container: "#503627"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#FDF8F5"
    on-background: "#1C1B19"
    surface: "#FDF8F5"
    surface-dim: "#DDD9D6"
    surface-bright: "#FDF8F5"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F7F3EF"
    surface-container: "#F2EDE9"
    surface-container-high: "#ECE7E4"
    surface-container-highest: "#E6E2DE"
    on-surface: "#1C1B19"
    surface-variant: "#F2E0CB"
    on-surface-variant: "#504536"
    outline: "#837564"
    outline-variant: "#D5C4B0"
    inverse-surface: "#31302E"
    inverse-on-surface: "#F4F0EC"
    inverse-primary: "#FDBA54"
    shadow: "#000000"
    scrim: "#000000"
  dark:
    primary: "#FDBA54"
    on-primary: "#452B00"
    primary-container: "#D99B38"
    on-primary-container: "#543600"
    secondary: "#B0CEB7"
    on-secondary: "#1C3625"
    secondary-container: "#354F3D"
    on-secondary-container: "#A2BFA9"
    tertiary: "#E6BEA9"
    on-tertiary: "#432B1C"
    tertiary-container: "#C49F8B"
    on-tertiary-container: "#503627"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
    background: "#141311"
    on-background: "#E6E2DE"
    surface: "#141311"
    surface-dim: "#141311"
    surface-bright: "#3A3937"
    surface-container-lowest: "#0F0E0C"
    surface-container-low: "#1C1B19"
    surface-container: "#201F1D"
    surface-container-high: "#2B2A28"
    surface-container-highest: "#363532"
    on-surface: "#E6E2DE"
    surface-variant: "#504536"
    on-surface-variant: "#D5C4B0"
    outline: "#9D8E7D"
    outline-variant: "#504536"
    inverse-surface: "#E6E2DE"
    inverse-on-surface: "#31302E"
    inverse-primary: "#815500"
    shadow: "#000000"
    scrim: "#000000"
```

## Typography

A three-role pairing balances authentic retro pixel character with crisp dialogue legibility:
- **Silkscreen** (`headline`, `label`) delivers sharp pixel-grid headers, character nameplates, floor indicators, and menu actions.
- **Proza Libre** (`body`, `title`) ensures long-form dialogue, challenge rules, and event logs remain effortless to read at a glance.
- **PT Mono** (`mono`) formats turn counters, floor ratios (`FLOOR 03 / 10`), and HP/status figures with `tabular-nums`.

```yaml
typography:
  display-lg:
    fontFamily: "Silkscreen"
    fontSize: 44px
    fontWeight: 700
    lineHeight: 48px
    letterSpacing: 1px
  display-lg-mobile:
    fontFamily: "Silkscreen"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: 0.5px
  headline-lg:
    fontFamily: "Silkscreen"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 30px
    letterSpacing: 0.5px
  headline-md:
    fontFamily: "Silkscreen"
    fontSize: 18px
    fontWeight: 700
    lineHeight: 24px
    letterSpacing: 0.25px
  title-lg:
    fontFamily: "Silkscreen"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0.25px
  title-md:
    fontFamily: "Proza Libre"
    fontSize: 16px
    fontWeight: 700
    lineHeight: 22px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Proza Libre"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Proza Libre"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Proza Libre"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Silkscreen"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0.5px
  label-md:
    fontFamily: "Silkscreen"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0.5px
  label-sm:
    fontFamily: "PT Mono"
    fontSize: 12px
    fontWeight: 700
    lineHeight: 14px
    letterSpacing: 0.5px
  mono-md:
    fontFamily: "PT Mono"
    fontSize: 14px
    fontWeight: 700
    lineHeight: 18px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "PT Mono"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

Designed for a **16:9 desktop viewport (1920 × 1080 / 1280 × 720+)**. The game world occupies the dominant center-left stage (~72% of viewport width) with a fixed room camera, framed by a slim top HUD bar and a right-hand party & event rail (~28% width). All spacing follows a strict 4px/8px pixel grid.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 48px
  page-margin: 16px
```

## Elevation & Depth

Hierarchy is achieved through **pixel-beveled borders and tonal charcoal stepping** rather than blur or soft shadows:
- Panels sit on `surface-container` (`#201F1D`) or `surface-container-low` (`#1C1B19`) with a crisp `2px` `outline-variant` (`#504536`) border and a hard `4px` offset shadow in `surface-container-lowest` (`#0F0E0C`).
- Active/selected elements (dialogue choices, player character card) switch to a `2px` `primary` (`#FDBA54`) border with a subtle warm amber corner accent.

## Shapes

Sharp, pixel-accurate geometry (`0px` to `2px` radius) reinforces the classic 2D RPG aesthetic. Avoid pill buttons or large rounded cards.

```yaml
rounded:
  sm: 0px
  DEFAULT: 2px
  md: 2px
  lg: 4px
  xl: 4px
  full: 9999px
```

## Motion & Micro-interaction

UI transitions are immediate and mechanical, matching retro RPG cursor snaps.

```yaml
motion:
  state-change:
    duration: 80ms
    delay: 0ms
    timingFunction: steps(2, end)
  surface-enter:
    duration: 160ms
    delay: 0ms
    timingFunction: ease-out
  surface-exit:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-in
```

## Voice & Content Strategy

- **Tone:** Grounded, observant, and atmospheric. Copy reads like a classic mystery RPG—concise, evocative, and free of modern web jargon.
- **Capitalisation:** `Silkscreen` UI labels, floor indicators, and action buttons use uppercase or title case; dialogue and event logs use natural sentence case.
- **Terminology:** Floors are `FLOOR 03 / 10`; turns are `TURN 14`; characters are identified by name and role.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`

## Do's and Don'ts

- **DO** use crisp pixel-art sprites and framed square/rectangular pixel portraits for all four characters.
- **DO** keep the game world room as the primary visual focal point with a fixed top-down camera.
- **DO** use `tabular-nums` for floor numbers, turn counters, and vitality values.
- **DON'T** use gradients, glassmorphism, `backdrop-blur`, or neon colors.
- **DON'T** use circular avatars, geometric placeholder circles, or chat-bubble messaging layouts.
- **DON'T** crowd the gameplay canvas with SaaS dashboard cards or administrative tables.
