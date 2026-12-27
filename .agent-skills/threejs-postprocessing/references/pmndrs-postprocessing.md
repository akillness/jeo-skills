# `pmndrs/postprocessing` Reference (`EffectPass` Pipeline)

- **Repository**: <https://github.com/pmndrs/postprocessing>
- **Default branch**: `main`
- **Pinned commit**: `a1f103559d15cf56cbcbb15d4373711b09418f3f`
- **Latest release at pin time**: `v6.39.6` (peer dependency `three >= 0.168.0 < 0.188.0`, which **excludes Three.js `r188`**; pre-release tag `v7.0.0-beta.16` targets WebGPU/TSL)
- **License (SPDX)**: `Zlib` (OSI-approved permissive license)

## `three/addons` `EffectComposer` vs `pmndrs/postprocessing`

| Concern | `three/addons/postprocessing/EffectComposer` | `pmndrs/postprocessing` |
|---------|---------------------------------------------|-------------------------|
| Pass fusion | Each pass renders a separate full-screen quad and buffer swap | `EffectPass` automatically merges compatible effects into fewer full-screen shader passes |
| Precision | Creates a `HalfFloatType` render target by default | Defaults to **`UnsignedByteType`** (8-bit); pass `new EffectComposer(renderer, { frameBufferType: HalfFloatType })` to prevent banding and clipping `> 1.0` HDR emissive values |
| Bloom | `UnrealBloomPass` | `BloomEffect` with mipmap blur (`mipmapBlur`) and selective `luminanceThreshold` |
| Tone mapping | Separate `OutputPass` | `ToneMappingEffect` (`ToneMappingMode.ACES_FILMIC`, placed last before final output) |
| Anti-aliasing | Separate FXAA/SMAA pass or manual MSAA RT | Native WebGL2 `multisampling` on composer (e.g. `4` or `8` where budgeted) |
| R3F pairing | Manual wiring | `@react-three/postprocessing` wraps `pmndrs/postprocessing` declaratively |

## Key Engineering Rules

1. **Disable renderer tone mapping when using `ToneMappingEffect`** so tone mapping is not applied twice; keep the effect at the end of the `EffectPass` chain.
2. **Pass `frameBufferType: HalfFloatType` for `mipmapBlur` selective bloom**: pair `new EffectComposer(renderer, { frameBufferType: HalfFloatType })` with `BloomEffect` (`luminanceThreshold={1.0}` or HDR emissive values `> 1.0`). Leaving the default `UnsignedByteType` clips HDR values and causes visible banding.
3. **Budget MSAA & AO**: `multisampling={0}` plus SMAA or low-res AO (`N8AO` / SSAO) may outperform high MSAA on mobile GPUs — measure frame time rather than assuming defaults.
4. **Track `three` peer range (`v6` vs `v7`)**: `postprocessing@6.39.6` declares `three >= 0.168.0 < 0.188.0`, excluding Three.js `r188`. Pin Three.js `r187` when using `postprocessing` v6, or inspect `v7` beta (`v7.0.0-beta.*`) release notes for `r188` / WebGPU / TSL compatibility.
5. **Dispose cleanly**: call `composer.dispose()` and dispose owned effects/textures on unmount.

## Cross-Links

- Base `EffectComposer` guide: [`../SKILL.md`](../SKILL.md)
- Declarative React Three Fiber pairing (`@react-three/postprocessing` / `drei`): [`../../react-three-fiber/references/drei-helpers.md`](../../react-three-fiber/references/drei-helpers.md)
- Three.js `r187`/`r188` migration notes: [`../../threejs-fundamentals/references/r187-r188-migration-notes.md`](../../threejs-fundamentals/references/r187-r188-migration-notes.md)
