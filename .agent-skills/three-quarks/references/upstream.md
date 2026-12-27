# three.quarks — Pinned Upstream Evidence

- **Repository**: <https://github.com/Alchemist0823/three.quarks>
- **Default branch**: `master`
- **Pinned commit**: `9d0445c5949c7da570f412ad7007efecd0357886`
- **Latest tag at pin time**: `v0.18.0` (no GitHub Release object published; pin to tag `v0.18.0` or commit SHA)
- **License (SPDX)**: `MIT` (verified in root `LICENSE`)

## Monorepo Packages (`packages/`)

| Package | Role |
|---------|------|
| `three.quarks` | Main Three.js particle engine entry (`BatchedRenderer`, `ParticleSystem`, `QuarksLoader`) |
| `quarks.core` | Core particle simulation math, shapes, emitters, behaviors |
| `quarks.nodes` | Experimental node-based shader / graph integrations (npm `0.15.2`, not `0.18.0` — do not align to `0.18.0`) |
| `quarks.r3f` | React Three Fiber bindings |
| `quarks.examples` | Reference VFX scenes |
| `quarks.playground` | Interactive playground package |

## Security, Budget & Reliability Guardrails

1. **External JSON/texture assets**: `QuarksLoader` loads serialized effect graphs and texture references; keep assets self-hosted under CSP, inspect external URLs before loading, and enforce particle-count caps so untrusted JSON cannot exhaust GPU memory.
2. **Single `BatchedRenderer`**: avoid instantiating a separate `BatchedRenderer` per effect; batch compatible systems together and clamp `delta` (`<= 0.1s`) on updates.
3. **Disposal**: remove completed systems and dispose owned textures/geometries/batches on scene teardown.

## Cross-Routing

| Need | Route to |
|------|----------|
| Three.js / R3F batched GPU particles, `BatchedRenderer`, `QuarksLoader` | **`three-quarks`** |
| Engine-neutral VFX timing specs & frame budgets | `game-vfx` |
| Effekseer `.efkefc` runtime effects | `effekseer` |
| Pure-GLSL linear skillshot sandbox | `threejs-ability-casting` |
| Screen-space bloom / composer passes | `threejs-postprocessing` |
| React Three Fiber scene/loop setup | `react-three-fiber` |
