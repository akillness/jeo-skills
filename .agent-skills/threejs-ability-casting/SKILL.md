---
name: threejs-ability-casting
description: >
  League of Legends style linear skillshot ability casting VFX sandbox implemented with pure GLSL shaders in Three.js without external textures.
allowed-tools: Bash Read Write Edit Glob Grep
metadata:
  version: 1.0.0
  source: https://github.com/achrefelouafi/LinearAbiltyCastingThreeJS
---

# Elemental Sandbox

A skillshot VFX sandbox built with **Three.js**, **Vite**, and hand-written **GLSL**. Everything visible is generated procedurally—there are no VFX textures, sprite sheets, or meshes on disk except the character rig. **938 live sliders** stay active even while the simulation is paused (**P**), letting you freeze a frame mid-eruption, mid-strike, or mid-burn and reshape silhouettes, palettes, and timing live.

![Nova Beam mid-burn, with the HUD's ability bar, live stats and contact card](docs/screenshots/hud.jpg)

## Abilities

Four abilities are **line casts** (press key to arm ground arrow, click to fire) and two are **far casts** (ground-targeted circle with a thick boundary showing exact AoE footprint):

| Key / Slot | Ability | Targeting | Core Procedural VFX & Shader Technique |
| --- | --- | --- | --- |
| **Q** / **1** | **Frost Lance** (`ice`) | Line cast | 3 instanced crystal meshes (`IceMaterial` PBR patch, world fracture, local rime) + mist/shards/glitter |
| **E** / **2** | **Storm Lance** (`thunder`) | Line cast | Camera-facing instanced `(t, side)` ribbon with piecewise-linear kinks, floor burn, ionised shell |
| **R** / **3** | **Cinder Fall** (`meteor`) | Line cast | CPU-fractured icosphere meteor, raymarched fire wake, shattered chunks & molten ground cracks |
| **F** / **4** | **Nova Beam** (`beam`) | Line cast | 4-beat cast (charge → hold → fade), 3-pass tube (halo/sheath/core), helix coils & shock discs |
| **V** / **5** | **Voltaic Snare** (`snare`) | Far cast | Snap-out circle (`zoneRadius`), 1 instanced ribbon across 4 roles (leash/column/tendrils/rim) |
| **X** / **6** | **Glacial Crown** | Far cast | Freezing disc + sequential perimeter ring of crystal blades erupting & shattering plate by plate |

## Quick Start & Assets

```bash
npm install
npm run dev      # open printed Vite URL (default http://127.0.0.1:5173)
npm run build
npm run preview
```

Six binary assets in `public/` load automatically at boot:

| File | Purpose |
| --- | --- |
| `public/models/Idle.fbx` | Rigged Mixamo character **and** its looping idle animation clip |
| `public/models/diffuse.png` | The character's colour map |
| `public/models/cast1.fbx` | Cast animation clip (default for Storm Lance, Cinder Fall, Nova Beam) |
| `public/models/cast2.fbx` | Cast animation clip |
| `public/models/cast3.fbx` | Cast animation clip (default for Frost Lance, Voltaic Snare, Glacial Crown) |
| `public/hdri/spruit_sunrise.hdr` | HDR probe for image-based lighting and crystal reflections |

All four FBX files share the same Mixamo bone hierarchy: cast files release their duplicate rigs after their `AnimationClip` is extracted, and clips bind by bone name without retargeting. `diffuse.png` is applied when converting rig materials to PBR (FBX files with embedded textures keep their own). Each ability selects its clip via `castAnim` (blended over idle with `character.castBlendIn` / `castBlendOut`). The HDR is never drawn as a skybox—the stage keeps a flat dark backdrop.

## Controls

| Input | Action |
| --- | --- |
| **Q** (or **1**) | Arm Frost Lance — press again to put it away |
| **E** (or **2**) | Arm Storm Lance — press again to put it away |
| **R** (or **3**) | Arm Cinder Fall — press again to put it away |
| **F** (or **4**) | Arm Nova Beam — press again to put it away |
| **V** (or **5**) | Arm Voltaic Snare — far cast aimed with a circle |
| **X** (or **6**) | Arm Glacial Crown — far cast aimed with a circle |
| **Move the mouse** | Swing the aim arrow, or move the far-cast circle |
| **Left click** | Cast along the arrow, or drop the circle where it is |
| **Esc** / **Right click** | Cancel an armed cast |
| **Right mouse + drag** | Orbit the camera |
| **Scroll** | Zoom |
| **G** | Show/hide the VFX editor |
| **P** | Pause / resume — *the editor keeps applying* |
| **C** | Clear all active effects |
| **H** | Hide the controls panel |

`range`, `minRange`, and `cooldown` are per ability. Aiming closer than `minRange` tints the indicator red and refuses the cast; set `minRange` to `0` to allow self-casting (as shipped on Voltaic Snare).

## Project Layout

```text
src/
  abilities/      Ability base class (travelling front), Ice/Thunder/Meteor/Beam/Snare, pooling
  animation/      FBX character loading, AnimationMixer, per-ability cast clips, procedural lunge
  assets/         Procedural crystal & asteroid geometry, bolt ribbon strip, beam tube & shock discs
  config/         settings.js — single source of truth for every parameter
  core/           App, Renderer, CameraRig, Time, Layers, shared frame uniforms
  effects/        Aim arrow, far-cast circle, ground decals, fissures, bursts, light pool, shake, flash
  input/          InputManager (events) and AimController (both targeting shapes)
  loaders/        AssetLoader with shared LoadingManager
  materials/      IceMaterial, LightningMaterial, MeteorMaterial, VolumetricFireMaterial, BeamMaterial, SnareMaterial
  particles/      GPU particle system + engine and rate emitters
  postprocessing/ Composer pipeline, grade shader, distortion shader
  shaders/lib/    Shared GLSL: noise library, common helpers
  ui/             HUD, lil-gui editor, preset manager, styles
  utils/          Maths, colour cache, pooling, disposal, shader patching
  world/          Environment lighting, floor, dust, contact shadows
  archive/        Retired four-element spline sandbox (not bundled; see src/archive/README.md)
```

## Live-Editing Contract (`settings.js`)

`src/config/settings.js` holds every tweakable value; nothing else owns that state. Shaders, particle systems, lights, and post passes read `settings` every frame, and preset loading deep-merges into the same objects in place so live bindings never break:

```js
import { settings } from './config/settings.js';
settings.ice.height = 7;          // visible on the next frame, even mid-cast
settings.thunder.jitter = 1.2;    // re-kinks a bolt that is already in the air
settings.global.timeScale = 0.1;  // slow the whole cast to a crawl
```

- **Shared ability contract**: `ELEMENTS` keys each ability block as `settings[element]`. Shared systems (`AimController`, cooldowns, HUD) require `range`, `minRange`, `speed`, and `cooldown` (plus `zoneRadius` for far casts).
- **Edit-while-paused rule**: spawn records store **only unitless fractions, seeds, and event timestamps**—never captured metres, radians, or seconds. `update()` resolves every dimension live against `settings` even on zero-dt paused frames. Shape controls that require mesh regeneration (`facets`, `taper`, `roughness`, `bend`) are hashed in `IceAbility#_syncGeometry` to rebuild 60-triangle crystals on change.

## Adding Another Ability

1. Add a settings block in `src/config/settings.js` and an entry in `ELEMENTS` / `ELEMENT_META`.
2. Subclass `Ability` and implement `createShaders`, `createParticles`, `onTravel`, `onImpact`, and `onFade`.
3. Register the class in `src/abilities/AbilityManager.js`.
4. Add an editor folder in `src/ui/Editor.js` and a sigil in `src/ui/glyphs.js`.
5. Bind a key in `src/input/InputManager.js` — it emits `ability` with the 0-based slot index mapped through `ELEMENTS`.

To make it a **far cast** instead of a line cast, add `cast: CastShape.ZONE` in `ELEMENT_META` and `zoneRadius` in its settings block; `ZoneIndicator`, reach ring, snap-out, and `pointAt(1)` centre lookup come for free. Pooling, travelling front, local frame, lights, phases, cooldowns, and HUD slots are inherited from `ELEMENTS`.

## References

- [Shaders and Architecture](references/shaders-and-architecture.md) — `AimController`, SDF arrow & `ZoneIndicator`, Ice/Lightning/Beam/Snare shader internals, GPU ring-buffer particles, and render/shadow pipeline.
- [Editor, Presets, Performance, and Known Rough Edges](references/editor-and-performance.md) — 938-slider editor folders, key shaping knobs, draw-call/pool/light budgets, `src/archive/`, known limitations, and licence.
