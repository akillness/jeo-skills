# Remotion Official Rule Summary (Clean-Room Operator Guide)

Compact summary of the rule domains audited in `remotion-dev/skills` @ `5aa7ec5dea3e3f8dcb97345393b05a4f43648e1a` (`@remotion/skills` `v4.0.550`). Consult the pinned upstream files for full API details.

## 1. Project Scaffolding (`remotion-create`)
- Inspect the target directory including hidden files before scaffolding: remove only disposable OS files such as `.DS_Store`; preserve `.git`, `.env`, and user assets.
- For an empty directory, run `npx create-video@latest --yes --blank --no-tailwind .`; otherwise scaffold into a named subdirectory.
- Read `package.json` to confirm `remotion`, `@remotion/cli`, and companion packages (`@remotion/captions`, `@remotion/lottie`, `@remotion/three`, `@remotion/google-fonts`) match versions.
- Launch Studio (`npx remotion studio`) as soon as the project runs so visual progress can be steered early; preserve external user edits.

## 2. React Markup & Frame Determinism (`remotion-markup`, `remotion-interactivity`)
- Keep `useCurrentFrame()` in the smallest leaf component that needs frame updates so unrelated descendants do not re-render every frame.
- Always derive timing from `const { fps } = useVideoConfig()` (`2 * fps`, `trimBefore={4 * fps}`), keeping timing expressions inline on JSX nodes when Studio editing is desired.
- Drive all animations via `useCurrentFrame()`, `interpolate(..., { extrapolateLeft: "clamp", extrapolateRight: "clamp" })`, `Easing.bezier()`, `Easing.spring()`, and `<Sequence>` / `<Series>`.
- Do **not** rely on CSS `transition`, CSS `@keyframes` `animation`, or Tailwind animation utility classes — they do not render deterministically frame-by-frame.
- Avoid `Math.random()` and `Date.now()`; use deterministic seeded randomness (`random(seed)`).

## 3. Captions (`remotion-captions`)
- Standardize caption data as JSON matching `Caption[]` from `@remotion/captions`:
  `{ text: string; startMs: number; endMs: number; timestampMs: number | null; confidence: number | null; pageBreakAfter?: boolean }`.
- Handle transcription, `.srt` import, and word-level display as separate composable stages fed from the same typed caption array.

## 4. Studio Preview, Rendering & SaaS (`remotion-studio`, `remotion-render`, `remotion-saas`)
- Always pass an explicit composition ID (`npx remotion render [composition-id] out/video.mp4`); list available IDs with `npx remotion compositions` to avoid interactive prompts failing in non-interactive shells.
- Use Remotion's bundled browser (required for APIs like `<HtmlInCanvas>`); avoid setting `--browser-executable` or `chromeMode` unless explicitly requested.
- Pass dynamic props with `--props='{"title":"Hello"}'` or `--props=./props.json` (shallow-merged over `defaultProps`).
- Render still frames or contact sheets with `npx remotion still` or `npx remotion render [id] out/frames --frames=0,30,90 --image-format=png`.
- Use `--is-production=false` for test renders and pass `--license-key=YOUR_API_KEY` (or `--license-key=free-license` when eligible).
- Supported advanced outputs include OpenTimelineIO export, transparent video renders, `@remotion/player` embeds, and `@remotion/lambda` distributed renders.

## 5. License & Billing Gate (`remotion-license`)
- Verify entity eligibility before production commercial rendering: free for individuals, nonprofits, evaluation, or for-profit companies with `<= 3` employees; Company License required above 3 employees.
- Note upcoming 5.0 license changes documented at <https://www.remotion.dev/docs/license/5-0-changes.md>.
- Never accept license terms, initiate Stripe Checkout, call paid MCP checkout tools, or launch AWS Lambda renders without explicit user confirmation.
