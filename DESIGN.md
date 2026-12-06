# Samurai: design direction

Read this before changing the UI. It follows the antislop rule set (antislop.ai.id): plain structure first, direction from this file.

## Character
A quiet, dark workspace for cutting clips. The tone comes from the landing artwork: ink black, dusk crimson, a pale moon. Nothing glows.

## Color (R-29: two core colors plus one accent)
| Role | Value | Reason |
| --- | --- | --- |
| Ground | `#0f0d0e` to `#211b1d` | Warm near-black that sits under the red artwork without looking blue |
| Text | `#f2ece4`, `#b7aaa5`, `#857774` | Cream-leaning white; secondary and muted steps keep 4.5:1 on the ground |
| Accent | `#d8402f` (hover `#e8553f`) | The crimson of the sky. Used for the one primary action per view, active menu, focus |
| Cream | `#e6cf9f` | Moon color. Secondary emphasis (timestamps, hook tags) |
| Status | green `#34d399`, red `#f87171`, amber | Meaning only: success, error, warning |

No gradients on UI surfaces. The landing shade is a contrast layer over the photo, not decoration.

## Type (R-06)
Inter for UI. Outfit only for the wordmark and landing headline. No monospace headings, no tracked uppercase labels. Monospace stays for timestamps and code.

## Shape (R-11, R-12, R-13)
Radii vary on purpose: 3px for tags and small marks, 6px for controls, 10px for cards and dialogs. Pills only for status dots. Shadows are for floating layers (dialogs, menus). Neon glow was removed from surfaces; only the primary button keeps a soft shadow.

## Copy (R-02, R-16)
Plain verbs, no em dashes, no hype words, no invented numbers. Labels are sentence case.

## Rules kept from the original
Video preview and render frames have square corners so the preview matches the exported clip.
