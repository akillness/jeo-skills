---
name: three-quarks
description: >
  Operate Alchemist0823/three.quarks (v0.18.0, MIT), the TypeScript batched GPU particle and VFX engine
  for Three.js across its 6-package monorepo (three.quarks, quarks.core, quarks.nodes, quarks.r3f,
  quarks.examples, quarks.playground). Use when wiring BatchedRenderer, ParticleSystem emitters,
  QuarksLoader JSON effects from quarks.art, instanced billboards/meshes/trails, sub-UV texture atlases,
  peer-dependency alignment with three, and GPU buffer disposal. Route engine-neutral VFX budgeting to
  game-vfx, .efkefc runtime effects to effekseer, and custom GLSL skillshots to threejs-ability-casting.
  Triggers on: three.quarks, three-quarks, BatchedRenderer, QuarksLoader, quarks.r3f, quarks.core.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream packages require Node.js/npm and a peer-compatible three installation (plus @react-three/fiber for quarks.r3f).
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Alchemist0823/three.quarks
  upstream_commit: 9d0445c5949c7da570f412ad7007efecd0357886
  pinned_at: "2026-12-27"
---
# three.quarks (`Alchemist0823/three.quarks`)

Source-pinned operator guide for `Alchemist0823/three.quarks` (`v0.18.0`, `MIT`), the batched TypeScript particle/VFX runtime for Three.js and React Three Fiber.

## When to use this skill

- Wire `BatchedRenderer`, `ParticleSystem`, emitters, behaviors, instanced billboards/meshes, trails, or sub-UV flipbook texture atlases in Three.js or R3F (`quarks.r3f`).
- Load and validate exported JSON effect graphs via `QuarksLoader` or navigate the 6-package monorepo (`three.quarks`, `quarks.core`, `quarks.nodes`, `quarks.r3f`, `quarks.examples`, `quarks.playground`).
- Fix `three` peer-dependency mismatches, missing `batchRenderer.update(delta)` ticks, draw-call inflation from multiple `BatchedRenderer` instances, or GPU buffer leaks on teardown.
- **Boundary**: route engine-neutral VFX lifecycle/budgeting specs to `game-vfx`, `.efkefc` Effekseer effects to `effekseer`, pure-GLSL linear skillshots to `threejs-ability-casting`, and screen-space bloom/composer passes to `threejs-postprocessing`.
- **License**: `MIT` — keep zero upstream source vendored in `jeo-skills`.

## Instructions

1. **Run offline preflight first**: `python3 scripts/preflight.py --json` (pass `--project /abs/path/to/app` to inspect `three`, `three.quarks`, `quarks.core`, and `quarks.r3f` declarations safely, or `--repo /abs/path/to/three.quarks` to verify pinned digests).
2. **Match packages cleanly across the monorepo**: align `three.quarks`, `quarks.core`, and `quarks.r3f` at `0.18.0` with the app's `three` peer version (and React/R3F major version when using `quarks.r3f`). Treat `quarks.nodes` separately — it is **experimental** and sits at npm `0.15.2`, not `0.18.0`, so do not attempt to install `quarks.nodes@0.18.0`. Never mix incompatible `three` instances inside one bundle.
3. **Share one `BatchedRenderer` per scene**: attach `batchedRenderer` to the Three.js scene once, register every `ParticleSystem.emitter` via `batchedRenderer.addSystem(system)`, and call `batchedRenderer.update(Math.min(delta, 0.1))` inside the single active render loop (or `useFrame` under R3F).
4. **Gate `QuarksLoader` JSON and texture origins**: treat external JSON effect presets (including third-party `quarks.art` exports) and texture atlas URLs as untrusted data — prefer self-hosted local assets under CSP, cap particle/max-emitter counts to protect mobile GPUs, and validate `subUV` grid dimensions against the atlas resolution.
5. **Dispose systems and batches explicitly**: call `system.dispose()` / remove systems from `BatchedRenderer`, dispose owned textures and geometries, and clean up `BatchedRenderer` on route unmount or scene reload.
6. **Confirm installs and runtime actions**: gate `npm install`, asset downloads, local dev servers, and browser captures with explicit user confirmation.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, 6-package monorepo layout, security/budget guardrails, and cross-routing table.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing, batching, peer-alignment, and JSON-safety scenarios.
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery, `package.json` inspection, and selected-file pin checker.
