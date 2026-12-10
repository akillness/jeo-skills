# Upstream Provenance: `machina-exm/machinas-ugc-studio`

- **Repository**: <https://github.com/machina-exm/machinas-ugc-studio>
- **Pinned Commit**: `833432c482de050abb2893d619319767e9c3bbab` (`2026-12-07`)
- **License**: `MIT`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Clone & configure: `git clone https://github.com/machina-exm/machinas-ugc-studio.git && cp .env.example .env`
- Studio setup & launch: `bun run setup` (`bun install && cd apps/studio && bun install && bun run build`) then `bun run dev` (`http://127.0.0.1:7777`)
- Upstream skills CLI: `npx skills@latest add machina-exm/machinas-ugc-studio`

## Key Architecture & Concepts

- **Local-First Studio (`apps/studio/` + `src/`)**: React 19 + Vite UI backed by Bun 1.2+, SQLite, and FFmpeg covering Research, Script, Images, Clips, Audio, and Montage on loopback `127.0.0.1:7777`.
- **4 Upstream Agent Skills (`skills/`)**: `ugc-teardown` (audio+vision ad teardown cards), `ugc-ref-prompt` (text-only original creator/product prompts `< 2,000` chars), `ugc-scriptwriter` (`3 Hooks x 1 Body x 2 CTAs` testing matrices), and `ugc-montage` (`<= 0.35s` silence trims, `-14 LUFS`, native captions).
- **Model & Scraper Integrations**: Apify scrapers for TikTok/Instagram/Pinterest and VidLab API (`VidLab 1.5`, `Vidra 3.0`, `Seedance 2.5`, `Kling`, `@Audio1` voice lock, `MiniMax Speech 2.8`, `Suno V6`).
- **Boundaries**: Never print `VIDLAB_API_KEY`/`APIFY_TOKEN`, never copy real faces, warn on paid API credits, and gate installs, paid generations, and remote `STUDIO_ALLOW_HOST` exposure with explicit user confirmation.
