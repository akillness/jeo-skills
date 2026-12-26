# Upstream Provenance: `huggingface/funes`

## Pinned Snapshot

- **Repository**: <https://github.com/huggingface/funes>
- **Default Branch**: `main`
- **Pinned Commit (`main` HEAD)**: `3d02a042dc17d7af27f290b11220755cc63b2824` (`2026-12-16T08:52:58Z`, David Corvoysier, `"review: name the CI runners that skip the GPU tests"`)
- **Source Manifest Version**: `1.15.0+dev` (`Cargo.toml`)
- **Latest GitHub Release**: `v1.15.0` (`aab6d52dbb628c72b3f0787e8873033925ece9be`, published `2026-12-09T08:39:54Z`; `main` HEAD is `24` commits ahead / `0` behind `v1.15.0`)
- **Pinned At**: `2026-12-27`
- **License**: `Apache-2.0` (`LICENSE`, 11,350 bytes; `Cargo.toml` declares `license = "Apache-2.0"`)
- **Additional External Dependencies**:
  - Optional local embedding/reranking models (not bundled; fetched on first use into standard HF cache): `BAAI/bge-small-en-v1.5`, `intfloat/multilingual-e5-small`, `Alibaba-NLP/gte-reranker-modernbert-base`.
  - Maintained agent integrations live in a separate repository (`https://github.com/huggingface/funes-integrations`) and install on demand via `funes add`.
  - Secret scanner (`https://github.com/trufflesecurity/trufflehog`) is external and required for `funes push` and `funes scrub`.
- **Vendoring Policy**: Zero upstream source code, binaries, models, or assets are vendored into `jeo-skills`.

## Architecture Summary

- **Single Rust Binary (`Cargo.toml`, pinned `rust-toolchain.toml` `1.99.1`)**: layers under `src/` cover `traces`, `hub`, `memory`, `commands`, `ui`, `agents`, `inference`, `chunk`, and `scan`.
- **Storage (`lance = 15.0.0`, `arrow-* = 59`, `object_store = 0.14.2`)**: append-only Lance dataset at `$FUNES_HOME/memory/chunks.lance/` retaining raw verbatim text alongside embeddings, FTS index, and IVF_PQ vector index. Remote datasets sync over `hf://` via `hf-hub = 1.0.0` with Xet caching and CAS commits.
- **Inference Backends (`src/inference.rs`)**:
  - Default features `["blas", "metal", "cuda"]`: hand-written BERT/ModernBERT forwards on Accelerate (macOS) or pure-Rust `faer` (Linux/Windows); Metal MPSGraph fp16 on macOS 15+ (`32+` texts / `8+` pairs); dynamic CUDA/cuBLAS loading on Linux (`src/inference/cuda/kernels.ptx`, ASCII PTX verified by test against `kernels.cu` SHA-256). No ML runtime or CUDA toolkit needed at build time.
  - Optional `--no-default-features --features onnx`: `fastembed`/`ort` reference backend.
- **Retrieval Pipeline**: deterministic parse (`funes-jsonl` turns) → chunk → local embed → hybrid vector + BM25 RRF fusion → optional cross-encoder rerank when fused pool (`--candidates`, default `30`) exceeds `-k` (default `8`), returning full exchange frames.
- **MCP Server (`src/commands/mcp.rs`, `rmcp = 3`)**: strictly read-only stdio transport; unloads idle models after `15` minutes (`MODELS_IDLE`).

## CLI, MCP, Models, and Environment Reference

| Surface | Key Entries | Notes |
|---|---|---|
| Read CLI | `recall`, `get`, `sessions`, `scan`, `sketch`, `status` | Uniform agent-format output across TTY and pipe; stale-install notice on stderr |
| Write / Lifecycle CLI | `index` (`--check`, `--multilingual`, `--no-thinking`), `compact`, `push` (`--sessions`, `--compact`), `scrub`, `export`, `bind`, `add`, `remove`, `update` | `push` exits `2` when all chunks are withheld by TruffleHog; `compact` runs automatically after `500` unindexed pushed rows |
| One-Shot Grounding | `funes ask claude\|codex "<question>" [--memory ...]` | Recalls locally, embeds passages in prompt, disables tools/MCP; sends passages to the CLI's provider |
| MCP (`funes mcp [memory]`) | `recall`, `get`, `sessions`, `scan`, `sketch`, `status` | Read-only stdio; `#[serde(deny_unknown_fields)]` rejects unknown/retired parameters |
| Models | `BAAI/bge-small-en-v1.5`, `intfloat/multilingual-e5-small` (`--multilingual`), `Alibaba-NLP/gte-reranker-modernbert-base` | One embedding model per memory; changing model requires rebuilding from transcripts |
| Key Env Vars | `FUNES_HOME`, `FUNES_BIN`, `FUNES_MEMORY`, `FUNES_INTEGRATIONS`, `FUNES_TRUFFLEHOG`, `HF_TOKEN` / `HUGGING_FACE_HUB_TOKEN` / `HUGGINGFACE_TOKEN` / `HF_TOKEN_PATH`, `HF_HUB_DISABLE_IMPLICIT_TOKEN`, `HF_HOME`, `HF_HUB_CACHE`, `HF_HUB_USER_AGENT_ORIGIN`, `DO_NOT_TRACK`, `FUNES_NO_TELEMETRY`, `NO_COLOR`, `COLUMNS` | `FUNES_HOME` does not relocate integrations, model caches, or `~/.funes/install-id` |

## Security & Privacy Boundaries

