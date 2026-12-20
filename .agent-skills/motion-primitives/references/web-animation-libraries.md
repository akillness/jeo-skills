# Web Animation Libraries Reference & Decision Matrix

Offline reference comparing zero-JS CSS/WAAPI baselines with 6 MIT-licensed JavaScript/TypeScript animation libraries. Verify current versions and licenses upstream before adding dependencies.

## Decision Matrix

| Library / Approach | Best Fit | Rendering Targets | Mental Model | Relative Footprint / Notes |
|--------------------|----------|-------------------|--------------|----------------------------|
| **CSS Transitions / `@keyframes` / WAAPI** | Micro-interactions, hover/focus states, simple opacity/transform transitions | DOM (`transform`, `opacity`, `clip-path`, `filter`) | Declarative CSS or `el.animate()` | Zero extra JS bundle; compositor-friendly; easiest `prefers-reduced-motion` override. |
| **Motion** (`motion`) | React/Vue/JS UI choreography, springs, `layoutId` shared-element morphs, scroll-linked motion | DOM, SVG, CSS variables | Declarative components + spring/keyframe engine | Modular (`LazyMotion` / `m` components); default choice for `motion-primitives`. |
| **Anime.js** (`animejs`) | Versatile multi-target timelines, staggered sequences, SVG path/morphing, non-React sites | CSS, SVG, HTML, WebGL, WebGPU, Canvas2D | Imperative `animate()` & `createTimeline()` | Lightweight engine with visual editor; strong across DOM + SVG + canvas. |
| **Lottie-Web** (`lottie-web`) | Designer-authored Adobe After Effects animations exported via Bodymovin JSON | SVG, Canvas2D, HTML | Asset player (`loadAnimation`) | Player cost + JSON asset size; pause/destroy offscreen players to save CPU/RAM. |
| **TweenJS** (`tweenjs`) | Chained numeric/property tweens in CreateJS/EaselJS games or legacy canvas projects | Numeric JS objects, CSS styles | Fluent `Tween.get(target).to(...).wait(...).call(...)` | Simple classic API; good when already using CreateJS/EaselJS `Ticker`. |
| **Shifty** (`shifty`) | Headless low-level TS/JS tween engine wrapped inside custom animation systems or UI libs | Arbitrary numeric values / objects | Promise-friendly `tween({ from, to, easing, render })` | Tiny engine designed for encapsulation; no DOM layout abstraction. |
| **Ola** (`ola`) | Smooth continuous real-time interpolation of numbers (cursor followers, gauges, live data) | Numeric state values | Reactive stateful proxy (`ola({ x: 0 })`) | Minimal footprint; ideal when targets update continuously every pointer/data event. |

## Verified Source & License Table

| Repo | URL | Pinned Commit | Inspected Version | License (SPDX) |
|------|-----|---------------|-------------------|----------------|
| `motiondivision/motion` | <https://github.com/motiondivision/motion> | `95c12c662dafdc03a923567d930a132b33e585f4` | `motion` `v15.0.3` | `MIT` |
| `juliangarnier/anime` | <https://github.com/juliangarnier/anime> | `271ec6787976305647d63cb4d406a8b3ca4fe447` | `animejs` `v5.1.0` | `MIT` |
| `airbnb/lottie-web` | <https://github.com/airbnb/lottie-web> | `bede03d25d232826e0c9dca1733d542d8a7754fb` | `lottie-web` `v5.13.0` | `MIT` |
| `CreateJS/TweenJS` | <https://github.com/CreateJS/TweenJS> | `6df2b9ce7e68d3d824cc490b67cab2bc3204810a` | `tweenjs` `v1.0.2` | `MIT` |
| `jeremyckahn/shifty` | <https://github.com/jeremyckahn/shifty> | `cfef1157a8f9278e7ca4d4e5723c53faad8ed31e` | `shifty` `v3.0.9` | `MIT` |
| `franciscop/ola` | <https://github.com/franciscop/ola> | `b269059c570405421acfcc55c84b3347cbeb0674` | `ola` `v1.2.2` | `MIT` |

## Minimal Snippet Cheatsheet

### WAAPI Baseline (Zero Dependency)
```js
el.animate([{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], {
  duration: 240,
  easing: "cubic-bezier(0.33, 1, 0.68, 1)",
  fill: "both",
});
```

### Motion (`motiondivision/motion`)
```tsx
import { motion } from "motion/react";

<motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ type: "spring", stiffness: 280, damping: 24 }} />;
```

### Anime.js (`juliangarnier/anime`)
```js
import { animate } from "animejs";

animate(".card", { translateY: [16, 0], opacity: [0, 1], duration: 400, delay: (_, i) => i * 60 });
```

### Lottie-Web (`airbnb/lottie-web`)
```js
import lottie from "lottie-web";

const anim = lottie.loadAnimation({ container, renderer: "svg", loop: true, autoplay: true, path: "/anim.json" });
// On unmount / offscreen: anim.pause(); anim.destroy();
```

### TweenJS (`CreateJS/TweenJS`)
```js
createjs.Tween.get(node, { override: true })
  .to({ x: 200, alpha: 1 }, 400, createjs.Ease.quadOut)
  .wait(200)
  .call(() => console.log("done"));
```

### Shifty (`jeremyckahn/shifty`)
```ts
import { tween } from "shifty";

const ctrl = tween({ from: { x: 0 }, to: { x: 120 }, duration: 300, easing: "easeOutQuad", render: (s) => { el.style.transform = `translateX(${s.x}px)`; } });
// On unmount: ctrl.cancel();
```

### Ola (`franciscop/ola`)
```js
import Ola from "ola";

const pos = Ola({ x: 0, y: 0 }, 200);
window.addEventListener("pointermove", (e) => { pos.x = e.clientX; pos.y = e.clientY; });
// Read pos.x / pos.y inside your single requestAnimationFrame loop.
```

## Bundle, Performance & Reduced-Motion Notes

1. **Start with CSS/WAAPI**: keep simple `transform` and `opacity` transitions dependency-free before installing a JS runtime.
2. **Respect `prefers-reduced-motion: reduce`**: wrap React apps in `<MotionConfig reducedMotion="user">` or guard JS tweens with `window.matchMedia("(prefers-reduced-motion: reduce)").matches` so motion snaps cleanly to its readable rest state without removing content or delaying interaction.
3. **Teardown & offscreen pausing**: call `anim.destroy()` (Lottie), `ctrl.cancel()` (Shifty), `createjs.Tween.removeTweens(node)` (TweenJS), and cancel Anime/Ola RAF loops on route unmount or when offscreen.
4. **Profile regressions**: for measured jank, offscreen CPU usage, or memory leaks, follow the `optimize-web-animations` skill.
