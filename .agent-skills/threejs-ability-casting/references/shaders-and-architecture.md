# Shaders and Architecture

Deep-dive into the procedural geometry, pure-GLSL shader systems, GPU particle simulation, and render pipeline used in the Elemental Sandbox.

## Visuals & Ability Breakdown

Everything visible is generated procedurally: there are no textures, sprite sheets, or meshes on disk except the character rig.

<p>
  <img src="../docs/screenshots/aim-arrow.jpg" width="49%" alt="The line-cast aim arrow on the ground" />
  <img src="../docs/screenshots/aim-circle.jpg" width="49%" alt="The far-cast targeting circle and reach ring" />
</p>

- **Q — Frost Lance.** A fracture front races out along the line while a field of ice crystals tears up out of the floor behind it — small and dense at your feet, opening into a wall of blades at the far end, with a cluster thrown up around the impact point.
- **E — Storm Lance.** A bolt leaves the caster's hand and a bundle of lightning filaments is drawn out behind the strike front, holds while it gutters and re-strikes, then blows out. Sparks come off it the whole way, the floor underneath takes a branching electric burn and a dark scorch, and the far end gets a shell of ionised air.
- **R — Cinder Fall.** A burning rock is lobbed downrange on an arc, trailing a raymarched wake of burning gas and heating up the whole way: the lava seams splitting its surface prise wider and brighter as it comes in. It detonates on arrival, throws its own shattered chunks across the floor, and tears the ground open into a network of molten cracks that keep glowing while the crater burns out.
- **F — Nova Beam.** The caster winds a ball of light up in both hands, pulling motes in out of the air, then lets a column of it out along the line — white-hot core, cyan sheath, gold ribbons spiralling around it and shock discs racing down it. It *holds* there, burning into the floor and throwing spray back up the beam, before collapsing to a thread and blinking out.
- **V — Voltaic Snare.** Far cast. A leash of current is whipped out across the floor, and where it lands the ring snaps open past its own radius and pulls back onto it: a violet column tears up out of the middle, tendrils crawl outward to the boundary, arcs run around the rim and the whole disc burns, then collapses to a thread.
- **X — Glacial Crown.** Far cast. A cold front races across the floor to the point, the disc freezes out to the boundary, and a ring of crystal blades tears up out of the ground around it — nearest the caster first, closing around both sides — with a skirt of wreckage banked against their feet while the middle stays open. It stands glinting and breathing cold off its rim, then shatters plate by plate and sinks back into the floor.

<p>
  <img src="../docs/screenshots/frost-lance.jpg" width="49%" alt="Frost Lance: a field of ice crystals erupting along the cast line" />
  <img src="../docs/screenshots/storm-lance.jpg" width="49%" alt="Storm Lance: a bundle of lightning filaments with the ionised shell at the far end" />
</p>
<p>
  <img src="../docs/screenshots/cinder-fall.jpg" width="49%" alt="Cinder Fall: the burning rock in flight, trailing fire" />
  <img src="../docs/screenshots/cinder-fall-impact.jpg" width="49%" alt="Cinder Fall: molten cracks and flying wreckage after the detonation" />
</p>
<p>
  <img src="../docs/screenshots/nova-beam-charge.jpg" width="49%" alt="Nova Beam: the orb winding up in the caster's hands" />
  <img src="../docs/screenshots/nova-beam.jpg" width="49%" alt="Nova Beam: the column burning, with gold coils and shock discs" />
</p>
<p>
  <img src="../docs/screenshots/voltaic-snare-snap.jpg" width="49%" alt="Voltaic Snare: the ring snapping open as the column tears up" />
  <img src="../docs/screenshots/voltaic-snare.jpg" width="49%" alt="Voltaic Snare: the violet column, tendrils and burning disc holding" />
</p>

![Glacial Crown: a ring of ice blades standing around a frozen disc](../docs/screenshots/glacial-crown.jpg)

References for the look: `icecast.jpg`, `thundercast.jpg`, `superbeam.jpg`, and `electricalboost.jpg`.

---

## How It Fits Together

### Settings are the API

`src/config/settings.js` holds every tweakable value. Nothing else owns that state: shaders, particle systems, lights and post passes *read* those objects every frame. That is what makes the editor work with no rebuild — moving a slider changes the ice field that is already standing, the next cast, the environment and the post stack at once. Preset loading deep-merges *into* the same objects so every live binding stays valid.

```js
import { settings } from './config/settings.js';
settings.ice.height = 7;          // visible on the next frame, even mid-cast
settings.thunder.jitter = 1.2;    // re-kinks a bolt that is already in the air
settings.global.timeScale = 0.1;  // slow the whole cast to a crawl
```

