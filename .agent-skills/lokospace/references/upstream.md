# Upstream Provenance: `xingrui7878-crypto/LokoSpace-AI-Desktop`

- **Repository**: <https://github.com/xingrui7878-crypto/LokoSpace-AI-Desktop>
- **Pinned Commit**: `46dc68ce6575986cedfb0352192add4506f276a1` (`2026-12-24T23:40:42Z`)
- **Branch**: `main`
- **Packages**: `@lokospace/sdk` v`3.9.0`, `@lokospace/kernel` v`3.7.0`, `@lokospace/schema` v`3.7.0`, `@lokospace/ui-slots` v`3.7.0`
- **License**: `MIT` (`Copyright (c) 2026 LokoSpace Contributors`) for the open-source SDK/starter only; closed-source Desktop/Mobile binary and hosted MCP (`https://mcp.sheverai.com/mcp`) are separate proprietary SheverAI services.
- **Interface**: `hybrid` (TypeScript Dual-Face plugin SDK + offline CLI demos; optional proprietary desktop host & hosted HTTP MCP)

## Monorepo Layout & Seven Orthogonal Axes

| Axis / Package | Layer | Key APIs |
|---|---|---|
| **X1** `@lokospace/kernel` (`3.7.0`) | Micro-kernel IoC & reversible effects | `LokoKernel`, `LokoContext`, `LokoService`, `LokoFiber`, `LokoEffectScope`, zero-eval `safe-expr.ts`, 5-layer patch composer |
| **X2** `@lokospace/sdk/host` (`3.9.0`) | Agent presets & tool governance | `defineAgentPreset`, `defineTool`, `ctx.presets`, `ctx.tools.guard`, `ctx.systemPrompt`, `ctx.skills` |
| **X3** `@lokospace/sdk` (`3.9.0`) | Dual-Face Host/Client bridge | `createDualFaceManifest`, `ctx.rpc`, `ctx.resources`, `ctx.sessions.deliver` |
| **X4** `@lokospace/ui-slots` (`3.7.0`) | Fractal UI slots & React bindings | `LOKO_SLOT_CATALOG`, `LokoSlotCore`, `LokoSlotOutlet`, `LokoSlotChainOutlet`, `createClientSlotHelper` |
| **X5** `@lokospace/sdk/host` | Session projections & steering | `defineProjection`, `ctx.projections`, `LokoSessionDeliveryMode` (`queue`, `steer`, `{ inject }`) |
| **X6** `@lokospace/schema` (`3.7.0`) | Config schema & hot-reload diffing | `LokoSchema`, `validateConfig`, `toFormDescriptor`, `diffVolatileChanges`, `definePatchBundle` |
| **X7** DevKit / Blueprint (`blueprint/`, `slot-protocol/`) | Headless sandbox & `AppBlueprint v1` | `blueprint/blueprint.schema.json`, `loko-capabilities.json`, `anti-fake-audit.ts`, `loko-light-app-builder`, `loko-plugin-porting` |

## Offline Examples & Verification

- `npm ci && npm run demo` executes `demo.ts` against `examples/loko-weekly-work/src/host.ts` (mock storage/RPC, deterministic task extraction, revision `0 -> 1` readback).
- `npm run demo:adapter` executes `examples/quote-adapter/demo.ts` against standalone `pricing.ts` and SDK wrapper `host.ts` (safe-integer pricing + `TypeError` check).
- Node.js 22+ recommended for root starter demos (`@lokospace/sdk` declares `engines.node >=20`, optional React 18/19 peer dep).

## Static Security Audit Summary (2026-12-25)

- **194 files audited** at `46dc68ce6575986cedfb0352192add4506f276a1` (zero code executed).
- `0` LeaderboardCoup IOCs, `0` Unicode tag block or BiDi controls, `0` native binaries, `0` `preinstall`/`postinstall` lifecycle scripts, `0` `curl|sh` or unpinned `npx -y`.
- `0` dynamic code execution / shell sinks: all 5 `exec(` matches occur in `packages/sdk/slot-protocol/anti-fake-audit.ts` and are `RegExp.exec()` calls; `packages/kernel/src/safe-expr.ts` explicitly rejects `__proto__`, `prototype`, and `constructor`.
- External URLs inspected across code/JSON/HTML: only npm lockfile tarballs, JSON Schema URIs, `example.com` placeholders, GitHub, `lokospace.{com,dev,ai}`, `sheverai.com`, and `https://mcp.sheverai.com/mcp`.

## Proprietary Boundary Warning

The GitHub repository contains only the open-source MIT SDK, blueprints, examples, and documentation. Downloading LokoSpace Desktop v2.5.0/Mobile binaries (`https://sheverai.com/lokospace/download/`) or connecting coding agents to the hosted MCP endpoint (`https://mcp.sheverai.com/mcp`) crosses into proprietary third-party SheverAI infrastructure and requires explicit user confirmation and data-residency review.

## Sibling Comparison Matrix

| Skill | Primary Role | License / Hosting |
|---|---|---|
| `lokospace` | Dual-Face TypeScript plugin SDK, `AppBlueprint v1`, SOP plugin packaging | `MIT` SDK (desktop binary & hosted MCP proprietary) |
| `openbot` | Self-hostable enterprise AI coworker workspace (AG-UI, MCP, K8s Helm) | `MIT` app template (CopilotKit Intelligence separate) |
| `orca` | Git-worktree parallel coding-agent IDE & CLI | Desktop app + CLI |
| `herdr` | Single-binary Rust terminal multiplexer daemon for coding agents | `Apache-2.0` |
| `alma` | Cross-platform Go+Mygo/mobile GUI client & `alma-server` harness for `herdr` | `MIT` (plus disclosed 3rd-party notices) |
| `openmausbot` | Electron chat-room AI bot team with per-bot VMs | `Apache-2.0` |
