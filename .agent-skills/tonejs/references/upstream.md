# Tone.js — Pinned Upstream Evidence

- **Repository**: <https://github.com/Tonejs/Tone.js>
- **Default branch**: `dev`
- **Pinned commit**: `92135cae10d5f9791a65f7fdccd069f8a83f38a0`
- **Latest release at pin time**: `15.1.22` (published `2026-07-12`; `dev` `package.json` declares `15.5.89`; note older `r12`/`r11` tags appear in tag listings — pin to npm release `15.x` or commit SHA)
- **License (SPDX)**: `MIT` (verified in `LICENSE.md`)

## Core Web Audio Workflow

- **Autoplay gate**: call `await Tone.start()` from a user interaction handler before scheduling sound.
- **Live scheduling**: use `Tone.getTransport()` (preferring it over deprecated `Tone.Transport`) rather than `setTimeout`/`setInterval`.
- **Offline stem rendering**: `Tone.Offline(callback, duration)` returns a `ToneAudioBuffer` (encode PCM frames to `.wav` explicitly before muxing at `-14 LUFS`, true peak `< -1 dBTP`). Note that `Tone.Noise` / `Tone.NoiseSynth` call `Math.random` internally and are not reproducible across renders — swap in seeded or pre-baked noise buffers when bit-exact determinism matters.
- **Memory safety**: always call `.dispose()` on created synths, samplers, effects, and scheduled parts during teardown.

## Security & Supply-Chain Guardrails

1. **External sample CDNs**: avoid unpinned hotlinks to third-party CDN sample packs in `Tone.Sampler`/`Tone.Player`; bundle licensed local samples under CSP (`media-src`/`connect-src`) and verify asset rights.
2. **Approval gates**: confirm `npm install tone`, audio asset downloads, and offline render/mux commands before running.

## Cross-Routing

| Need | Route to |
|------|----------|
| Web Audio synthesis, adaptive music, `Tone.getTransport()`, `Tone.Offline` | **`tonejs`** |
| Retro chiptune `.rfx` / sfxr sound effects | `rfxgen` |
| Local AI music generation (`ACE-Step-1.5`) | `ace-step` |
| Text-to-speech voiceovers | `elevenlabs-tts` |
| Single-clock `timing.json` & decoded-MP4 loudness QA | `video-production` |
