#!/usr/bin/env python3
"""Fail-closed static security linter for agent skill catalogs.

Checks a skill root (default: `.agent-skills/`) without executing any scanned
file and without printing secret values:
  1. leaderboardcoup-ioc   — exact JFrog LeaderboardCoup C2/relay/EtherHiding/Windows IOCs
  2. bundled-node-modules  — bundled `node_modules/` directories inside skill packages
  3. native-binary         — PE/ELF/Mach-O magic bytes or `.exe`/`.dll`/`.so`/`.dylib`/`.pyd`
  4. unicode-hidden-control — Unicode tag block (U+E0000..U+E007F) and BiDi override/isolate
                              controls (U+202A..U+202E, U+2066..U+2069) in SKILL.md,
                              SKILL.toon, and scripts
  5. unpinned-remote-exec  — remote pipe-to-shell (`curl|sh`, `wget|sh`, `bash <(curl`,
                              `irm ... | iex`) or unpinned `npx -y` / `npx --yes` in
                              non-test executable scripts

Usage:
  python3 -B scripts/security-lint-skills.py
  python3 -B scripts/security-lint-skills.py --target ~/.agents/skills --json
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

MAX_TEXT_BYTES = 10 * 1024 * 1024
SKIP_DIRS = {".git", "__pycache__"}

SCRIPT_EXTS = {
    ".py", ".sh", ".bash", ".zsh", ".fish", ".js", ".mjs", ".cjs", ".ts",
    ".ps1", ".bat", ".cmd", ".rb", ".pl", ".php",
}
SHELL_EXTS = {".sh", ".bash", ".zsh", ".fish", ".ps1", ".bat", ".cmd"}
NATIVE_BINARY_EXTS = {".exe", ".dll", ".so", ".dylib", ".pyd"}

MACHO_MAGICS = {
    b"\xfe\xed\xfa\xce",
    b"\xfe\xed\xfa\xcf",
    b"\xce\xfa\xed\xfe",
    b"\xcf\xfa\xed\xfe",
    b"\xbe\xba\xfe\xca",
    b"\xca\xfe\xba\xbe",
}

SKIP_TEXT_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".ttf", ".otf",
    ".woff", ".woff2", ".mp3", ".wav", ".mp4", ".webm", ".ogg", ".pdf", ".zip",
    ".tar", ".gz", ".bz2", ".xz", ".7z", ".glb", ".gltf", ".fbx", ".blend",
    ".f32", ".db", ".sqlite", ".sqlite3", ".pyc", ".parquet", ".npy", ".npz",
    ".pt", ".pth", ".onnx", ".safetensors", ".unitypackage", ".psd", ".ai",
    ".wasm",
}

IOC_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("m1xed.onl", re.compile(r"m1xed\.onl", re.I)),
    ("fruit9.wiki", re.compile(r"fruit9\.wiki", re.I)),
    ("fl4vour.onl", re.compile(r"fl4vour\.onl", re.I)),
    ("relay-sync-oxc.surge.sh", re.compile(r"relay-sync-oxc\.surge\.sh", re.I)),
    ("surge.sh", re.compile(r"[a-zA-Z0-9_-]+\.surge\.sh\b", re.I)),
    ("trycloudflare.com", re.compile(r"[a-zA-Z0-9_-]+\.trycloudflare\.com\b", re.I)),
    ("X-Oxc-Client", re.compile(r"x-oxc-client", re.I)),
    ("oxc-0.4.2", re.compile(r"oxc-0\.4\.2(?:-matrix)?", re.I)),
    ("rpc.mevblocker.io", re.compile(r"rpc\.mevblocker\.io", re.I)),
    ("eth_call", re.compile(r"\beth_call\b", re.I)),
    ("dxgibudget", re.compile(r"dxgibudget(?:\.exe)?", re.I)),
    ("icmhost", re.compile(r"icmhost(?:\.exe)?", re.I)),
    ("windows-hosts", re.compile(r"drivers[/\\]etc[/\\]hosts", re.I)),
)

# Byte pre-check keeps text scanning fast across tens of thousands of files.
IOC_FAST_NEEDLES = (
    b"m1xed.onl",
    b"fruit9.wiki",
    b"fl4vour.onl",
    b".surge.sh",
    b".trycloudflare.com",
    b"x-oxc-client",
    b"oxc-0.4.2",
    b"rpc.mevblocker.io",
    b"eth_call",
    b"dxgibudget",
    b"icmhost",
    b"drivers\\etc\\hosts",
    b"drivers/etc/hosts",
)

TAG_BLOCK_RE = re.compile(r"[\U000e0000-\U000e007f]")
BIDI_CONTROL_RE = re.compile(r"[\u202a-\u202e\u2066-\u2069]")

# No non-permissive vendored-license BiDi exceptions remain after de-vendoring.
BIDI_ALLOWLIST: frozenset[str] = frozenset()

NONPERMISSIVE_LICENSE_NAMES = re.compile(r"^(?:LICENSE|COPYING)(?:[._-].*)?$", re.I)
NONPERMISSIVE_LICENSE_RE = re.compile(
    r"(?:GNU\s+AFFERO\s+GENERAL\s+PUBLIC\s+LICENSE"
    r"|GNU\s+GENERAL\s+PUBLIC\s+LICENSE"
    r"|Attribution-NonCommercial"
    r"|Unity\s+Companion\s+License)",
    re.I,
)

SHELL_PRINT_RE = re.compile(r"^\s*(?:echo|printf|warn|info|log|die)\b")
SHELL_COMMENT_RE = re.compile(r"^\s*#")
SCRIPT_COMMENT_RE = re.compile(r"^\s*(?:#|//|\*)")

PIPE_TO_SHELL_RE = re.compile(
    r"(?:\b(?:curl|wget)\b[^|\n]{0,200}\|\s*(?:sudo\s+)?(?:ba|z|da|k)?sh\b"
    r"|\b(?:ba|z)?sh\s+<\(\s*(?:curl|wget)\b"
    r"|\birm\s+https?://[^\n]{0,200}\|\s*(?:iex|Invoke-Expression)\b"
    r"|\bInvoke-Expression\b[^\n]{0,160}(?:WebClient|DownloadString|Invoke-WebRequest|irm|iwr|https?://))",
    re.I,
)
NPX_YES_RE = re.compile(r"\bnpx\s+(?:--yes|-y)\b(.*)$")
EXEC_SINK_RE = re.compile(
    r"\b(?:subprocess|os\.system|os\.popen|execSync|execFile|execFileSync|spawn|spawnSync|child_process|Bun\.spawn|Deno\.Command|system\s*\()"
)
PINNED_PKG_RE = re.compile(r"^(@[^/\s]+/)?[^@\s]+@[0-9][^\s\"']*$")
# Flags before positional package in `npx --yes <flags> <pkg>` that consume one following value.
NPX_VALUE_FLAGS = {"-c", "--call", "--cache", "--userconfig", "--prefix", "--registry"}
NPX_PACKAGE_FLAGS = {"-p", "--package"}


def is_test_file(rel_posix: str) -> bool:
    p = Path(rel_posix)
    parts = {part.lower() for part in p.parts[:-1]}
    if "test" in parts or "tests" in parts or "__tests__" in parts:
        return True
    name = p.name.lower()
    return (
        name.startswith("test_")
        or ".test." in name
        or ".spec." in name
        or "_test." in name
    )


def classify_native_binary(path: Path) -> str | None:
    ext = path.suffix.lower()
    if ext in NATIVE_BINARY_EXTS:
        return f"extension:{ext}"
    try:
        with path.open("rb") as fh:
            head = fh.read(1024)
    except OSError:
        return None
    if len(head) < 4:
        return None
    if head[:4] == b"\x7fELF":
        return "magic:ELF"
    if head[:4] in MACHO_MAGICS:
        if head[:4] == b"\xca\xfe\xba\xbe":
            if len(head) >= 8 and int.from_bytes(head[4:8], "big") > 20:
                return None  # Java class file, not a Mach-O fat binary
        return "magic:Mach-O"
    if head[:2] == b"MZ" and len(head) >= 64:
        pe_off = int.from_bytes(head[60:64], "little")
        if 0 < pe_off < 4096:
            try:
                with path.open("rb") as fh:
                    fh.seek(pe_off)
                    if fh.read(4) == b"PE\x00\x00":
                        return "magic:PE"
            except OSError:
                return None
    return None


def _strip_token(tok: str) -> str:
    return tok.strip("\"'`(),;\\")


def _extract_npx_packages(tail: str) -> list[str]:
    """Extract package specifier(s) targeted by `npx -y/--yes <tail>`."""
    # Stop at shell command separators / embedded JSON delimiters after a single command slice.
    cut = re.split(r"[|;&\n]|\\\"", tail, maxsplit=1)[0]
    tokens = cut.split()
    packages: list[str] = []
    i = 0
    while i < len(tokens):
        tok = _strip_token(tokens[i])
        if not tok:
            i += 1
            continue
        if tok in NPX_PACKAGE_FLAGS:
            if i + 1 < len(tokens):
                packages.append(_strip_token(tokens[i + 1]))
                i += 2
                continue
            return []
        if tok.startswith("--package="):
            packages.append(_strip_token(tok.split("=", 1)[1]))
            i += 1
            continue
        if tok in NPX_VALUE_FLAGS:
            i += 2
            continue
        if tok.startswith("-"):
            i += 1
            continue
        if not packages:
            packages.append(tok)
        break
    return packages


def _find_unpinned_npx_in_line(line: str) -> str | None:
    """Return an unpinned package detail if the line invokes `npx -y/--yes` unpinned."""
    for m in NPX_YES_RE.finditer(line):
        pkgs = _extract_npx_packages(m.group(1))
        if not pkgs:
            return "unpinned npx -y/--yes invocation"
        for pkg in pkgs:
            if not PINNED_PKG_RE.match(pkg):
                return f"unpinned npx package: {pkg}"
    return None


def _scan_text_file(
    rel_posix: str,
    name: str,
    ext: str,
    raw: bytes,
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    low = raw.lower()
    is_script = ext in SCRIPT_EXTS
    is_skill_doc = name in {"SKILL.md", "SKILL.toon"}
    is_test = is_test_file(rel_posix)

    text: str | None = None
    lines: list[str] | None = None

    def get_lines() -> list[str]:
        nonlocal text, lines
        if lines is None:
            text = raw.decode("utf-8", errors="replace")
            lines = text.splitlines()
        return lines

    # 1. Exact LeaderboardCoup IOCs across all text files.
    if any(needle in low for needle in IOC_FAST_NEEDLES):
        for line_no, line in enumerate(get_lines(), 1):
            for label, pat in IOC_PATTERNS:
                if pat.search(line):
                    findings.append({
                        "rule": "leaderboardcoup-ioc",
                        "path": rel_posix,
                        "line": line_no,
                        "detail": f"matched IOC indicator {label}",
                    })

    # 2. Hidden Unicode controls in SKILL.md, SKILL.toon, and executable scripts.
    if (is_skill_doc or is_script) and (b"\xf3\xa0" in raw or b"\xe2\x80" in raw or b"\xe2\x81" in raw):
        for line_no, line in enumerate(get_lines(), 1):
            tag_m = TAG_BLOCK_RE.search(line)
            if tag_m:
                findings.append({
                    "rule": "unicode-hidden-control",
                    "path": rel_posix,
                    "line": line_no,
                    "detail": f"Unicode tag block U+{ord(tag_m.group(0)):04X}",
                })
            if not is_test and rel_posix not in BIDI_ALLOWLIST:
                bidi_m = BIDI_CONTROL_RE.search(line)
                if bidi_m:
                    findings.append({
                        "rule": "unicode-hidden-control",
                        "path": rel_posix,
                        "line": line_no,
                        "detail": f"BiDi override/isolate U+{ord(bidi_m.group(0)):04X}",
                    })

    # 3. Unpinned remote exec in non-test executable scripts.
    if is_script and not is_test:
        is_shell = ext in SHELL_EXTS
        needs_check = (
            b"curl" in low
            or b"wget" in low
            or b"npx" in low
            or b"irm " in low
            or b"invoke-expression" in low
        )
        if needs_check:
            for line_no, line in enumerate(get_lines(), 1):
                if len(line) > 4000:
                    continue
                if is_shell:
                    if SHELL_COMMENT_RE.match(line) or SHELL_PRINT_RE.match(line):
                        continue
                    if PIPE_TO_SHELL_RE.search(line):
                        findings.append({
                            "rule": "unpinned-remote-exec",
                            "path": rel_posix,
                            "line": line_no,
                            "detail": "remote pipe-to-shell command in executable script",
                        })
                    npx_issue = _find_unpinned_npx_in_line(line)
                    if npx_issue:
                        findings.append({
                            "rule": "unpinned-remote-exec",
                            "path": rel_posix,
                            "line": line_no,
                            "detail": npx_issue,
                        })
                else:
                    if SCRIPT_COMMENT_RE.match(line):
                        continue
                    has_sink = bool(EXEC_SINK_RE.search(line))
                    if has_sink and PIPE_TO_SHELL_RE.search(line):
                        findings.append({
                            "rule": "unpinned-remote-exec",
                            "path": rel_posix,
                            "line": line_no,
                            "detail": "remote pipe-to-shell command in execution sink",
                        })
                    if has_sink:
                        npx_issue = _find_unpinned_npx_in_line(line)
                        if npx_issue:
                            findings.append({
                                "rule": "unpinned-remote-exec",
                                "path": rel_posix,
                                "line": line_no,
                                "detail": npx_issue,
                            })

    return findings


def lint_directory(target: Path) -> list[dict[str, Any]]:
    """Statically scan `target` for security-policy violations without executing files."""
    if not target.is_dir():
        raise FileNotFoundError(f"target directory does not exist: {target}")
    root = target.resolve()
    findings: list[dict[str, Any]] = []

    for cur, dirs, files in os.walk(root, followlinks=False):
        cur_path = Path(cur)
        kept_dirs: list[str] = []
        for dname in sorted(dirs):
            if dname in SKIP_DIRS:
                continue
            dpath = cur_path / dname
            if dname == "node_modules":
                findings.append({
                    "rule": "bundled-node-modules",
                    "path": dpath.relative_to(root).as_posix(),
                    "line": 0,
                    "detail": "bundled node_modules directory inside skill package",
                })
                continue
            kept_dirs.append(dname)
        dirs[:] = kept_dirs

        for fname in sorted(files):
            if fname == ".DS_Store":
                continue
            fpath = cur_path / fname
            if fpath.is_symlink():
                continue
            rel_posix = fpath.relative_to(root).as_posix()

            bin_kind = classify_native_binary(fpath)
            if bin_kind:
                findings.append({
                    "rule": "native-binary",
                    "path": rel_posix,
                    "line": 0,
                    "detail": f"disallowed native binary ({bin_kind})",
                })
                continue

            ext = fpath.suffix.lower()
            if ext == ".wasm":
                findings.append({
                    "rule": "bundled-wasm-binary",
                    "path": rel_posix,
                    "line": 0,
                    "detail": "disallowed compiled WebAssembly (.wasm) binary inside skill package",
                })
                continue
            if NONPERMISSIVE_LICENSE_NAMES.match(fname):
                try:
                    lic_text = fpath.read_text(encoding="utf-8", errors="replace")[:8192]
                except OSError:
                    lic_text = ""
                lic_m = NONPERMISSIVE_LICENSE_RE.search(lic_text)
                if lic_m:
                    findings.append({
                        "rule": "vendored-nonpermissive-license",
                        "path": rel_posix,
                        "line": 0,
                        "detail": f"vendored non-permissive license detected: {lic_m.group(0)}",
                    })
            if ext in SKIP_TEXT_EXTS:
                continue
            try:
                if fpath.stat().st_size > MAX_TEXT_BYTES:
                    continue
                raw = fpath.read_bytes()
            except OSError:
                continue
            if b"\x00" in raw[:4096]:
                continue
            findings.extend(_scan_text_file(rel_posix, fname, ext, raw))

    findings.sort(key=lambda f: (f["rule"], f["path"], f["line"], f["detail"]))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="repository root containing .agent-skills (default: repo root)",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="directory to scan (default: <repo-root>/.agent-skills)",
    )
    parser.add_argument("--json", action="store_true", help="emit JSON output")
    args = parser.parse_args(argv)

    target = (args.target.expanduser() if args.target is not None else args.repo_root / ".agent-skills")
    if not target.is_dir():
        print(f"security-lint-skills: target directory missing: {target}", file=sys.stderr)
        return 2

    findings = lint_directory(target)
    if args.json:
        print(json.dumps({"target": str(target), "finding_count": len(findings), "findings": findings}, indent=2))
    elif findings:
        print(f"security-lint-skills: FAIL ({len(findings)} finding(s)) in {target}", file=sys.stderr)
        for item in findings[:50]:
            loc = f"{item['path']}:{item['line']}" if item["line"] else item["path"]
            print(f"  [{item['rule']}] {loc} — {item['detail']}", file=sys.stderr)
        if len(findings) > 50:
            print(f"  ... and {len(findings) - 50} more", file=sys.stderr)
    else:
        print(f"security-lint-skills: OK (0 findings) in {target}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
