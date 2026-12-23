# Upstream Provenance: `rektdeckard/departure-mono`

- **Repository**: <https://github.com/rektdeckard/departure-mono>
- **Homepage**: <https://departuremono.com/>
- **Version**: `1.500.0` (`package.json`)
- **Branch**: `main`
- **Pinned Commit**: `75152a3f1e6dacdd248a6c397c97dbf27e33eea0` (`2025-05-25T21:19:14Z`)
- **Pinned At**: `2026-12-23`
- **Verified License**: Dual-scope `MIT AND OFL-1.1`
  - Root `LICENSE`: `MIT` (website and build tooling)
  - `public/assets/LICENSE`: **SIL Open Font License Version 1.1 (`OFL-1.1`)** (font software)

## Installation Channels (`README.md`)

- Homebrew: `brew install font-departure-mono`
- Nix: `nix profile install github:NixOS/nixpkgs#departure-mono`
- NixOS: `fonts.packages = [ pkgs.departure-mono ];`
- Manual: upstream release archives in `public/assets/` (never vendored here).

## Build Script (`scripts/assemble.ts`)

- Reads `./scripts/charlist.txt` and emits `src/lib/charmap.json` before Vite `dev` / `build`.
- Note `package.json` invokes `pnpm dlx tsx ./scripts/assemble.ts`; keep repo operations strictly inside an approved local clone.

## Security Notes

- Audited via GitHub API on `2026-12-23`; zero IOCs, zero Unicode tag/BiDi characters, zero executable native binaries.

## Sibling Routing

- Complementary color palette -> `flexoki`
- Typography scale & token governance -> `design-system`
- Editorial/anti-default font pairing -> `frontend-design`