- **Fail-closed TruffleHog egress gate (`src/scan.rs`)**: `funes push` requires TruffleHog on `PATH` or `FUNES_TRUFFLEHOG`, runs offline (`--no-verification --no-update --fail --fail-on-scan-errors --results=verified,unknown,unverified`), reconstructs full blocks across chunks, redacts `PLAIN` findings, withholds non-redactable/encoded findings, and fails closed if TruffleHog is missing, crashes, or emits unexpected output. Exit code `2` indicates nothing remained to publish.
- **Local `funes scrub` limits**: repairs only the local Lance dataset (`[REDACTED:<detector>]` or dropped block) and removes older Lance versions on disk (even when zero findings occur). Never modifies an already-published remote; rotate leaked credentials immediately and delete/recreate/re-push the Hub repo if compromised.
- **Unredacted local `funes export`**: omitting `--memory` reads raw local memory even when bound to a Hub memory. Passing `--memory <user|org>/funes-memory` reads the pushed (redacted) remote and fails rather than falling back to local unredacted memory if unreachable.
- **Integration trust (`src/agents/registry.rs`)**: verifies `SHA256SUMS`, caps archives at `16 MiB`, refuses files writable by group/other (`mode & 0o022 != 0`) or owned by another UID (`libc::geteuid()`), refuses cross-publisher overwrites without `funes remove`, and requires interactive confirmation (refusing off-terminal) for non-catalog `--from` or `$FUNES_INTEGRATIONS` sources.
- **Untrusted remote memories (`SECURITY.md`)**: recalled passages enter agent context and can carry prompt injection. Use per-call `--memory org/repo` for third-party memories rather than `funes bind`.
- **Hub privacy & anonymous install id (`src/hub.rs`)**: repos created by `funes` are **private by default**. First run creates a random UUID in `~/.funes/install-id` sent solely to the Hub in `HF_HUB_USER_AGENT_ORIGIN` (`funes/<version>; install/<uuid>; os/<os>`). Set `DO_NOT_TRACK=1` or `FUNES_NO_TELEMETRY=1` to omit install id and OS.
- **Same-bucket checksum caveat (`docs/installation.md`)**: release `SHA256SUMS` sits in the same Hugging Face bucket (`https://huggingface.co/buckets/huggingface/funes/`), protecting against corrupt/truncated downloads rather than bucket compromise. Building from pinned source (`3d02a042`) avoids trusting prebuilt bucket binaries.

## Security Audit Summary (`3d02a042`, 167 Files)

- **Verdict**: CLEAN — **0 findings** from `scripts/security-lint-skills.py` and **0 genuine security blockers** across all `167` files (`163` text, `4` binary).
- **IOC / Exfil / Control Checks**: `0` LeaderboardCoup IOCs, `0` Telegram/Discord/Slack/webhook endpoints, `0` credential/SSH/AWS/browser-cookie/wallet exfiltration, `0` hidden Unicode Tag/BiDi/zero-width controls, `0` native OS binaries, `0` obfuscated loaders.
- **Binary Inventory (4 files)**: `docs/img/logo.png`, `docs/img/ask.gif`, `docs/img/recall.gif`, `docs/img/cross-agents.gif` only. `src/inference/cuda/kernels.ptx` is plain ASCII PTX generated from `kernels.cu` with embedded SHA-256 verification.
- **Reviewed Benign Hits**:
  - `README.md`, `docs/installation.md`, `scripts/install.sh`, `scripts/install.ps1`, `src/memory/card.rs`: upstream installer documentation/scripts verifying `VERSION` and `SHA256SUMS` before replacing the binary (this skill deliberately omits literal pipe-to-shell commands).
  - `src/inference/{blas,metal,cuda}*.rs`, `src/agents/registry.rs`, `src/commands/add.rs`: bounded `unsafe` FFI calls for Apple Accelerate/MPSGraph, dynamic CUDA/cuBLAS loading, `libc::geteuid()`, and platform stack/file APIs.
  - `src/scan.rs`, `src/commands/push.rs`, `tests/scrub*.rs`: offline TruffleHog invocation and `ssh-keygen` synthetic test fixtures.
  - `scripts/install-rustup.sh`: SHA-256-pinned CI rustup download (`1.29.3`).

## Overlap Disambiguation

| Tool / Skill | Scope & Runtime | When to Prefer |
|---|---|---|
| `funes` | Single Rust binary, append-only Lance dataset, verbatim recall (no LLM at ingest), local BLAS/Metal/CUDA embeddings & reranking, read-only stdio MCP, TruffleHog-gated private HF Hub sync, ATIF v1.7 export | Exact provenance recall across coding agents, zero-LLM indexing, optional Hub dataset sharing, or ATIF trajectory export |
| `thedotmack-mem` | Node/Bun daemon (`:37777`), SQLite FTS5 + Chroma, LLM-compressed observations + hook injection | Proactive context injection and compressed observation timelines |
| `agent-beacon` | Go collector/endpoint, optional Beacon Cloud, trace replay, lenses, candidate promotion | Managed trace collection and curated candidate-memory promotion workflows |
| `memsearch` | Markdown-canonical memory indexed in Milvus | Editable Markdown-first memory backed by Milvus |
| `okf-agent-memory` | Git-native OKF v0.2 Go CLI and stdio MCP | Structured project-memory atoms versioned directly in Git |
| `mirabase` | Apache-2.0 Agentic Dropbox ("files in, memory out") | Shared human+agent document workspace converting uploaded files to memory |
| `mex` | Repo-local `.mex/` structural living wiki + code graph | Codebase-anchored architecture notes, drift detection, and symbol graphs |
| `agent-memory-architecture` | Product-neutral memory design patterns | Selecting or designing tiered core/recall/archival memory backends |
