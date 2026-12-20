# Fast Client/Node GIF Encoding (`gifenc`)

Lightweight pure-JavaScript GIF encoding reference for UI loops, diagram captures, and flat-vector animations where zero-FFmpeg browser or Node.js export is desired.

## Verified Source & License

| Repo | URL | Pinned Commit | Inspected Version | License (SPDX) |
|------|-----|---------------|-------------------|----------------|
| `mattdesl/gifenc` | <https://github.com/mattdesl/gifenc> | `27db5b982dba701ca440b55ea36fad3999040973` | `gifenc` `v1.0.3` | `MIT` |

- Footprint: ~9 KB before gzip; works in both browser and Node.js (ESM + CJS) with built-in PnnQuant color quantization (`quantize`) and palette mapping (`applyPalette`).

## When to Use `gifenc` vs FFmpeg / MP4 / WebM

| Goal | Best Tool | Why |
|------|-----------|-----|
| Flat-color vector graphics, UI recordings, diagram loops directly in browser/Node without FFmpeg | **`gifenc`** | Pure JS, V8-optimized, Web Worker friendly, tiny bundle. |
| Photographic video, smooth gradients, long/high-resolution clips, or dithering control | **FFmpeg** (`palettegen`/`paletteuse`) | `gifenc` has no built-in dithering; FFmpeg handles temporal/spatial dithering and full codecs better. |
| Hero web loops, social clips, accessibility-friendly playback | **MP4 / WebM** | Much smaller files, 24-bit color, native pause/reduced-motion controls. |

## Compact Offline Encoding & Quantization Snippet

```js
import { GIFEncoder, quantize, applyPalette } from "gifenc";

export function encodeFramesToGif(frames, width, height, { delayMs = 80, maxColors = 256, transparent = false } = {}) {
  const format = transparent ? "rgba4444" : "rgb565";
  const gif = GIFEncoder();

  // Compute one shared global palette from the first representative frame when colors stay consistent.
  const sharedPalette = quantize(frames[0], maxColors, { format, oneBitAlpha: transparent });

  for (const rgba of frames) {
    const index = applyPalette(rgba, sharedPalette, format);
    gif.writeFrame(index, width, height, {
      palette: sharedPalette,
      delay: delayMs,
      repeat: 0,
      transparent,
    });
  }

  gif.finish();
  return gif.bytes(); // Uint8Array (or gif.bytesView() to avoid copying).
}
```

## Memory, Palette & Worker Tips

1. **Choose the right pixel format**: `rgb565` (default) gives better color fidelity for flat opaque graphics; `rgb444` is faster at lower quality; `rgba4444` with `oneBitAlpha: true` adds binary transparency (GIF does not support partial alpha).
2. **Reuse a global palette when possible**: computing `quantize()` once for consistent-palette UI captures cuts both CPU time and file size compared to per-frame local palettes.
3. **Avoid extra copies on large exports**: read `gif.bytesView()` instead of `gif.bytes()` when streaming straight into a `Blob` or file write without retaining the encoder afterward.
4. **Parallelize with Web Workers**: for large animations, run `quantize` + `applyPalette` per chunk in workers and feed ordered indexed `Uint8Array` buffers into a single `GIFEncoder()`.
5. **Bound resolution & frame rate**: cap dimensions and use 10–20 fps (e.g., `delayMs = 50..100`) so browser memory and exported GIF size stay manageable.