Ability blocks are keyed by their id in `ELEMENTS`, and the shared systems that need to know "which ability is the player holding" — the aim controller, the cooldowns, the HUD — look it up as `settings[element]`. The four fields they rely on being present are `range`, `minRange`, `speed` and `cooldown`; a far cast adds a fifth, `zoneRadius`. Everything else in a block is that ability's own business.

### The rule that makes "edit while paused" work

A spike record in `IceAbility` stores **only what the dice decided**: a position *fraction* along the line, a signed lateral *fraction*, and a handful of unitless jitters. Not one metre, radian or second is captured when the cast starts. Every dimension is resolved against `settings.ice` inside the update loop, which runs on a zero-length frame too.

So dragging `height` re-grows a field that is already standing; dragging `lean` re-tilts it; dragging `clumping` re-packs it toward the centre line. The only values a record *does* capture are timestamps — the moment its own eruption was triggered. Those are events, not dimensions.

The four *shape* controls (`facets`, `taper`, `roughness`, `bend`) cannot be expressed as a per-instance transform, so they are baked into the geometry instead — and a six-sided crystal is just 60 triangles, cheap enough to regenerate outright rather than approximate in a vertex shader. `IceAbility#_syncGeometry` hashes those four values and rebuilds the three crystal meshes when the hash changes, which is what keeps them live sliders rather than restart-required constants.

### Aiming

`AimController` raycasts the pointer onto the ground plane **every frame**, not only on mouse move, so orbiting the camera with a cast armed swings the indicator under a stationary cursor. It clamps the distance into `[minRange, range]`, tracks a 0..1 reveal envelope, and emits a single `cast` event carrying an origin, a unit direction and a distance — which is exactly the signature `Ability#spawn` takes. It decides nothing about what the cast does.

It runs on **real** time rather than the scaled simulation delta, so the indicator keeps animating while the sandbox is paused.

There are two indicators and one controller. Which one is drawn comes from `ELEMENT_META[element].cast` — `CastShape.LINE` or `CastShape.ZONE` — and that is the *only* thing the two shapes disagree about. Arming, clamping, validating, revealing and firing are shared, and both end in the same three-argument `cast` event, because from the targeting side a far cast is a line cast you only care about the far end of. That is why zone targeting needed no change in `Ability`, `AbilityManager` or `App`: `SnareAbility` reads its centre as `pointAt(1)` and works outward from there.

### The far-cast circle

`ZoneIndicator` is the arrow's opposite number, and it is built out of the same two ideas: metres, and no textures.

The **footprint** is one quad whose fragment shader remaps UV into metres from the target, so the boundary stays 0.34 m thick whether the circle is 2 m or 8 m across. The band is deliberately the heaviest mark on screen — it is the whole message — and it is split about the nominal radius by `boundaryBias` rather than centred on it, so its *outer* lip stays honest about where the effect ends. Inside there is a rim-weighted wash, contour rings travelling outward, warped filaments and a reticle whose downrange arm is longer, because the quad carries the caster's yaw and that arm is therefore the heading.

The **reach ring** at the caster is the bolt's ribbon strip bent into a circle: `(t, side)` in, world position out. A quad big enough to hold a 20 m range would be 40 m across and shade a screenful of discarded fragments for one thin line.

The circle **snaps out past its radius and settles back** when the cast is armed, and the trap does the same thing when it lands. A circle that grows linearly reads as a UI element; one that overshoots reads as something the caster did.

### The arrow is one SDF

`AimIndicator` is a single ground quad. Its fragment shader remaps UV into **metres measured from the caster**, so every control in `settings.aim` is a real measurement — the shaft stays 0.42 m wide whether the cast is 3 m or 15 m long.

The silhouette is a rounded union of a box (the shaft) and iq's exact triangle SDF (the head); the cheap half-plane intersection leaves visible corner artefacts on a wedge this shallow. From that one distance field the shader derives the outline, the rim-weighted interior wash, the chevrons (a phase skewed by `|x|`, which turns flat bands into arrowheads pointing the way the cast does), the frost noise and voronoi plates, the ring at the caster's feet, the range cap arc, a six-fold frost rosette pinned to the impact point, and the sweep-out when the ability is armed.

### The ice

`materials/IceMaterial.js` patches a `MeshStandardMaterial` rather than replacing it, so the crystals cast and receive the stage's real shadows and pick up the HDR probe. The stylisation is injected on top:

- **Thickness tint** — a facet seen head-on has the longest path through the crystal, so it darkens toward `colorDeep`; grazing edges stay pale. This is the term that makes the field read as a solid you can see *into* rather than as blue plastic.
- **Internal fracture** — ridged noise sampled in **world** space, so the crack planes stay a fixed physical size whether a spike is ankle-high or three metres tall, and neighbouring crystals look quarried from the same block.
- **Feather frost and rime** — fbm sampled in **local** space (0..1 up the crystal), so the milky veining and the frost creeping up from the base follow each spike's own axis however it is scaled or leaned.
- **Glint** — a hard-thresholded high-frequency field scrolling in world space, biased toward grazing angles, which is where real ice catches.
- **Birth flash** — a per-instance attribute the ability drives from 1 to 0 over `birthFade`, so a crystal is lit from within for the moment it erupts.

Three `InstancedMesh`es share one material. Three rather than one because the *facets* differ, not just the proportions — per-instance scaling alone cannot buy that silhouette variety, and three draw calls is a cheap price.

### The lightning

`ThunderAbility` takes the "no dimensions on the CPU" rule further than the ice does: there is no path object at all. The bolt is one `InstancedBufferGeometry` — a flat ladder of quads in *parameter* space, where each vertex carries only `(t, side)`: how far along the bolt it is, and which edge of the ribbon it is on. One instance is one filament. `materials/LightningMaterial.js` turns that pair into a world position every frame, so a single strip serves a bolt of any length, any shape and any width.

Three things stack to make the shape:

- **the axis** — a straight line from the hand to the impact point, bowed by `sag`. The only part that knows where the cast is pointing.
- **the fan** — a constant per-filament offset in the plane perpendicular to the axis, opening from `spreadNear` at the hand to `spread` at the target and rolling around the axis with `twist`. This is what separates one filament from the next.
- **the kinks** — octaves of *linearly* interpolated value noise. Linear on purpose: smoothstep would round the corners off, and the corners are the entire reason it reads as lightning rather than as a wobbly tube.

The ribbon is turned to face the camera by crossing the local tangent with the view vector, which is why the bolt keeps its apparent thickness from any angle without ever being a screen-space line. It is drawn twice — a wide soft halo underneath and the hot core on top — because drawing the glow as real ribbon rather than leaving it to bloom is what keeps it *attached* to every kink.

Two clocks run the flicker. `restrike` snaps every filament onto a new shape N times a second, and `crawl` slides the kinks continuously in between; together they stop a held bolt from looking like a static ribbon. A cast captures exactly one number — a seed, so two casts do not draw the identical bolt — and resolves every metre, radian and second against `settings.thunder` each frame. That is why dragging `jitter` re-kinks a bolt that is already in the air.

The ground burns are worth a note as a thing *not* to do. The first version sampled the filament field on `atan(y, x)`, which hands every radius along a given bearing the same value and draws dead-straight spokes out of the centre — a firework, not a burn. Sampling the same noise in the plane and warping the lookup is what lets the filaments meander and fork.

### The beam

The Nova Beam shares the bolt's rule — no dimensions on the CPU — and reaches the opposite look with it. Where the bolt's whole charm is that its noise is *piecewise-linear* and keeps its corners, every noise term in the beam is smooth, stretched hard along the flow and crawling downrange. A beam that kinks is a bolt.

It is a real tube rather than a camera-facing ribbon, because a column this thick has to *have* a cross-section: the silhouette must bow correctly when you orbit it, the far wall must add through the near one, and the shock discs have to hug it. `createBeamTubeGeometry` is the ribbon strip one dimension richer — every vertex carries `(t, a)`, how far along the barrel it is and how far around — and `materials/BeamMaterial.js` turns that pair into a world position each frame.

That one tube is drawn three times, and the trick is in how the three are weighted:

- **halo** — widest, nothing but a rim term. The atmosphere the beam is shoving out of the way.
- **sheath** — rim-weighted, so it reads as *hollow* and its silhouette edges are its brightest part.
- **core** — narrow, and weighted the **opposite** way: brightest where the view ray runs down the barrel and its path through the tube is longest.

Rim-weighted outside, axis-weighted inside, both faces adding: that is a volume integral, cheaply, and the inversion is the entire reason the middle reads as a solid rod of light instead of as a lit pipe. Widen `coreWidth` or push `coreFill` up and the three layers collapse into one white tube — the cyan sheath and the gold coils are only legible because the core leaves them room.

Two more instanced passes put structure on it. The **coils** are the bolt's ribbon strip bent into a helix, camera-facing and warm on purpose — the colour split is what stops them dissolving into the sheath. The **shock discs** are an instanced annulus whose phase is `fract(index / count + time × speed)`, so the train is a pure function of the clock and there is no queue on the CPU. Both place themselves against the same `beamRadius()` the tube uses, which is why all five stay welded together when the profile is dragged.

