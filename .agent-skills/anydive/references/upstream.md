# AnyDive Upstream Reference

- **Repository**: <https://github.com/jd-opensource/AnyDive>
- **Pinned Commit**: `e6c9c64167d2bded9086efecdc753cf6e1047db5` (`2026-12-19`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository (skip LFS installer/video): `GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --branch main https://github.com/jd-opensource/AnyDive.git`
- Desktop builds: macOS Apple silicon DMG (`macos-v0.1.0-preview.2`) and Windows 11 x64 preview installer (`windows-v0.1.0-preview.2`) — verify SHA-256 checksums before running
- RUA & mock checks: Python 3.11 venv + `pip install -r requirements-test.txt`, `python -m benchmarks list`, `unittest discover -s benchmarks/tests -q`, `benchmarks/sim/rosworld/check_stream.py`

## Key Architecture & Concepts

- **Unified CUA + RUA Framework**: Combines real-time interruptible voice control for desktop/Android Computer-Use Agents with simulated robotics (LIBERO single-arm, RoboDojo dual-arm, ROSWorld VM keyboard/mouse).
- **Preview vs Control & Interruption**: Holds the next input on local speech detection, tracks sent characters if typing is interrupted, and supports read-only side questions before resuming.
- **HTTP/WebSocket Consoles**: Ports `8772` (LIBERO), `8773` (RoboDojo), and `8774` (ROSWorld) expose `/state`, `/eye`, `/frames`, `/voice`, `/instruction`, `/stop`, `/clear`, and `/reset` with matching `Origin` enforcement on writes.
- **Boundaries**: Route on-device iPhone Swift voice control to `stardive`, OS accessibility-tree-only CLI refs to `agent-desktop`, and OCR desktop automation to `typesafe-computer-use` or `agent-s`.
