---
name: lokospace
description: >
  Operate xingrui7878-crypto/LokoSpace-AI-Desktop (@lokospace/sdk v3.9.0, @lokospace/kernel/schema/ui-slots v3.7.0, MIT), the open-source TypeScript seven-axis Dual-Face (Host and Client) plugin SDK, fractal UI slot protocol, AppBlueprint v1 schema, safe expression microkernel, and offline developer starter for LokoSpace AI Desktop SOP and multi-agent workflows. Use when developing, porting, or testing LokoSpace plugins (npm ci && npm run demo or demo:adapter), authoring loko v2 manifests and AppBlueprint v1 specs, or evaluating SDK vs proprietary client boundaries. Clearly separate the MIT open-source SDK from the closed-source LokoSpace Desktop binary (sheverai.com) and hosted MCP (https://mcp.sheverai.com/mcp). Differentiate from openbot, orca, herdr, alma, and openmausbot. Triggers on: lokospace, @lokospace/sdk, loko-light-app-builder, loko-plugin-porting, lokospace plugin, dual-face plugin sdk.
allowed-tools: Read Glob Grep Bash
compatibility: Offline preflight runs in Python 3.10+. Upstream MIT plugin starter and demos require Node.js 22+ and npm (@lokospace/sdk declares node >=20, optional React 18/19 peer dependency). Optional closed-source LokoSpace Desktop client and hosted MCP endpoint (https://mcp.sheverai.com/mcp) are separate proprietary services.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/xingrui7878-crypto/LokoSpace-AI-Desktop
  upstream_commit: 46dc68ce6575986cedfb0352192add4506f276a1
  pinned_at: "2026-12-25"
---

# LokoSpace Plugin SDK (`xingrui7878-crypto/LokoSpace-AI-Desktop`)

Source-pinned operator guide for `xingrui7878-crypto/LokoSpace-AI-Desktop` (`@lokospace/sdk` v`3.9.0`, `@lokospace/{kernel,schema,ui-slots}` v`3.7.0`, `MIT`), pinned at `46dc68ce6575986cedfb0352192add4506f276a1` (`2026-12-24T23:40:42Z`). Zero upstream source code, blueprints, or assets are vendored into `jeo-skills`.

## When to use this skill

- **Local MIT plugin development & offline demos (`demo.ts`, `examples/`)**: scaffold and test Dual-Face Host/Client plugins against Node.js 22+ with zero cloud sign-in using `examples/loko-weekly-work` (`npm run demo`) and `examples/quote-adapter` (`npm run demo:adapter`).
- **Seven-axis SDK & `AppBlueprint v1` authoring (`packages/*`)**: work with `@lokospace/kernel` (IoC microkernel, reversible effect scopes, 5-layer patch engine, zero-eval `safe-expr.ts`), `@lokospace/schema` (config schemas, credential reference guard, volatile diffing), `@lokospace/ui-slots` (fractal React slot outlets), and `@lokospace/sdk` (`defineHostPlugin`, `defineAgentPreset`, `defineTool`, `blueprint/blueprint.schema.json`, `slot-protocol/`).
- **Upstream build & porting workflows**: follow `packages/sdk/skills/loko-light-app-builder/SKILL.md` (program-first `AppBlueprint v1` order, 4-gate `loko-devkit blueprint lint`) and `packages/sdk/skills/loko-plugin-porting/SKILL.md` (fail-closed license check, Mode A Dual-Face vs Mode B sidecar, `package.json["loko"]` `manifestVersion: 2`).
- **Sibling & Overlap Disambiguation**:
  - `openbot`: self-hostable CopilotKit/AG-UI/MCP enterprise coworker workspace on Docker Compose and Kubernetes Helm.
  - `orca`: Git-worktree parallel coding-agent orchestration IDE and CLI for isolated branch fleets.
  - `herdr`: zero-Electron Rust terminal multiplexer daemon hosting coding-agent panes over local/SSH sockets.
  - `alma`: cross-platform Go+Mygo/mobile GUI client and `alma-server` harness for `herdr`.
  - `openmausbot`: local-first Electron chat-room AI bot team with per-bot VMs.

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/nonsymlink/path/to/LokoSpace-AI-Desktop` to verify all 12 pinned upstream SHA-256 digests in `references/source.json` (`runtime_verified=false`).

2. **Enforce the MIT SDK vs proprietary Desktop/MCP boundary**:
   - **Open-source MIT scope**: only this repository's `packages/{kernel,schema,ui-slots,sdk}`, `examples/`, `demo.ts`, and docs are `MIT` (`Copyright (c) 2026 LokoSpace Contributors`). All demos run offline locally with Node.js 22+.
   - **Closed-source / hosted scope**: LokoSpace Desktop v2.5.0 / Mobile installers (`sheverai.com/lokospace/download/`), marketplace billing/payouts, and the hosted remote MCP endpoint (`https://mcp.sheverai.com/mcp`) are **separate proprietary SheverAI services**.
   - Never register `https://mcp.sheverai.com/mcp` in Codex or Claude Code, download proprietary desktop installers, or send enterprise/private data to hosted LokoSpace endpoints without explicit user confirmation and data-residency review.

3. **Follow the 7-axis Dual-Face plugin contract**:
   - Declare `package.json["loko"]` with `manifestVersion: 2`, explicit `defaultMode` (`"api"` for raw JSON/state-machine calls vs `"kernel"` for interactive agent toolchain), exact `capabilities` and `permissions` matching `packages/sdk/loko-capabilities.json`, and `billing.default`.
   - Choose **Mode A (Pure Dual-Face)** when there is no `node:fs`, `child_process`, or local server, or **Mode B (Thin Host + Managed Sidecar)** when wrapping local backends (`ctx.runtime.spawnService`).
   - Follow `loko-plugin-porting` fail-closed license gating before porting third-party code: copy permissive `LICENSE`/`NOTICE` into `THIRD_PARTY_LICENSES/<pkg>/`; stop on strong copyleft (`AGPL*`, `GPL*`, `SSPL*`), unlicensed, or obfuscated bundles without explicit authorization.
   - Keep `packages/kernel/src/safe-expr.ts` prototype-traversal restrictions intact (no dynamic `eval`, `new Function`, `__proto__`, `prototype`, or `constructor` access).

4. **Test offline with the starter demos before integrating with any host**:
   - Run `npm ci && npm run demo` (`demo.ts` + `examples/loko-weekly-work/src/host.ts`) to verify RPC registration, storage draft save/readback, and revision increments.
   - Run `npm run demo:adapter` (`examples/quote-adapter/demo.ts`) to verify safe-integer pricing adaptation and `TypeError` input validation.
   - For `AppBlueprint v1` specs, verify the program-first sequence (requirement cards -> function catalog -> UI regions -> bindings -> logic -> orchestration -> entities) rather than emitting CRUD-only form collections.

5. **Gate all mutating and external actions with explicit user confirmation**:
   - Confirm with the user before cloning the repo, running `npm ci`, downloading proprietary desktop/mobile installers from `sheverai.com`, running `codex mcp add lokospace --url https://mcp.sheverai.com/mcp` or `claude mcp add --transport http lokospace https://mcp.sheverai.com/mcp`, publishing plugins to the marketplace, or sending customer data to remote services.

## Examples

- **Verify a local `LokoSpace-AI-Desktop` checkout against the 12 pinned SHA-256 digests**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/LokoSpace-AI-Desktop --json
  ```
- **Run offline MIT starter demos (Node.js 22+, zero cloud login)**:
  ```bash
  npm ci
  npm run demo
  npm run demo:adapter
  ```
- **Typecheck core kernel and schema packages**:
  ```bash
  npm --workspace @lokospace/kernel run typecheck
  npm --workspace @lokospace/schema run typecheck
  ```

## Best practices

- Keep standalone business logic (such as `examples/quote-adapter/pricing.ts`) decoupled from LokoSpace RPC wrappers so it stays unit-testable outside the proprietary desktop host.
- Use `orca` for parallel Git-worktree coding fleets, `herdr`/`alma` for multi-agent terminal/chat sessions, and `openbot` when you need a self-hostable open-source server/Kubernetes coworker platform instead of a closed-source desktop host.
- Check `packages/sdk/loko-capabilities.json` and `CAPABILITY-MAP.md` before declaring plugin permissions, and treat `deliveryMode` (`workspace`, `share`, `editable`, `plugin`, `reference`, `embedded`) acceptance criteria as contract checks.
- Keep credentials out of plugin packages and use `@lokospace/schema` credential references rather than hardcoded API keys.
- Retain the `MIT` copyright and permission notice (`Copyright (c) 2026 LokoSpace Contributors`) when distributing copies of the SDK packages.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, 4-package layout, 7-axis architecture, offline demos, 194-file security audit summary, MIT vs proprietary boundary, and sibling comparison matrix.
- [references/source.json](references/source.json) — verified SHA-256 digests and GitHub blob URLs for 12 audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, proprietary-boundary, Dual-Face porting, and offline SHA-256 verification eval scenarios.
