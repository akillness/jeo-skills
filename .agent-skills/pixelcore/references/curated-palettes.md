# Curated Pixel-Art Palettes & Credit Gate

External palette reference tailored to `pixelcore` procedural WebGL2 palette-snap workflows.

## Curated Resource & Credit Gate

| Resource | URL | Role | License / Credit Gate |
| --- | --- | --- | --- |
| Lospec | <https://lospec.com> | Community-curated pixel-art palettes, palette list exports, tutorials, and browser pixel tools. | Check each individual palette page for creator notes, and verify license separately for any Lospec tools, sprites, or tutorial assets. While bare color hex lists are typically treated as uncopyrightable facts, **credit the palette name, creator handle, and Lospec URL in `CREDITS.md`** whenever shipping a recognizable community palette. |

### Attribution Snippet (`CREDITS.md`)

```markdown
## Color Palette
- **[Palette Name]** by [Creator Handle] — `https://lospec.com/palette-list/[palette-slug]`
```

## Offline Palette Selection & Export Checklist (`pixelcore`)

1. **Choose palette size by gameplay readability**:
   - **4–8 colors** (1-bit / 2-bit / Game Boy style): maximum stylistic restraint and instant silhouette parsing; relies heavily on value contrast and dithering.
   - **16 colors** (retro console baseline): strong fit for small sprites, crisp tiles, and readable foreground/background separation.
   - **32–64 colors** (rich lit pixel art): recommended headroom for `pixelcore` deferred 2D key/lamp/shadow/bounce lighting so palette snap retains smooth hue ramps without harsh banding.
2. **Verify value-ramp separation before hue**:
   - Preview the palette in grayscale. Ensure **background depth planes**, **walkable terrain**, **player/actors**, and **hazards/projectiles** occupy distinct luminance bands.
   - Test contrast for deuteranopia/protanopia so interactive states never rely on red-vs-green hue alone.
3. **Prefer hue-shifted ramps**:
   - Shift shadows cooler (toward blue/violet/teal) and highlights warmer (toward yellow/peach/cream) rather than blending linearly toward pure black or pure white. Hue shifting keeps midtones lively under `pixelcore` `paintSurface(shape, form, material)` lighting passes.
4. **Pick consistent export formats**:
   - **`.hex`**: plain newline-separated hex codes — fastest import into `pixelcore` JS/TS palette arrays.
   - **1 px-tall PNG strip**: ideal for LUT / WebGL2 shader palette-snap sampling (disable mipmaps and use `NEAREST` filtering).
   - **`.gpl` / `.ase`**: parity imports for GIMP, LibreSprite, or Aseprite when authoring hybrid reference frames or UI icons.
5. **Lock one canonical palette per scene**:
   - Keep a single palette source file committed alongside the `pixelcore` project, reserve 1–2 high-saturation accent entries exclusively for threats/pickups/UI focus, and verify via `shot --strict` / `look` rounds that bloom does not wash out dark outline tones.
