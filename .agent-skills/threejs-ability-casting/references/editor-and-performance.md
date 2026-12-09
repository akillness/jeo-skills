# Editor, Presets, Performance, and Known Rough Edges

Live VFX editor structure, key shaping knobs, performance budgets, retired archive notes, known limitations, and licensing.

## Editor and Presets

Press **G** for the panel. Folders: Presets, Global, Aim indicator, Far-cast circle, Frost Lance, Storm Lance, Cinder Fall, Nova Beam, Voltaic Snare, Environment, Post processing, Camera, Character. Every folder starts collapsed — there are enough controls here that one open section pushes the rest off the screen.

![The VFX editor open on Frost Lance's crystal and ice-material controls, with the sandbox paused mid-eruption](../docs/screenshots/editor.jpg)

- **Global** multipliers scale everything at once (speed, glow, noise, particles, lights, impact intensity, camera shake, time scale…).
- **Aim indicator** — the arrow's silhouette in metres, its outline and fill, the chevrons and frost, and the rings and rosette.
- **Far-cast circle** (40 controls) — the boundary band, the interior, the ticks, sweep and reticle, the reach ring, and the snap-out. Shared by every far cast, so it is filed with the targeting rather than with any one ability.
- **Frost Lance** (113 controls, 25 of them colours) — the cast, the footprint, the silhouette, the crystal itself, the eruption timing, the ice material, the frost on the ground, mist/chips/glitter, the impact and the dynamic light.
- **Storm Lance** (123 controls, 34 of them colours) — the cast, where the bolt leaves the hand, the bundle, one filament, the ribbon, flicker and restrike, the bolt's colour, the burns on the ground, sparks/motes/smoke/debris, the muzzle and impact, and the dynamic light.
- **Nova Beam** (176 controls) — the cast, where it leaves the hands, the column, the core/sheath/halo stack, the surface and its flow, the beam's colour, the coils, the shock discs, the charge and its intake, what the floor does, sparks/motes/steam/debris, release/impact/burn, and the two dynamic lights.
- **Voltaic Snare** (174 controls, 33 of them colours) — the cast and its footprint, the leash, the column, the tendrils, the rim arcs, the shared filament shape and flicker, the ribbon and its colour, the field on the floor, the burns, sparks/updraft/smoke/debris, throw/snap/hold, and the dynamic light.
- **Presets** save to `localStorage`, and can be duplicated, deleted, exported to JSON, imported from JSON, or reset to the shipped defaults.

Every ability exposes **every** colour it draws with, and none is derived from another: the crystal palette, the bolt palette, the beam's four layers and its coils and discs, the ground marks, the impact shells, the shockwave rings, the screen flashes, and a four-stop lifetime gradient (`birth → early → late → death`) for each particle system. Tinting the fog without touching the ice, or cooling the sparks to orange while the filaments stay blue, is a picker away.

Presets are plain snapshots of the settings tree, so an exported file is readable and editable by hand.

### Key Shaping Knobs

- `ice.heightCurve` — how late the ramp climbs; raise it and the field stays low until it explodes at the target. `ice.frontBias` below 1 crowds the crystals toward the impact point.
- `thunder.jitter` and `thunder.jitterScale` — how violently the bolt kinks, and how often. `thunder.strands` and `thunder.spread` set how wide the bundle reads, and `thunder.restrike` how hard it strobes. Those five carry the character of the effect.
- `beam.radius` and `beam.flare` — how heavy the column reads and how hard it opens out where it lands. `beam.charge` and `beam.lifetime` are the wind-up and the hold, which are what make this ability feel unlike the other three, and `beam.coreWidth` / `beam.coreFill` decide whether the layers stay separable or blow out to white.
- `snare.zoneRadius` — the one number the whole far cast is built on. It resizes the targeting circle, the tendrils, the rim arcs, the burnt field and the pillar's throat together, live. After that, `snare.snapTime` and `snare.height` carry the moment it opens, and `snare.tendrils` / `snare.rimArcs` / `snare.strands` decide how much of that footprint is actually lit.
- `zone.boundary` and `zone.snap` — how thick the far-cast circle's edge reads, and how hard it overshoots on the way out. Between them they decide whether the indicator feels like a UI overlay or like something the caster is doing.

---

## Performance Notes

- Abilities, decals, bursts and particles are pooled, per type. Twelve casts in a row build at most **four** instances of an ability and then stop allocating.
- The whole crystal field is three draw calls regardless of crystal count; the cap is 288.
- A whole bolt is **two** draw calls regardless of filament count; the cap is 24 filaments at 72 samples each. Nothing about the path touches the CPU, so `strands` is nearly free.
- A whole snare — leash, pillar, tendrils and rim arcs — is **two** draw calls plus one for the field, regardless of how many filaments are in it; the cap is 56 across the four roles. As with the bolt, none of the shape touches the CPU, so raising `tendrils` or `rimArcs` is nearly free. Its targeting circle is two more: one quad and one ring strip.
- A whole beam is **six** draw calls regardless of how many coils and discs are on it — three tube passes over one shared geometry, plus one instanced draw each for the coils, the discs and the charge orb. As with the bolt, none of the shape touches the CPU, so `coils` and `rings` are nearly free. It takes two of the six dynamic lights (the column and the caster's hands), so four concurrent beams would exhaust the pool; `LightPool.acquire()` returns null and every use of the handle is guarded.
- The six dynamic point lights are created at boot and parked at zero intensity rather than added and removed — changing the light count forces three to recompile every material.
- Shadow maps update exactly once per frame even though the scene is rendered several times.
- `renderer.compileAsync()` runs during boot so the first cast never stutters on shader compile.
- Pixel ratio is capped at 1.75; the depth and distortion buffers are half resolution.

Measured on a default cast: 32 draw calls idle, ~69 with a full ice field standing and ~49 with a bolt in the air, ~1150 live particles. A snare standing with its cage, field and rim burns is ~45 draw calls and ~480 live particles, and arming its circle costs two. Four concurrent casts — the pool's ceiling, whichever slots they came from — peaks at ~186 draw calls and five of the six dynamic lights.

Live counters (FPS, live particles, instances, draw calls) are in the top-right of the HUD.

---

## The Archive

`src/archive/` holds the previous incarnation of this project: a four-element bending sandbox (fire, water, earth, air) cast along a freehand-drawn spline, plus a walk mode that let the avatar ride the same stroke. None of it is imported by the live app, so Vite never bundles it.

It was retired because this build replaced path drawing with a linear skillshot, which removed the input every one of those systems was built on. The raymarched flame and water surfaces in particular are worth mining. See `src/archive/README.md` for what is in there and how to restore a piece of it.

---

## Known Rough Edges

- Crystals are drawn with `transparent: true` and `depthWrite: true`. That is the right trade for near-opaque ice and it keeps the field from sorting through itself, but at low `ice.opacity` the sorting artefacts between overlapping spikes become visible.
- The eruption front is a straight line on a flat floor. Both assumptions are baked in — the ground is a single plane at `y = 0`, and the aim raycast targets that plane.
- The distortion pass runs with nothing writing to it. It costs a half-res clear per frame.
- The impact cluster is placed radially around the end point, so at very short cast distances it can overlap the band behind it more than it should.
- The far cast inherits the flat-floor assumption twice over: the circle is drawn on a single quad at `y = 0`, and the snare's tendrils and rim arcs are placed against that same plane. Neither would drape over a step.
- Both the targeting circle and the snare's field are additive, so the footprint brightens the floor rather than shading it. On a pale floor the boundary would need a non-additive pass under it to stay readable.

---

## Licence

Code is provided as-is for the purposes of this project. The bundled HDR probe and the character FBX retain their original licences.
