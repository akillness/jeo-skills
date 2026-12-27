# Route-outs for `pdd-kit`

Every slug referenced below exists in `.agent-skills/skills.json`. Route requests to the narrower catalog skill when formal software-verification backends from `githubnext/pdd-kit` are not what the task requires.

| Request / Intent | Route to | Why not `pdd-kit` |
|---|---|---|
| Prose/markdown Spec-Driven Development (`specify` CLI, `/speckit.constitution`, `/speckit.specify`, `/speckit.tasks`) | `spec-kit` | `spec-kit` drives markdown specs across coding agents without formal mathematical proof backends or `trust-gate` enforcement. |
| Methodology-only formally verified coding workflow and stale-aware verification ledger (`DeadInternetStudios/100x-engineer-skill`) | `100x-engineer` | `100x-engineer` provides general agent methodology rather than `githubnext/pdd-kit`'s CLI, 6 registered backends, `ast_grep`, and `trust-gate.mjs`. |
| Anthropic Rattle dependently-typed systems language, AnTT cubical prover, or formal x86-64/Linux model | `rattle` | `rattle` targets `anthropics/rattle` research-preview toolchains rather than PDD Kit's in-place Rust/TS/C/C#/Go/Lean/TLA+ backends. |
| Pure mathematics or complexity-theory Lean 4 proof repositories | `pequalnp-proofs` | `pequalnp-proofs` focuses on mathematical proof exploration rather than shipping verified application/service code. |
| Spec-first ambiguity gating and drift-aware execution loop without formal verifiers | `ooo` | `ooo` freezes prose requirements and gates drift without running TLC, Verus, LemmaScript, Pulse, or Gobra. |
| Red-green-refactor unit/integration tests or risk-based testing policy | `tdd`, `testing-strategies` | Tests check examples and regressions; they do not provide mathematical proofs over all spec-covered inputs. |
| General coding-agent workflows, subagents, worktrees, or approval-gated harnesses | `superpowers`, `agentic-skills`, `aidlc-workflows` | General delivery lifecycles coordinate engineering work without PDD Kit's proof backends or `spec-quality` mutation gates. |
| Synthesizing specs from chat, slicing vertical tickets, or visual plan/diff review | `to-spec`, `to-tickets`, `plannotator` | Planning and review helpers do not write formal contracts, run verifiers, or emit `trust-gate.mjs`. |
| Packet-first planning router or custom agent-harness factory | `bmad`, `revfactory-harness` | Multi-agent planning and harness generation sit upstream of formal code verification. |

## Detailed Boundaries

### `spec-kit` vs `pdd-kit`
- Choose `spec-kit` when the deliverable is an executable-prose SDD pipeline (`/speckit.*`) without formal proofs.
- Stay in `pdd-kit` when the user wants mathematical proofs tied directly to source code (or TLC/Apalache protocol models tied via trace replay) and CI `trust-gate` checks.

### `100x-engineer` vs `pdd-kit`
- Choose `100x-engineer` for its standalone ledger methodology when not adopting `githubnext/pdd-kit`.
- Stay in `pdd-kit` for installing, planning, proving, and shipping with `pdd-kit` (`0.0.20`), `pdd-kit tool`, `ast_grep`, and registered backends.

### `rattle` and `pequalnp-proofs` vs `pdd-kit`
- Route `anthropics/rattle` / AnTT / `x86-model` work to `rattle`, and pure math / complexity proofs in Lean 4 to `pequalnp-proofs`.
- Stay in `pdd-kit` when building or verifying software products in Lean (default), Rust (`verus`), TypeScript (`lemmascript`), C (`pulse-c`), C# (`pulse-csharp`), Go (`gobra`), or TLA+ (`tla`).

### `tdd` and `testing-strategies` vs `pdd-kit`
- Route "tests only" requests to `tdd` or `testing-strategies`.
- Stay in `pdd-kit` when tests (SPOTs, differential tests, trace replay) complement formal verification or verify a trusted boundary explicitly labeled `Tested` or `Trusted`.

### `superpowers`, `agentic-skills`, `aidlc-workflows`, `ooo`, `to-spec`, `to-tickets`, `plannotator`, `bmad`, `revfactory-harness`
- Use these for general process, ticketing, visual markdown review, or custom harness authoring.
- Use `pdd-kit` when the core deliverable is a `plans/` + `research/` proof pair gated by `pdd-kit tool plan check`, `spec-quality`, independent review, and `trust-gate --check`.
