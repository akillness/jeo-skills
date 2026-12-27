---
name: react-three-fiber
description: >
  Operate pmndrs/react-three-fiber (@react-three/fiber v9.8.1, MIT), the declarative React renderer
  for Three.js. Use when building or debugging React component-tree 3D scenes with <Canvas>, useFrame,
  useThree, JSX scene graphs, React 18/19 version matching (@react-three/fiber v8 vs v9),
  frameloop="demand" on-demand rendering, GPU resource disposal, allocation-free render loops, and
  optional ecosystem pairing (@react-three/drei, @react-three/postprocessing, @react-three/rapier).
  Use threejs-fundamentals for framework-agnostic imperative Three.js scenes, and route visual
  keyframe timelines to theatre-js. Triggers on: react-three-fiber, r3f, @react-three/fiber,
  useFrame, useThree, Canvas three.js, react threejs, drei.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream @react-three/fiber v9 requires React >=19 <19.4, react-dom >=19 <19.4, and three >=0.156 (use v8 for React 18).
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/pmndrs/react-three-fiber
  upstream_commit: d23a8b4b6415ba8df3516a37d379c076c5343e28
  pinned_at: "2026-12-21"
---
# React Three Fiber (`pmndrs/react-three-fiber`)

Source-pinned operator guide for `pmndrs/react-three-fiber` (`@react-three/fiber` `v9.8.1`, `MIT`), covering declarative React Three.js rendering, React 18/19 peer alignment, `useFrame` hygiene, demand rendering, and GPU disposal.

## When to use this skill

- Build, review, or debug a React 3D scene using `<Canvas>`, `useFrame`, `useThree`, JSX meshes, lights, cameras, or pointer events.
- Align `react`, `react-dom`, `three`, and `@react-three/fiber` versions (`v9` for React 19, `v8` for React 18) before installing or upgrading.
- Fix R3F performance issues caused by `setState` inside `useFrame`, per-frame object allocations, missing `dispose`, or unnecessary continuous rendering.
- **Boundary**: use `threejs-fundamentals` for vanilla/imperative Three.js scenes outside React; use `pixijs` for high-throughput 2D WebGL/WebGPU; use `theatre-js` for visual keyframe timeline authoring (noting `@theatre/r3f`'s R3F v8 peer constraint).
- **License**: `MIT` — keep zero upstream source vendored in `jeo-skills`.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`** (pass `--project /abs/path/to/app` to inspect `package.json` safely without executing Node/npm) — verify `node`, `npm`, `git`, and the exact `react`, `react-dom`, `three`, and `@react-three/fiber` version ranges.
2. **Match the React/R3F major matrix before editing**: `@react-three/fiber@9.8.1` requires `react >=19 <19.4`, `react-dom >=19 <19.4`, and `three >=0.156`. Pin `@react-three/fiber@8` for React 18 projects and never mix R3F v9 with React 18 or older `@theatre/r3f` (`^8.13.6`) without checking peer dependencies.
3. **Keep `<Canvas>` ownership singular**: let R3F own the `WebGLRenderer`, resize observer, and `requestAnimationFrame` loop; never mount a competing raw `renderer.setAnimationLoop` inside React components. Clamp `dpr={[1, 2]}` and configure `gl` / `camera` props deliberately.
4. **Enforce allocation-free `useFrame` hygiene**: mutate refs (`meshRef.current.rotation.y += delta`) rather than calling React `setState` inside `useFrame`, reuse module/ref-scoped `THREE.Vector3`/`Quaternion`/`Color` scratch objects, and keep `delta` clamped for tab-switch spikes (`Math.min(delta, 0.1)`).
5. **Prefer `frameloop="demand"` for static or interactive-only views**: call `invalidate()` from `useThree()` only when camera controls or state actually change; honor `prefers-reduced-motion: reduce` by disabling idle ambient rotations.
6. **Manage disposal and ecosystem packages minimally**: rely on R3F auto-disposal for JSX-owned geometries/materials, pass `dispose={null}` only for explicitly shared assets (and dispose them at their owner boundary), and add `@react-three/drei`, `@react-three/postprocessing`, or `@react-three/rapier` only when requested and approved.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, React 18/19 matrix, ecosystem pointers, and differentiation from `threejs-fundamentals`.
- [references/drei-helpers.md](references/drei-helpers.md) — `@react-three/drei` (`pmndrs/drei` `v10.7.9`, `MIT`) version alignment, staging/loader hygiene, and `<Environment preset="...">` remote CDN/CSP warning.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing and safety scenarios (not executed runtime benchmarks).
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery, `package.json` inspection, and selected-file pin checker.
- [`pmndrs/postprocessing` Reference](../threejs-postprocessing/references/pmndrs-postprocessing.md) — `EffectPass` merging, `ACES_FILMIC`, and `@react-three/postprocessing` pairing details.
