# Remotion Best Practices Upstream Reference

- **Repository**: <https://github.com/remotion-dev/skills>
- **Pinned Commit**: `5aa7ec5dea3e3f8dcb97345393b05a4f43648e1a` (`2026-12-14`, `@remotion/skills` `v4.0.550`)
- **License**: `NOASSERTION` — no root `LICENSE` file in `remotion-dev/skills`; `package.json` points to `remotion-dev/remotion/tree/main/packages/skills`, governed by the **dual-tier Remotion License** (<https://www.remotion.dev/docs/license.md>): free for individuals, non-profits, evaluation, or for-profit organizations with up to 3 employees; commercial Company License required for for-profit organizations with more than 3 employees.
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Scaffold a new project with official skills: `npx create-video@latest --skills` (or `npx create-video@latest --yes --blank --no-tailwind my-video`)
- Install official skills inside a Remotion project: `npx remotion skills add`
- Install official skills without a project: `npx skills add remotion-dev/skills` or `gh skill install remotion-dev/skills`
- Preview in Studio: `npx remotion studio` (or `npx remotion studio --no-open` when opening the printed URL in an in-app browser)
- List compositions and render: `npx remotion compositions` then `npx remotion render [composition-id] out/video.mp4`

## Key Architecture & Boundaries

- **Skill Naming**: Named `remotion-best-practices` in `jeo-skills` so it does not collide with or overwrite any local non-catalog `~/.agents/skills/remotion` Stitch walkthrough skill.
- **Official Skill Domains**: Routes across `remotion-create`, `remotion-markup`, `remotion-interactivity`, `remotion-captions`, `remotion-maps`, `remotion-elements`, `remotion-multimedia`, `remotion-studio`, `remotion-render`, `remotion-saas`, `remotion-upgrade`, and `remotion-license`.
- **No Vendored Upstream Source**: Only original operator documentation, compact rule summaries, and audited SHA-256 digests in `references/source.json` are stored in `jeo-skills`.
- **Catalog Boundaries**:
  - Use **`remotion-best-practices`** for general Remotion React video authoring, compositions, timelines, Studio preview, captions, CLI/still/OpenTimelineIO/Lambda rendering, and official best practices.
  - Route 2.5D product promo shot-recipe cards and the Ink Press template to `video-shotcraft`.
  - Route cross-stack template/API/hybrid production briefs (or the retired `remotion-video-production` alias) to `video-production`.
  - Route Python LaTeX math and CS explainer animations to `manim`.
  - Route TypeScript generator-based architecture diagrams and code-diff explainers to `motion-canvas`.