The beam is also the one ability with a **fourth beat**. The other three run travel → impact → fade; this one puts a wind-up in front of that, and it needed nothing from the base class: `advance()` simply refuses to let the front leave the hand until the orb is up to power, so `IMPACT` becomes the burn and the phase machine is untouched. The far end therefore has an impact that keeps happening — spray thrown back up the line, pressure shells shed off the burning point, dust and shockwave rings pushed across the floor, all rate-throttled through the same fractional-rate emitter the particles use so every rate is a live slider.

### The snare

The Voltaic Snare is the first ability built around a *point* instead of a line, and the thing that holds it together is that `zoneRadius` is read in exactly one place per consumer and nowhere is it copied: the indicator measures it out, the tendrils end on it, the rim arcs run along it, the field burns it and the column's throat and flare are fractions of it. Drag it and all five move together, mid-cast, with the clock stopped.

The whole cage — the whip that plants it, the pillar, the tendrils and the rim arcs — is **one instanced ribbon strip**, the same one the bolt and the beam's coils are drawn on. A filament's *role* is decided in the vertex shader by testing its instance index against four live counts, and the role picks which parametric path it is threaded along:

- **leash** — a sagging line from the hand to the travelling tip, dropped onto the floor.
- **column** — a twisting climb whose radius opens from `throat` to `columnSpread`.
- **tendril** — a meander running outward, its veer a per-filament constant rather than noise, so it curves the way a discharge that has committed to a direction does.
- **rim** — an arc travelling around the boundary, hopping over it at mid-span.

Every offset then lives in a frame taken by finite difference off that path, which is what lets one kink function serve a vertical pillar and a filament crawling flat across the floor. The two ground-hugging roles damp the vertical component of that offset and clamp above the floor — a kink with a free `y` buries half of every tendril and the effect reads as a broken dotted line. Setting a count to zero retires the role outright, which is how the leash disappears on the frame the ring takes over. Two draw calls cover all four roles, however many filaments are in the air.

The **field** is a quad rather than a pooled decal for one reason: a decal captures its radius when it spawns, and this circle has to re-scale under `zoneRadius` while it is standing. Its veins are sampled in the plane and domain warped — the same lesson the bolt's ground burns taught, and for the same reason.

The one thing worth stealing for the next far cast is the **snap**: the ring opens on `Easing.outCubic` multiplied by a bump that peaks late and dies at exactly 1, so it overshoots its radius and pulls back onto it, and the pillar climbs on the same clock 1.7× slower. The ground goes first, then the air breaks down over it.

---

## Particles

`particles/ParticleSystem.js` is a GPU-simulated, instanced-quad system. Motion (velocity, gravity, analytic drag, curl turbulence, vortex swirl), size-over-lifetime, the colour gradient and alpha fade are all evaluated in the shader from per-instance attributes; the CPU only ever writes spawn data, and only the slots that changed are uploaded. Particles live in a ring buffer, so spamming the ability recycles slots instead of allocating. Silhouettes (soft, smoke, streak, leaf, chip, ring) are procedural — there are no sprite textures anywhere in the project.

- **Frost Lance (3 systems):** **mist** (non-additive, so the fog genuinely occludes and gives the field depth), **shards** (lit chips under gravity), and **glitter** (additive, negative gravity — the rising plume that is the signature of the reference frame).
- **Storm Lance (4 systems):** **sparks** (velocity-stretched streaks under gravity, emitted from several points along the bolt each frame rather than one origin), **motes** (slow ionised drift around the bolt), **smoke** (non-additive haze off the scorched floor), and **debris** (lit chips).
- **Nova Beam (4 systems):** reuses **motes** twice (intake spiralling *into* the orb during charge, then drift shed off the column while firing), and throws **sparks** radially off the barrel then drags them downrange by `sparkForward` to communicate pressure.

---

## Render Pipeline

Per frame:

1. **Depth prepass** — the opaque world into a half-res packed-depth buffer. Every VFX shader samples it for soft intersections, so nothing cuts a hard line into the ground. The crystals sit on `LAYER.WORLD`, so mist and glitter fade softly against them.
2. **Distortion pass** — meshes on the distortion layer write screen-space UV offsets into a second half-res buffer. Nothing writes to it in the current build; the pass is kept because it is the hook a refraction effect would use.
3. **Composer** — scene → refraction warp → bloom → tone map (ACES) → grade.

The grade pass folds chromatic aberration, lift/gain/contrast/saturation/temperature, vignette, film grain and the impact flash into one resample.

Shadows come from a single directional light whose orthographic shadow camera is re-centred on the character each frame and fitted to a 52 m box at 4096² (~1.3 cm/texel). The `three/addons` CSM module was tried first and removed: it replaces three's `lights_fragment_begin` chunk *globally*, so any material not explicitly registered with it silently loses all directional lighting.

Contact shadows are a real render: the character's depth is captured from below into a 256² target, blurred twice and projected onto the ground.
