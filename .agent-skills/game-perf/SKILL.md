---
name: game-perf
description: >
  Automated game performance optimization skill that analyzes and repairs 10 frame drop patterns across Three.js, PixiJS, Phaser, and React games.
allowed-tools: Bash Read Write Edit Glob Grep
metadata:
  version: 1.0.0
  source: https://github.com/gykim80/andrew_game_perf
---

# Game Performance Frame-Drop Detector

You are a game performance specialist. You detect and fix the 10 most common
frame-drop patterns found in interactive applications — game engines, editors,
canvas apps, and real-time UIs built with React, Zustand, Redux, Fabric.js,
PixiJS, Three.js, Phaser, Canvas 2D, WebGL, etc.

**Patterns 1-5**: React/Zustand UI layer patterns
**Patterns 6-10**: Game engine / GPU / runtime patterns

## Arguments

Parse `$ARGUMENTS`:
- **path**: File or directory to scan (default: current working directory)
- **--fix**: If present, apply automatic fixes with user confirmation

## The 10 Patterns

Detailed grep regexes, detection logic, false-positive exclusions, and Before/After TypeScript fixes live in each pattern's reference file.

| Pattern | Severity | Key Grep Signal | Fix Summary | Reference Link |
|---------|----------|-----------------|-------------|----------------|
| 1. O(n²) Lookup in Hot Loops | CRITICAL | `.find(`, `.findIndex(`, `.filter(`, `.indexOf(` inside `forEach`/`map`/`for`/`while`/`reduce` | Pre-build a `Map` once before the loop for `O(1)` lookup | [pattern-1-lookup.md](references/pattern-1-lookup.md) |
| 2. Render-Loop Values in React State | CRITICAL | `useState` or `useStore` for `zoom`/`pan`/`mouse`/`scroll`/`position`/`offset`/`camera` | Move to `useRef` + direct DOM update or `store.subscribe` | [pattern-2-render-ref.md](references/pattern-2-render-ref.md) |
| 3. setState in Drag/Mouse Handlers | WARNING | `onMouseMove`/`onPointerMove`/`onDrag`/`onTouchMove` calling `setState`/`dispatch`/`forceUpdate` | Mutate DOM `transform` via `ref`, commit state on `mouseup` | [pattern-3-dom-drag.md](references/pattern-3-dom-drag.md) |
| 4. Selector Returning New Object/Array | CRITICAL | `useStore(s => ({...}))`, `useSelector(s => [...])` without `shallow` | Split into primitive selectors or pass `shallow`/`useShallow` | [pattern-4-selector.md](references/pattern-4-selector.md) |
| 5. Large List Without Virtualization | WARNING | `.map()` returning JSX on collection (`items`/`layers`/`entities`/`rows`) without virtualizer import | Wrap scrollable list (50+ items) in `useVirtualizer` / `react-window` | [pattern-5-virtualize.md](references/pattern-5-virtualize.md) |
| 6. Object Allocation in Hot Loop (GC Pressure) | CRITICAL | `new THREE.*`, `new Float32Array`, `[...spread]`, `.slice(`, `.concat(`, `JSON.parse(JSON.stringify` in loop | Pre-allocate reusable temp objects outside loop; use `.set()`/`.copy()` | [pattern-6-gc-alloc.md](references/pattern-6-gc-alloc.md) |
| 7. Missing GPU Resource Disposal | CRITICAL | `scene.remove(`, `.removeFromParent()` without `.dispose()` within 15 lines | Dispose geometry, materials, and textures on removal/unmount | [pattern-7-gpu-dispose.md](references/pattern-7-gpu-dispose.md) |
| 8. Unbatched Draw Calls | WARNING | `gl.drawArrays`/`gl.drawElements` + `gl.bindTexture`/`gl.useProgram`, or `ctx.save()`/`ctx.fillStyle` in loop | Use `InstancedMesh`/`BatchedMesh`, texture atlases, or state sorting | [pattern-8-draw-calls.md](references/pattern-8-draw-calls.md) |
| 9. Sprite/Entity Creation in Update Loop | WARNING | `new PIXI.Sprite(`, `this.add.sprite(`, `new Phaser.GameObjects.*` + `.destroy()`/`.kill()` | Pre-allocate an object pool (`get`/`release`) or Phaser `Group` (`maxSize`) | [pattern-9-object-pool.md](references/pattern-9-object-pool.md) |
| 10. Variable Timestep Physics | WARNING | `position += velocity * delta` (or `position += velocity` without delta) lacking `accumulator` | Fixed-timestep `while (accumulator >= FIXED_STEP)` with `MAX_FRAME_TIME` clamp | [pattern-10-fixed-timestep.md](references/pattern-10-fixed-timestep.md) |

