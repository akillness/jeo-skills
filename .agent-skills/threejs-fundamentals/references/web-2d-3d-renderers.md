# Web 2D & Declarative 3D Renderers Reference

Companion renderer options alongside Three.js when a scene is better served by lightweight 2D vector drawing, an interactive Canvas2D editor scene graph, or HTML-declarative 3D custom elements.

## Decision Matrix

| Renderer | Best Fit | Output Backends | Key Strengths | Avoid When |
|----------|----------|-----------------|---------------|------------|
| **Three.js** | Full 3D scenes, PBR materials, custom GLSL shaders, GLTF rigs, post-processing | WebGL2 / WebGPU | Mature 3D ecosystem, lighting, shadows, instancing | Simple flat vector UI or drag-and-drop 2D diagrams where WebGL adds unnecessary weight. |
| **Two.js** (`two.js`) | Renderer-agnostic 2D vector illustration, generative art, crisp geometric animation | SVG, Canvas2D, WebGL | Unified scene graph & path API switching cleanly across SVG/Canvas/WebGL | Heavy interactive CAD hit-testing or full 3D lighting/PBR. |
| **Konva** (`konva`) | Interactive 2D design editors, whiteboards, node diagrams, annotation canvases | HTML5 Canvas2D (plus Node canvas/skia/napi backends) | Built-in hit-testing, drag-and-drop, shape events, `Transformer` resize/rotate, layered caching, export | True 3D perspective scenes or massive shader-driven particle fields. |
| **Lume** (`lume`) | HTML-declarative 3D scenes blending DOM/CSS3D UI with WebGL meshes | CSS3D + WebGL (custom elements) | Author 3D layouts as HTML tags (`<lume-scene>`, `<lume-box>`) compatible with standard DOM/frameworks | Pure headless engine architectures needing maximal low-level render-graph control. |

## Verified Source & License Table

| Repo | URL | Pinned Commit | Inspected Version | License (SPDX) |
|------|-----|---------------|-------------------|----------------|
| `jonobr1/two.js` | <https://github.com/jonobr1/two.js> | `47dc4f43974fc439a5f74bb800362a17bd5779e4` | `two.js` `v0.8.26` | `MIT` |
| `konvajs/konva` | <https://github.com/konvajs/konva> | `46b890fea10a92e3d91a51bba346d7b35cc5580c` | `konva` `v10.14.0` | `MIT` (verified in upstream `LICENSE`; GitHub API reports `NOASSERTION` due to dual KineticJS/Konva copyright lines) |
| `lume/lume` | <https://github.com/lume/lume> | `6336e365f1c02af6316017bcd6d7f79bd2efe13b` | `lume` `0.3.0-alpha.46` | `MIT` |

## Minimal Usage Snippets

### Two.js (`jonobr1/two.js`)
```js
import Two from "two.js";

const two = new Two({ type: Two.Types.svg, width: 320, height: 240 }).appendTo(container);
const circle = two.makeCircle(160, 120, 48);
circle.fill = "#4f8cff";
two.bind("update", (frameCount) => { circle.scale = 1 + Math.sin(frameCount * 0.05) * 0.1; }).play();
// Offscreen / unmount: two.pause(); two.unbind();
```

### Konva (`konvajs/konva`)
```js
import Konva from "konva";

const stage = new Konva.Stage({ container: "editor", width: 640, height: 400 });
const layer = new Konva.Layer();
layer.add(new Konva.Rect({ x: 40, y: 40, width: 120, height: 80, fill: "#4f8cff", draggable: true }));
stage.add(layer);
// Unmount: stage.destroy();
```

### Lume (`lume/lume`)
```html
<lume-scene webgl style="width: 100%; height: 320px;">
  <lume-box size="100 100 100" color="#4f8cff" rotation="20 35 0"></lume-box>
</lume-scene>
```

## Lifecycle, Performance & Reduced-Motion Notes

- **Single RAF owner & teardown**: pause `two.pause()` / remove listeners or call `stage.destroy()` on route unmount; never layer a second competing `requestAnimationFrame` loop over the renderer's own ticker.
- **High-DPI caps & layer caching**: cap canvas pixel ratio (`<= 2`) and isolate static vs interactive Konva layers (`layer.batchDraw()` / `.cache()`) so hit-graph redraws stay fast.
- **Accessibility & reduced motion**: keep real semantic HTML controls/fallbacks alongside canvas or `<lume-scene>` elements and honor `prefers-reduced-motion: reduce` by freezing continuous idle rotations/pulses.
- **Related skills**: see [`game-vfx`](../../game-vfx/SKILL.md) for layered gameplay VFX budgets and [`optimize-web-animations`](../../optimize-web-animations/SKILL.md) for offscreen profiling and leak audits.
