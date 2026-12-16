---
name: llmfit
description: >
  Operate AlexsJones/llmfit (v1.1.26, MIT) to inspect detected hardware, rank model fit, estimate single-node plans and storage, plan multi-node GPU cluster placement (Kubernetes/Ray/cluster.toml for vLLM), run the local REST API or web dashboard, and separate formula-based estimates from measured benchmarks. Use when a user asks what LLMs fit a machine or GPU cluster, how much RAM/VRAM a model needs, which runtime is plausible, or whether a result is measured versus estimated. Do not use this skill to install binaries, pull models, benchmark a provider, or submit community results without explicit approval.
allowed-tools: Bash Read
permissions: [env]
compatibility: Requires a llmfit binary or source checkout; GPU/runtime/cluster availability is host-dependent. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.1.26"
  source: https://github.com/AlexsJones/llmfit
  upstream_commit: acf199869fa85d409fdb2fdc10a8edbd1a5cf922
  pinned_at: "2026-12-17"
---

# llmfit operator

## When to use this skill

Use this skill for source-grounded, node-local and multi-node GPU cluster model-fit decisions: hardware inventory, fit verdicts, score/ranking output, hardware profiles, plan and storage estimates, multi-node vLLM cluster planning (`llmfit cluster init` / `plan` / `place`), and read-only REST/web queries. It keeps formula-based estimates separate from measured inference.

Route generic service or inference performance tuning to `performance-optimization`. Route `Qwen4-35B-A3B` Fable-5 distill setup to `awesome-free-fable` and Strata desktop/engine pack management to `strata`.

## Instructions

1. **Run the offline gate first.** From the repository root run `python3 .agent-skills/llmfit/scripts/preflight.py --json`; from an installed skill root run `python3 "$SKILLS_ROOT/llmfit/scripts/preflight.py" --json`. Add `--repo PATH --expect-commit FULL_SHA` only when checking a supplied source checkout. The helper never starts llmfit or invokes network/provider work.
2. **Establish binary and scope.** Run `llmfit --version` and `llmfit --help`; if unavailable, stop at an install/source-build handoff (`brew install AlexsJones/llmfit/llmfit`, `winget`, `scoop`, `port`, or `cargo`). Do not run an installer (`curl ... | sh`), package manager, `cargo build`, container pull, or model download without explicit approval.
3. **Capture read-only hardware evidence.** Run `llmfit system --json`; use `llmfit doctor` only for a diagnostic request. Load [references/upstream.md](references/upstream.md) for the pinned platform probe, cluster mode, and capability matrix.
4. **Run a static fit query.** Prefer `llmfit recommend --json --limit N` (optionally a supported `--use-case`) or `llmfit fit --json -n N`; use `llmfit info "MODEL"` for one row. Keep tok/s, prefill, and TTFT labeled as estimates unless output explicitly reports measured (`✓`) confidence.
5. **Apply the source thresholds.** `memory_required / memory_available` gives Perfect at ≤0.60, Good at ≤0.85, Marginal at ≤0.98, and Too Tight above 0.98. `recommended_ram_gb` does not alter the verdict; offload paths cap at Good, and Too Tight is not a runnable claim. Consult the reference for estimation caveats.
6. **Compare capacity, single-node plans, and GPU cluster placement consistently.** Use global capacity overrides before `fit`, or a validated hardware profile for speed-relevant simulation. For a named model use `llmfit plan "MODEL" --context 8192 --json`, keeping quantization/context fixed when comparing `plan` and `fit`. For multi-node vLLM capacity planning, use `llmfit cluster init --kubernetes` / `--ray-url` / hand-written `cluster.toml`, then `llmfit cluster plan <family>` or `llmfit cluster place -w <model> -w <model>` (whole GPUs only; never share one GPU across two models; prefer HTTPS/SSH tunnel for non-local Ray dashboards and never write `RAY_AUTH_TOKEN` into `cluster.toml`). Storage output is capacity arithmetic, not free-disk evidence.
7. **Keep API, dashboard, and side effects distinct.** A loopback `serve` plus GET routes (and `llmfit-web` dashboard) is read-only after an approved launch; `/api/v1/plan` is still an estimate. Downloads, TUI/provider pulls, `llmfit bench`, Kubernetes/Ray cluster discovery writes (`cluster.toml`), credentials/network, and `--share` PR creation require separate approval; use `llmfit bench --all --share --dry-run` for share payload preview.
8. **Return an evidence-backed conclusion.** Include exact commands, host/profile/override/cluster inputs, model/quant/context, fit level/run mode, estimate basis/confidence, and whether a measured run occurred. Never report estimated throughput as a benchmark.

## Examples

```sh
# Offline inventory before any upstream command
python3 .agent-skills/llmfit/scripts/preflight.py --json

# Read-only host inventory and top coding candidates
llmfit system --json
llmfit recommend --json --use-case coding --limit 5

# Capacity simulation and one reproducible model plan
llmfit --memory=24G --ram=64G --cpu-cores=16 fit --json -n 10
llmfit plan "Qwen/Qwen3-4B-MLX-4bit" --context 8192 --json

# Multi-node GPU cluster planning (preview; whole GPUs only; read-only after cluster.toml exists)
llmfit cluster plan <family>
llmfit cluster place -w <model-a> -w <model-b>
```

## Best practices

- Preserve raw JSON alongside summaries as the audit trail for detected hardware and estimate provenance.
- Prefer validated profiles over capacity flags when memory bandwidth or fp16 throughput matters.
- Treat Perfect/Good/Marginal as fit pressure, not quality or speed guarantees; report run mode and confidence (`✓` measured vs estimated).
- Keep `doctor` for bug reports, keep API/web access loopback-only unless an approved design says otherwise, and avoid plain HTTP for remote Ray dashboards.

## References

- [Pinned llmfit command, cluster, hardware, threshold, estimate, API, and safety matrix](references/upstream.md)
- [Upstream CLI documentation at the pinned commit](https://raw.githubusercontent.com/AlexsJones/llmfit/acf199869fa85d409fdb2fdc10a8edbd1a5cf922/docs/cli.md)
- [Upstream cluster mode guide at the pinned commit](https://raw.githubusercontent.com/AlexsJones/llmfit/acf199869fa85d409fdb2fdc10a8edbd1a5cf922/docs/cluster.md)
- [Upstream scoring and estimate model](https://raw.githubusercontent.com/AlexsJones/llmfit/acf199869fa85d409fdb2fdc10a8edbd1a5cf922/docs/how-it-works.md)
- [Upstream platform limits](https://raw.githubusercontent.com/AlexsJones/llmfit/acf199869fa85d409fdb2fdc10a8edbd1a5cf922/docs/platform-support.md)
- [Upstream MIT license](https://raw.githubusercontent.com/AlexsJones/llmfit/acf199869fa85d409fdb2fdc10a8edbd1a5cf922/LICENSE)
