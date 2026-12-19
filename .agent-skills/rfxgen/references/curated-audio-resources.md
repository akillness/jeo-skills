# Curated Audio Resources & License Gate Checklist

External retro SFX, chiptune music, and community recording sources to pair with `rfxgen`. Treat every third-party audio download as a license-gated asset.

## Resource Roles & Provenance

| Resource | URL | Best Use | License / Provenance Gate |
| --- | --- | --- | --- |
| sfxr.me | <https://sfxr.me> | Fast browser retro SFX prototyping (jump, coin, explosion, laser, hit, powerup, blip). Companion to local `rfxgen` CLI when iterating quickly in a browser. | Procedurally synthesized waveforms from your own parameters are typically safe to ship (check tool page notice for any updates). Keep preset/seed notes or save `.rfx` equivalents for reproducibility. |
| BeepBox | <https://www.beepbox.co> | Browser chiptune/loop music composer with URL-encoded songs and WAV/MP3/MIDI/JSON exports. | Original compositions you author belong to you (check site notice). Do **not** import copyrighted MIDI, stems, or recognizable melodies without explicit rights. Archive the song URL and JSON source next to exported audio. |
| Freesound | <https://freesound.org> | Community foley, ambience, impacts, UI clicks, and organic sound effects. | **Strict per-file license gate required.** Never assume all Freesound uploads are CC0 — licenses vary per individual recording. |

## Per-File Audio License Gate Checklist (`freesound.org`)

Check and record the license badge on the exact download page for **every** file before committing it into a project:

| License Tier | Commercial Build | Required Action |
| --- | --- | --- |
| **CC0** (Public Domain Dedication) | **Allowed** | No legal credit required, but still log exact sound ID, title, uploader, URL, license (`CC0`), and download date in `ASSET_LOG.md` for future audits. |
| **CC BY 3.0 / CC BY 4.0** | **Allowed with attribution** | Mandatory credit in `CREDITS.md`: sound title, creator name, exact Freesound URL, license name + link, and note whether the file was trimmed, layered, or processed. Verify no third-party trademarked dialogue/music is inside the sample. |
| **CC BY-NC** (NonCommercial), **Sampling+**, or **Unknown / Ambiguous** | **BLOCK** | Do **not** ship in commercial or monetized builds (including ads/IAP/Steam). Quarantine in scratch-only prototype folders or replace with CC0, `rfxgen` synthesis, or an original recording before release. |

### Quick Audit Entry Template (`ASSET_LOG.md` / `CREDITS.md`)

```markdown
- `[asset_key.wav]` — "[Sound Title]" by [Creator] via Freesound (`https://freesound.org/s/[id]/`), License: [CC0 | CC BY 3.0 | CC BY 4.0], Edited: [trimmed / normalized / pitch-shifted / none], Checked: [YYYY-MM-DD]
```

## Offline Audio Export & Integration Hygiene

- **Channel layout**: Export 3D/positional gameplay SFX as **mono** (so panning and attenuation work properly in game engines); reserve **stereo** for BGM, UI stereo sweeteners, and non-positional ambience.
- **Format pipeline**: Archive lossless masters at **44.1 kHz or 48 kHz, 16-bit PCM WAV** (keep `.rfx` parameter files and BeepBox JSON/URLs beside them). Encode runtime playback copies to OGG/Vorbis or Opus (or compressed platform banks) only at build/import time.
- **Headroom & overlap**: Leave **`-1 dBFS` to `-3 dBFS` peak headroom** on individual SFX so simultaneous overlapping triggers (rapid coin pickups, multi-hit bursts) do not clip the master bus.
- **Trim & loop hygiene**: Strip leading silence on transient SFX so audio fires on the exact gameplay frame; verify zero-crossing or crossfade boundaries on looping BGM/ambience to prevent clicks.
- **Notice of scope**: Route coding-agent terminal notification sounds to `game-sounds`, not runtime game SFX asset packs.
