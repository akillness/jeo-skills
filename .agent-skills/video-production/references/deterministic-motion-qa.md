# Deterministic Motion & Instrumented QA Contract

Clean-room engineering checklist for reproducible code-driven video, 3D motion graphics, and audio-synced renders.

## 1. Single-Clock Timeline (`timing.json`)

Drive picture choreography, UI overlays, camera moves, and synthesized audio from one machine-readable manifest rather than duplicating timestamps across separate scripts.

Minimum schema concepts:

```json
{
  "fps": 60,
  "duration": 12.0,
  "loop": true,
  "events": [
    { "id": "opening", "t": 0.0, "visual": "lit hero in motion on frame 0" },
    { "id": "contact", "t": 3.5, "visual": "object lands with shadow", "cue": "impact_hit" },
    { "id": "end_loop", "t": 12.0, "visual": "pose and light match frame 0" }
  ]
}
```

- Start frame 0 already lit and readable at small preview sizes (avoid opening from solid black unless explicitly requested).
- For looping outputs, constrain the final keyframe pose, camera, and lighting to hand off cleanly to frame 0.

## 2. Idempotent Seek Contract (`renderAt(t)`)

Every rendered frame must be a pure function of normalized time `t`:

- Ban wall-clock timers (`Date.now`, `performance.now`, `setTimeout`, `setInterval`), independent CSS transition clocks, and unseeded random calls inside frame rendering.
- Reset stateful canvas/context parameters at the start of every frame so seeking out of order cannot leak state.
- Use explicit flat/stepped keyframes for intentional holds instead of splines that overshoot.
- **Determinism test**: seek to the same timestamp `N` twice from fresh page loads and assert identical output pixels (or bounded tolerance only when GPU driver jitter is documented).

## 3. Encoding & Audio Mastering Contract

- **FFmpeg non-interactive safety**: always pass `-nostdin` in automated/agent runs so background invocations cannot hang waiting on stdin.
- **Color metadata**: explicitly tag BT.709 color primaries, transfer, and matrix (`bt709`) so brand colors stay consistent across browsers, desktop players, and mobile phones.
- **Loudness & headroom**: target `-14 LUFS` integrated loudness and true peak below `-1 dBTP` for web/social delivery; trim leading silence from transient sound cues and keep impact peaks aligned at `0` to `+1` frame after visual contact.
- **Duration lock**: verify decoded video and audio track durations match within 1 frame after muxing.

## 4. Instrumented QA Checks & Blind A/B Gate

Measure concrete defects with scripts before relying on visual impressions:

| Check | What It Verifies | Failure Signal |
|-------|------------------|----------------|
| **Seek determinism** | Rendering frame `N` twice from fresh contexts | Non-matching pixels or drift |
| **Color albedo probe** | Median lit hue/RGB of a hero region against the target brand hex | Noticeable color shift (fix material albedo rather than tinting global lights) |
| **Contact / clipping check** | World-space mesh bounds/interpenetration across sampled frames | Non-zero frames of unwanted clipping |
| **Loop seam delta** | Mean absolute pixel difference between last and first frames vs neighbor-frame step percentiles | Seam jump exceeding typical neighbor frame step |
| **Audio onset / loudness** | Transients vs `timing.json` timestamps plus integrated LUFS and true peak | Early/late hits, clipping, or wrong loudness |
| **Decoded-MP4 check** | Container duration, video/audio sync, frame 0 readability, and color tags | A/V drift, black frame 0, missing BT.709 tags |

When iterating visually, run a **fresh-context blind A/B comparison** (previous render vs candidate without builder notes): keep the candidate only if it measurably passes automated checks and wins blind visual review, otherwise roll back to the previous revision.

## Related Skills & References

- Motion-graphics director runtime & automated gates (`look.py`, `lint.mjs`, `blind_review.py`): [`../../motionmaxxing/SKILL.md`](../../motionmaxxing/SKILL.md)
- Three.js cinematic post chain & offline 4K render loop: [`../../threejs-cinematic-scenes/SKILL.md`](../../threejs-cinematic-scenes/SKILL.md)
- Deterministic offline Web Audio stem rendering (`Tone.Offline`): [`../../tonejs/SKILL.md`](../../tonejs/SKILL.md)
- Three.js `r187`/`r188` API notes: [`../../threejs-fundamentals/references/r187-r188-migration-notes.md`](../../threejs-fundamentals/references/r187-r188-migration-notes.md)
