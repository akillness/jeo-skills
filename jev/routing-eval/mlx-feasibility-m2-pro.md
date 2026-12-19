# Apple Silicon MLX Feasibility Note — M2 Pro (16GB Unified Memory)

Date: 2026-12-19
Host: Apple M2 Pro, 16 GiB unified memory, ~92 GiB free disk (baseline swap: ~21.4 GiB / 22.5 GiB used, 25–28% system-wide memory free before testing).

## 1. Local Environment Audit (Read-Only)

| Python Binary | Version | `mlx` | `mlx_lm` | `mlx_vlm` | `mlx_metal` | `torch` | `transformers` | `huggingface_hub` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `/opt/homebrew/opt/python@3.14/bin/python3.14` | 3.14.6 | **Yes (`0.31.2`, GPU `Device(gpu, 0)`, Metal True)** | No | No | No | No | No | Yes (`1.17.0`) |
| `/Library/Frameworks/Python.framework/Versions/3.11/bin/python3` | 3.11.5 | No | No | No | No | Yes | No | Yes |
| `/opt/homebrew/opt/python@3.11/bin/python3.11` | 3.11.14 | No | No | No | No | Yes | No | No |
| `/opt/homebrew/opt/python@3.13/bin/python3.13` | 3.13.7 | No | No | No | No | No | No | No |
| `/usr/local/bin/python3` | 3.13.7 | No | No | No | No | No | No | No |
| `/Applications/Xcode.app/.../python3` | 3.9.6 | No | No | No | No | No | No | Yes |

Other relevant Python packages already present in Python 3.14.6: `numpy 2.4.3`, `uvicorn 0.48.0`. Missing: `mlx-lm`, `safetensors`, `transformers`, `fastapi`. No `~/.agents/jev/venv` exists and no Hugging Face `*mlx*` weights are cached.

## 2. Current `llama-server` Baseline vs `qev-0.8b-MLX` (8-bit, ~0.78 GB)

| Dimension | Current `llama-server` (`qev-0.8b-text-Q8_0`) | Hypothetical `qev-0.8b-MLX` (8-bit) |
| --- | --- | --- |
| Weights on disk | 774 MB (`qev-0.8b-text-Q8_0.gguf`) | ~0.78 GB (plus Python deps in dedicated venv) |
| Active RSS | ~43 MB resident (plus mmapped GPU/Metal weights) | ~150–300 MB Python runtime + ~0.78 GB Metal weights |
| Metal sharing with `bge-m3` (622 MB) & `bge-reranker-v2-m3` (663 MB) | Proven stable under LaunchAgents with `-np 1` and `jev-gateway` serialization | Additional MLX Metal allocator arena contending with two `llama-server` Metal contexts |
| `/v1/systemone` contract | Native C++ endpoint (`choice` + `noul`, zero output tokens, LCP prefix caching) | Must implement custom Python HTTP server (`uvicorn`/ASGI) matching exact `/v1/systemone`, `/health`, probability normalization, and timeout semantics |
| Direct `/v1/systemone` latency | `mean=125.0ms`, `p50=108.7ms`, `p95=163.1ms` (5-prompt micro-bench) | Unlikely to beat ~109ms meaningfully enough to justify a separate Python stack |
| Stage-2B 80-case end-to-end | `p50=1892.7ms`, `p95=2168.7ms`, 0 timeouts | Same algorithmic bottleneck (`buildCalibratedStage2Questions` triggers ~19–21 sequential forward passes per prompt inside `llama-server` when `reranker` is off) |

## 3. Recommendation

- **Do NOT migrate `qev-0.8b` from `llama-server` to MLX right now.**
- Keep `qev-0.8b-text-Q8_0` on `llama-server` (already `p50=108.7ms` direct `/v1/systemone` and lowest RAM footprint on a swap-pressured 16 GB M2 Pro) paired with `bge-m3` + `bge-reranker-v2-m3` (default `jev-v2`: `p50=731.7ms`) and opt-in `systemone/gemini-decision-2` fallback for oversized (`>36K` chars) or failed local Stage-2B calls.
- Higher-ROI experiments before touching MLX (require owner approval):
  1. Benchmark `--cache-ram N` on `llama-server` (currently `prompt cache disabled by default` for decision models) to shrink the 1.89s Stage-2B median.
  2. Reconcile `routing-index.v1.json` (1,039 skills) with the 595-skill catalog snapshot and test why `qev-0.8b` Stage-2B beat `bge-reranker-v2-m3` on `R@5` (`72.4%` vs `62.8%`) and `MI IntentCov` (`80.0%` vs `63.3%`).
  3. Only revisit MLX if consolidating embed + rerank + decision inside one MLX process (to avoid 3 separate Metal allocators) or if testing an MLX-native checkpoint unavailable in GGUF. No packages were installed globally.
