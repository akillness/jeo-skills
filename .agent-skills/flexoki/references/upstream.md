# Upstream Provenance: `kepano/flexoki`

- **Repository**: <https://github.com/kepano/flexoki>
- **Homepage**: <https://stephango.com/flexoki>
- **Branch**: `main`
- **Pinned Commit**: `8d723bac4a9ac46adfdf99d42155286977aac72a` (`2026-03-07T20:27:36Z`)
- **Pinned At**: `2026-12-23`
- **Verified License**: `MIT` (`LICENSE` and `zed/LICENSE`)

## Palette Structure (`css/flexoki.css`)

- Base: `--flexoki-black` (`#100F0F`), `--flexoki-paper` (`#FFFCF0`), and neutral ramp `50`–`950` (`#F2F0E5` down to `#1C1B1A`).
- Eight accent ramps (`50`–`950` steps): `red`, `orange`, `yellow`, `green`, `cyan`, `blue`, `purple`, `magenta`.

## Official Ports & Generator

- Includes ports for Alacritty, Chrome, Discord, Drafts, fish, Helix, IntelliJ, iTerm2, Kitty, Konsole, Lite XL, macOS Terminal, Slack, tmux, VS Code, Vim, Warp, Waybar, Zed, plus CSS (`css/flexoki.css`). Ghostty ships Flexoki built-in.
- `_generators/` uses TypeScript + `ts-node` (`npm i && npm run build`) to generate derived outputs.

## Security Notes

- Audited via GitHub API on `2026-12-23`; zero IOCs, zero Unicode tag/BiDi characters, zero native binaries.

## Sibling Routing

- Full semantic token & component governance -> `design-system`
- Tailwind/JSX background patterns -> `pattern-craft`
- General palette/style lookup -> `ui-ux-pro-max`