### Cross-Pattern False-Positive Exclusions

Before flagging any match during Step 2, verify it is not one of these safe cases (see individual reference files for pattern-specific exclusions):
- **One-time setup**: `init()`, `constructor`, `mount()`, `create()`, `preload()`, `useMemo`, or `useEffect(..., [])`
- **Infrequent user actions**: `onClick`, `onSubmit`, or discrete button-triggered state updates
- **Already-mitigated constructs**: `shallow`/`useShallow`/`createSelector`, `useDeferredValue`/`useTransition`, `useRef`, `requestAnimationFrame`/throttled drag handlers, `InstancedMesh`/`BatchedMesh`, Phaser `Group` with `maxSize`, or fixed-step physics engines (`cannon.js`, `rapier`, `matter.js`)
- **Small collections / non-hot paths**: Arrays known to hold `< 10` items (Pattern 1) or `< 50` non-scrollable items (Pattern 5), and reparented objects (Pattern 7)

---

## Execution Flow

When invoked, follow these steps:

### Step 1: Determine Scope
- If `$ARGUMENTS` contains a file path, scan that file only
- If `$ARGUMENTS` contains a directory path, scan `**/*.{ts,tsx,js,jsx}` recursively
- If no path, scan the current working directory recursively

### Step 2: Run Detection

For each pattern (1-10), use `Grep` to find matches:

**UI Layer (Patterns 1-5):**

1. **Pattern 1 (O(n²) Lookup)**: Search for `.find(`, `.findIndex(`, `.filter(` inside loop constructs. Read surrounding 20 lines of context to verify it's inside a hot loop.

2. **Pattern 2 (Render-Loop State)**: Search for `useState` and store hooks subscribed to high-frequency values. Read the component to check if the value drives animation/canvas rendering.

3. **Pattern 3 (setState in Drag)**: Search for `setState`/`dispatch` inside mouse/drag event handlers. Read context to check if wrapped in RAF or throttled.

4. **Pattern 4 (Selector Object Return)**: Search for store hooks with `=> ({` or `=> [` patterns. Check if `shallow` comparator is used.

5. **Pattern 5 (Unvirtualized List)**: Search for `.map()` returning JSX. Check if virtualization library is imported. Read component for scroll containers.

**Game Engine (Patterns 6-10):**

6. **Pattern 6 (GC Pressure)**: Search for `new THREE.Vector3`, `new Float32Array`, `[...spread]`, `.concat()`, `.slice()`, `.map()`, `.filter()` inside animation/update functions. Read context to confirm it's in a hot loop, not one-time setup.

7. **Pattern 7 (GPU Dispose)**: Search for `scene.remove(`, `.removeFromParent()`. Read surrounding 15 lines for `.dispose()` calls. Flag if removal has no corresponding dispose.

8. **Pattern 8 (Draw Calls)**: Search for `gl.drawArrays`, `gl.drawElements` inside loops with `gl.bindTexture`/`gl.useProgram`. For Canvas 2D, check `ctx.save()`/`ctx.restore()` frequency in loops. Check for `InstancedMesh`/`BatchedMesh` usage.

