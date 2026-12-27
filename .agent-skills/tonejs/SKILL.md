---
name: tonejs
description: >
  Operate Tonejs/Tone.js (release 15.1.22 / dev 15.5.89, MIT), the Web Audio TypeScript framework for
  interactive browser synthesis, adaptive game soundtracks, and scheduled musical audio. Use when
  gating Web Audio autoplay with await Tone.start(), scheduling events on Tone.getTransport() (over
  deprecated Tone.Transport), building synth/Tone.Sampler/effects graphs, rendering offline
  ToneAudioBuffer stems via Tone.Offline (with explicit PCM WAV encoding and avoiding non-deterministic
  Math.random Tone.Noise) synced to timing.json, enforcing .dispose() cleanup, and restricting external
  CDN audio sample fetches. Route retro chiptune .rfx SFX to rfxgen, local AI music models to ace-step,
  and TTS to elevenlabs-tts. Triggers on: tonejs, Tone.js, Tone.getTransport, Tone.Transport,
  Tone.Offline, Tone.Sampler, Tone.PolySynth, web audio synth.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream npm package `tone` runs in browsers supporting Web Audio API; Tone.Offline renders deterministic audio buffers.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Tonejs/Tone.js
  upstream_commit: 92135cae10d5f9791a65f7fdccd069f8a83f38a0
  pinned_at: "2026-12-27"
---
# Tone.js (`Tonejs/Tone.js`)

Source-pinned operator guide for `Tonejs/Tone.js` (release `15.1.22` / `dev` `15.5.89`, `MIT`), the Web Audio TypeScript framework for interactive synthesis, musical scheduling, and deterministic offline stem rendering.

## When to use this skill

- Build browser-based procedural soundtracks, adaptive music layers, UI cues, or Web Audio synthesizers (`Tone.PolySynth`, `Tone.FMSynth`, `Tone.NoiseSynth`, effects buses, `Tone.Sampler`).
- Gate browser autoplay policies with `await Tone.start()` on a user gesture and schedule sample-accurate events via `Tone.getTransport()` (preferring it over deprecated `Tone.Transport`).
- Render offline `ToneAudioBuffer` stems via `Tone.Offline(...)` driven by a single `timing.json` clock, then encode the returned PCM buffer to WAV explicitly (avoiding `Tone.Noise`/`Tone.NoiseSynth` when bit-exact reproducibility is needed, because they call `Math.random` internally; see `video-production/references/deterministic-motion-qa.md`).
- **Boundary**: route retro chiptune `.rfx` sound-effect generation to `rfxgen`, local AI music models to `ace-step`, text-to-speech voiceovers to `elevenlabs-tts`, and coding-agent notification SFX to `game-sounds`.
- **License**: `MIT` — keep zero upstream source vendored in `jeo-skills`.

## Instructions

1. **Run offline preflight first**: `python3 scripts/preflight.py --json` (pass `--project /abs/path/to/app` to inspect `tone` in `package.json` safely without executing Node/npm, or `--repo /abs/path/to/Tone.js` to verify pinned digests).
2. **Unlock Web Audio only on user gesture**: call `await Tone.start()` inside a click/keydown/pointer handler before starting transport or triggering synths; never assume `AudioContext` starts in the `running` state on page load.
3. **Schedule with `Tone.getTransport()` and encode offline buffers explicitly**: prefer `Tone.getTransport()` over deprecated `Tone.Transport`, and avoid `setTimeout`/`setInterval` for musical timing. For motion/video renders, `Tone.Offline(async ({ transport }) => ..., duration)` returns a `ToneAudioBuffer` (not a WAV file) — run an explicit PCM WAV encoder step on the returned buffer. Note that `Tone.Noise` / `Tone.NoiseSynth` call `Math.random` internally and are therefore non-deterministic across renders; use pre-baked or seeded noise buffers whenever bit-exact repeatability is required.
4. **Restrict external CDN audio sample fetches**: when using `Tone.Sampler` or `Tone.Player`, bundle verified local audio files or allowlist origins under CSP with CORS headers and license checks. Never hotlink arbitrary third-party sample CDNs in production or offline workflows.
5. **Prevent audio graph leaks with `.dispose()`**: disconnect and call `.dispose()` on dynamically created synths, players, effects, and loops on scene unmount or track replacement; reuse pooled instruments for repeated SFX hits.
6. **Confirm installs and runtime actions**: gate `npm install tone`, audio file downloads, local dev servers, and audio-export scripts with explicit user confirmation.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, release vs `dev` note, Web Audio safety/cleanup checklist, and cross-routing table.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing, autoplay, `Tone.Offline`, CDN-sample, and disposal scenarios.
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery, `package.json` inspection, and selected-file pin checker.
- [Deterministic Motion QA](../video-production/references/deterministic-motion-qa.md) — single-clock `timing.json` and `-14 LUFS` / `< -1 dBTP` mastering contract.
