---
name: experience-engine
description: >
  Apply Justin-sky/experience-engine-skill, the MIT Game Design Constitution distilled from Tynan Sylvester's Designing Games (《体验引擎》) across 10 structured design and diagnostic references: experience engine, elegance/skill, story/agency, decisions/balance, multiplayer Yomi, motivation/interface, market positioning, iteration/greyboxing, team climate, and checklists. Use when designing mechanics, reviewing GDDs/prototypes, diagnosing flow/balance/latency/agency, or evaluating PvP Yomi. Do not use for formal game-math hypothesis validation (route to game-design-theory), frame-level combat timing (route to design-action-combat), or engine scene/MCP execution (route to godot/unity-mcp/unreal-engine-skills). Triggers on: experience-engine, designing games, tynan sylvester, yomi, gdd critique, greybox playtest.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream ships MIT-licensed SKILL.md and 10 numbered reference guides in skills/experience-engine/references/.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Justin-sky/experience-engine-skill
  upstream_commit: 9bf1a6a90fc91aa44d1be35c13c038010c860675
  pinned_at: "2026-12-11"
---
# Experience Engine (`Justin-sky/experience-engine-skill`)

Source-pinned operator guide for `Justin-sky/experience-engine-skill` (`MIT`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Apply Justin-sky/experience-engine-skill, the MIT Game Design Constitution distilled from Tynan Sylvester's Designing Games (《体验引擎》) across 10 structured design and diagnostic references: experience engine, elegance/skill, story/agency, decisions/balance, multiplayer Yomi, motivation/interface, market positioning, iteration/greyboxing, team climate, and checklists. Use when designing mechanics, reviewing GDDs/prototypes, diagnosing flow/balance/latency/agency, or evaluating PvP Yomi. Do not use for formal game-math hypothesis validation (route to game-design-theory), frame-level combat timing (route to design-action-combat), or engine scene/MCP execution (route to godot/unity-mcp/unreal-engine-skills). Triggers on: experience-engine, designing games, tynan sylvester, yomi, gdd critique, greybox playtest.
- **Boundary**: Gate upstream plugin installations (`plugin.json` / `npx skills add`) and external file writes with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Identify which of the 10 `skills/experience-engine/references/` lenses apply (experience trigger, elegance, agency, Yomi, market value curve, iteration)**
3. **Diagnose emotional triggers, atomic skill atoms, trade-off decisions, and flow/pacing bottlenecks before suggesting content additions**
4. **Apply explicit diagnostic checklists (`10-diagnostic-checklists.md`) during GDD reviews, greybox playtests, and studio iteration plans**
5. **Cross-route engine implementation tasks to `godot`, `unity-mcp`, `unreal-engine-skills`, or `phaser`, and combat framing to `design-action-combat`**
6. **Gate upstream `npx skills add` / `plugin.json` installs and project doc overwrites with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