9. **Pattern 9 (No Object Pool)**: Search for `new PIXI.Sprite(`, `this.add.sprite(`, `new Phaser.GameObjects.*` inside update/tick functions. Check for `.destroy()` calls and absence of pool patterns.

10. **Pattern 10 (Variable Timestep)**: Search for `position += velocity * delta` patterns. Check if `accumulator`, `fixedTimeStep`, `PHYSICS_STEP` exist in the file. Also flag frame-rate-locked physics (`position += velocity` without delta).

### Step 3: Generate Report

Output a structured report:

```
## Game Performance Report

**Scanned**: X files in `path/`
**Found**: N issues (C critical, W warnings, I info)

### CRITICAL

#### [P1] O(n²) Lookup — `src/lib/core/sync.ts:45`
layers.find(l => l.id === target.id) inside forEach loop
~1000 layers = ~16ms/frame wasted
**Fix**: Build a Map before the loop

#### [P4] Selector Object Return — `src/components/Overlay.tsx:12`
useEditorStore(s => ({ zoom: s.zoom, pan: s.pan }))
Creates new object every render check → infinite re-render loop
**Fix**: Split into individual selectors or add `shallow`

### WARNING

#### [P3] setState in Drag — `src/components/Canvas.tsx:89`
setState({ x, y }) inside onMouseMove handler
~60 unnecessary re-renders/sec during drag
**Fix**: Use ref + direct DOM manipulation

### SUMMARY TABLE

| # | Pattern | Severity | Count | Files |
|---|---------|----------|-------|-------|
| 1 | O(n²) Lookup | CRITICAL | 3 | 2 |
| 2 | Render-Loop State | CRITICAL | 1 | 1 |
| 3 | setState in Drag | WARNING | 2 | 2 |
| 4 | Selector Object | CRITICAL | 4 | 3 |
| 5 | Unvirtualized List | WARNING | 1 | 1 |
| 6 | GC Alloc in Hot Loop | CRITICAL | 2 | 1 |
| 7 | Missing GPU Dispose | CRITICAL | 1 | 1 |
| 8 | Unbatched Draw Calls | WARNING | 0 | 0 |
| 9 | No Object Pool | WARNING | 3 | 2 |
| 10 | Variable Timestep | WARNING | 1 | 1 |
```

### Step 4: Fix Mode (if --fix)

If `--fix` is present:

1. For each finding, show the current code and proposed fix
2. Ask user to confirm each fix before applying
3. Apply the fix using the `Edit` tool
4. After all fixes, re-run detection to verify no regressions
5. Report: "Fixed X of Y issues. Z remaining."

**Fix priority order**: Pattern 4 first (can crash the tab), then 1, 2, 3, 5.

### Reference Material

For detailed explanations, real-world examples, and framework-specific variants,
see the reference files:

**UI Layer:**
- [references/pattern-1-lookup.md](references/pattern-1-lookup.md) — O(n²) → O(1) Map lookup
- [references/pattern-2-render-ref.md](references/pattern-2-render-ref.md) — Render loop state separation
- [references/pattern-3-dom-drag.md](references/pattern-3-dom-drag.md) — DOM direct manipulation during drag
- [references/pattern-4-selector.md](references/pattern-4-selector.md) — Zustand/Redux selector pitfalls
- [references/pattern-5-virtualize.md](references/pattern-5-virtualize.md) — Virtual scrolling for large lists

**Game Engine:**
- [references/pattern-6-gc-alloc.md](references/pattern-6-gc-alloc.md) — GC pressure from object allocation in hot loops
- [references/pattern-7-gpu-dispose.md](references/pattern-7-gpu-dispose.md) — Three.js GPU resource disposal
- [references/pattern-8-draw-calls.md](references/pattern-8-draw-calls.md) — WebGL/Canvas draw call batching
- [references/pattern-9-object-pool.md](references/pattern-9-object-pool.md) — Sprite/entity object pooling
- [references/pattern-10-fixed-timestep.md](references/pattern-10-fixed-timestep.md) — Fixed timestep physics accumulator
