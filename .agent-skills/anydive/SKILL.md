---
name: anydive
description: >
  Operate jd-opensource/AnyDive (Apache-2.0), Joy Future Academy's Anything-Use Agent (AUA) framework unifying Computer-Use Agents (macOS DMG, Windows 11 preview, AndroidWorld) and Robot-Use Agents (LIBERO, RoboDojo, ROSWorld on Isaac Sim 5.1) with interruptible real-time voice control (Preview vs Control mode, HTTP/WebSocket console /state, /eye, /frames, /voice, /instruction, /stop, /clear, /reset). Use when installing AnyDive desktop voice control, launching RUA benchmarks, or running simulator-free mock checks (unittest discover -s benchmarks/tests, check_stream.py). Do not use for on-device iPhone Swift voice control (route to stardive), OS accessibility-tree-only CLI refs (route to agent-desktop), or OCR desktop automation (route to typesafe-computer-use or agent-s). Triggers on: anydive, anything-use agent, rua libero robodojo rosworld, interruptible voice computer control.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Desktop builds target Apple silicon macOS and Windows 11 x64 preview; RUA benchmarks require Linux Python 3.11 (plus NVIDIA GPU and Isaac Sim 5.1 for RoboDojo/ROSWorld).
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/jd-opensource/AnyDive
  upstream_commit: e6c9c64167d2bded9086efecdc753cf6e1047db5
  pinned_at: "2026-12-19"
---
# AnyDive (`jd-opensource/AnyDive`)

Source-pinned operator guide for `jd-opensource/AnyDive` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate jd-opensource/AnyDive (Apache-2.0), Joy Future Academy's Anything-Use Agent (AUA) framework unifying Computer-Use Agents (macOS DMG, Windows 11 preview, AndroidWorld) and Robot-Use Agents (LIBERO, RoboDojo, ROSWorld on Isaac Sim 5.1) with interruptible real-time voice control (Preview vs Control mode, HTTP/WebSocket console /state, /eye, /frames, /voice, /instruction, /stop, /clear, /reset). Use when installing AnyDive desktop voice control, launching RUA benchmarks, or running simulator-free mock checks (unittest discover -s benchmarks/tests, check_stream.py). Do not use for on-device iPhone Swift voice control (route to stardive), OS accessibility-tree-only CLI refs (route to agent-desktop), or OCR desktop automation (route to typesafe-computer-use or agent-s). Triggers on: anydive, anything-use agent, rua libero robodojo rosworld, interruptible voice computer control.
- **License & Boundary**: `Apache-2.0`; keep zero upstream binaries, DMGs, videos, or simulator assets vendored in `jeo-skills`. Cloud vision/voice providers receive prompts, screen captures, and audio — start in Preview mode on a non-sensitive desktop, verify release SHA-256 checksums before installing unsigned/ad-hoc builds, keep `robodojo_http_bridge.py` bound to `127.0.0.1`, and gate installers, permissions, `OMNI_KIT_ACCEPT_EULA=YES`, and live Control mode with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify release SHA-256 checksums (`artifacts/anydive-macos-arm64/` or release notes) before installing unsigned/ad-hoc DMG or EXE builds; clone with `GIT_LFS_SKIP_SMUDGE=1` for RUA demos**
3. **Start with simulator-free mock checks (`unittest discover -s benchmarks/tests -q`, `benchmarks/sim/rosworld/check_stream.py`) before spinning up Isaac Sim or live simulators**
4. **Use **Preview** mode on a non-sensitive desktop first when configuring cloud vision/voice providers because instructions, screen images, and audio leave the host**
5. **Keep `robodojo_http_bridge.py` bound to `127.0.0.1` (private network only), pass matching `Origin` headers on write requests (`POST /instruction`, `/stop`, `/clear`, `/reset`), and verify `/state` `frame_seq`**
6. **Gate installer runs, macOS Screen Capture/Accessibility/Microphone permissions, `OMNI_KIT_ACCEPT_EULA=YES`, and live **Control** mode execution with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
