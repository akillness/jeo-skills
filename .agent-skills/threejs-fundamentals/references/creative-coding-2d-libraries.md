# Creative Coding & Vector 2D Libraries (`paper.js`, `p5.js`)

Offline reference comparing vector bezier geometry (`paper.js`) and generative creative-coding sketches (`p5.js`) with companion 2D/3D renderers (`two.js`, `konva`, `pixijs`, `three.js`, and `react-three-fiber`). Verify current versions and licenses upstream before adding dependencies.

## Verified Source & License Table

| Repo | URL | Pinned Commit | Inspected Version | License (SPDX) |
|------|-----|---------------|-------------------|----------------|
| `paperjs/paper.js` | <https://github.com/paperjs/paper.js> | `119616f30bbf33188bc7708e6558f17f6f827df2` | `paper` | `MIT` (verified in upstream `LICENSE.txt`; GitHub API reports `NOASSERTION`) |
| `processing/p5.js` | <https://github.com/processing/p5.js> | `9eeb873386278d962c298495a7081a11e8869acd` | `p5` `v2.4.0` | **`LGPL-2.1`** (verified in GitHub API and `package.json`) |

## When to Pick Each 2D / 3D Library

| Library | Primary Strength | Avoid When |
|---------|------------------|------------|
| **`paper.js`** | Vector scene graph, cubic bezier path editing, boolean path operations (`unite`, `subtract`, `intersect`), SVG import/export | High-throughput sprite particles, GPU shaders, or 3D scenes. |
| **`p5.js`** | Generative art, interactive creative-coding sketches, rapid visual prototyping, educational canvas demos | Production app UI, heavy WebGL2/WebGPU game engines, or when `LGPL-2.1` dynamic-linking obligations conflict with your bundle policy. |
| **`two.js`** | Renderer-agnostic geometric vector illustration switching across SVG, Canvas2D, and WebGL | Complex bezier boolean ops (`paper.js`) or interactive drag/transform editors (`konva`). |
| **`konva`** | Interactive Canvas2D design editors, whiteboards, node diagrams, hit-testing, `Transformer` resize/rotate | True 3D perspective scenes or massive shader-driven particle fields. |
| **`pixijs`** | High-performance 2D WebGL/WebGPU sprites, filters, texture atlases, and 2D games (catalog skill `pixijs`) | Editable SVG vector booleans or 3D PBR scenes. |
| **`three.js` / `react-three-fiber`** | Full 3D scenes, PBR materials, GLTF rigs, custom GLSL shaders, post-processing (`threejs-fundamentals` / `react-three-fiber`) | Flat vector diagrams or simple 2D sketches where WebGL 3D adds unnecessary weight. |

## Minimal Snippets

### Paper.js (`paperjs/paper.js`)
```js
import paper from "paper";

paper.setup(canvas);
const a = new paper.Path.Circle({ center: [100, 100], radius: 48, fillColor: "#4f8cff" });
const b = new paper.Path.Circle({ center: [132, 100], radius: 48, fillColor: "#4f8cff" });
const merged = a.unite(b);
a.remove();
b.remove();
// Unmount: paper.project.clear();
```

### p5.js (`processing/p5.js`, instance mode)
```js
import p5 from "p5";

const sketch = (p) => {
  p.setup = () => {
    p.createCanvas(400, 300);
    p.pixelDensity(Math.min(window.devicePixelRatio || 1, 2));
  };
  p.draw = () => {
    p.background(245);
    p.circle(p.mouseX, p.mouseY, 32);
  };
};
const instance = new p5(sketch, container);
// Unmount: instance.remove();
```

## Lifecycle, License & Reduced-Motion Notes

- **Use p5.js instance mode** inside React/Vite/SPA components so you can call `instance.remove()` cleanly on unmount without polluting `window`.
- **Check `LGPL-2.1` for `p5.js`**: prefer dynamic/separate loading or confirm compliance before statically bundling `p5.js` inside proprietary products.
- **Honor `prefers-reduced-motion: reduce`**: call `p.noLoop()` (p5.js) or render a static Paper.js frame instead of running continuous idle animation loops.
