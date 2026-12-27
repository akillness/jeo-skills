# Three.js `r187` / `r188` Migration & Deterministic Still Notes

Clean-room compatibility notes against `mrdoob/three.js` (`MIT`; `r188` released `2026-12-21`, `dev` commit `66e8c9b1d96946332886b8d14f13aff911b8efc1`). Always verify exact exports against the target project's installed `three` version in `package.json`.

## Deprecated / Changed APIs

| Legacy Pattern | `r187` / `r188` Replacement | Notes |
|----------------|-------------------------------|-------|
| `new THREE.Clock()` | `new THREE.Timer()` | `THREE.Clock` is deprecated; update `timer.update(timestamp)` cleanly per frame and handle visibility/tab-pause safely. |
| `THREE.PCFSoftShadowMap` | `THREE.PCFShadowMap` | Deprecated shadow-map enum; confirm shadow bias and radius visually after switching. |
| Immediate WebGPU `renderer.render(...)` | `await renderer.init()` before first render | WebGPU backend initialization is asynchronous; awaiting prevents blank frames or initialization races. |

## Deterministic Offline Still Preview Contract

For headless browser QA and look-development contact sheets:

- Support an explicit query parameter such as `?t=<seconds>` that bypasses live `requestAnimationFrame` elapsed time and invokes a pure `renderAt(t)` frame draw.
- Support an optional diagnostic pass parameter such as `?pass=clay|wire` to inspect geometry, scale, silhouette, and clipping without textures or post-processing masking defects.
- Clamp `devicePixelRatio` (`<= 2`) and avoid reading wall-clock timers during still captures.

## Related References

- Three.js scene foundation: [`../SKILL.md`](../SKILL.md)
- Cinematic film-lens & offline render loop: [`../../threejs-cinematic-scenes/SKILL.md`](../../threejs-cinematic-scenes/SKILL.md)
- Single-clock `timing.json` & QA checklist: [`../../video-production/references/deterministic-motion-qa.md`](../../video-production/references/deterministic-motion-qa.md)
