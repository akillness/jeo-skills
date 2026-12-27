# `@react-three/drei` Helpers Reference (`pmndrs/drei`)

- **Repository**: <https://github.com/pmndrs/drei>
- **Default branch**: `master`
- **Pinned commit**: `cde4f6aedb2a8a2cc22ea6b6b5209ce4dca3d823`
- **Latest release at pin time**: `v10.7.9` (pre-release tag `v11.0.0-alpha.8` present)
- **License (SPDX)**: `MIT`

## Version Alignment

| Stack | `@react-three/drei` | `@react-three/fiber` | React |
|-------|---------------------|----------------------|-------|
| React 19 (default) | `v10.7.9` | `v9.x` | `>=19 <19.4` |
| React 18 (legacy) | `v9.x` | `v8.x` | `>=18 <19` |

Install `@react-three/drei` only when requested and confirmed; align peer versions with `@react-three/fiber` and `three`.

## Commonly Used Helpers & Hygiene

- **Camera & controls**: `OrbitControls`, `CameraControls`, `Bounds` — keep one control owner per `<Canvas>` and trigger `invalidate()` on change under `frameloop="demand"`.
- **Staging & lighting**: `<Environment>`, `<Lightformer>`, `<Stage>`, `<ContactShadows>`, `<BakeShadows>`. Call `BakeShadows` or `frames={1}` on `ContactShadows` for static scenes to avoid per-frame shadow re-renders.
- **Asset loaders**: `useGLTF` and `useTexture` cache by URL — use `preload()` intentionally and avoid mutating shared cached geometries/materials across instances unless cloning.
- **DOM & instancing**: `<Html>` creates DOM overlays (keep count small and throttle transforms); `<Instances>` / `<Merged>` reduce draw calls for repeated props.

## Security / Offline / CSP Warning: `<Environment preset="...">`

**`<Environment preset="...">` fetches remote HDRI files from external CDNs at runtime.** In offline, air-gapped, deterministic CI capture, or CSP-strict production deployments:

- Prefer self-hosted local HDR/EXR files passed via `files="/assets/env.hdr"` (or a local `.exr`).
- Alternatively compose procedural studio reflections with `<Environment resolution={256} frames={1}><Lightformer ... /></Environment>` — zero external network dependency.
- Never assume a CDN-backed preset will remain reachable, fast, or identical across regions.

## Related References

- React Three Fiber core guide: [`../SKILL.md`](../SKILL.md)
- `@react-three/postprocessing` / `pmndrs/postprocessing` pipeline: [`../../threejs-postprocessing/references/pmndrs-postprocessing.md`](../../threejs-postprocessing/references/pmndrs-postprocessing.md)
- Three.js GPU particle batching (`quarks.r3f`): [`../../three-quarks/SKILL.md`](../../three-quarks/SKILL.md)
