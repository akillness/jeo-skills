#!/usr/bin/env python3
"""Offline contract, route-out, and preflight safety tests for the rustworkx skill."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / ".agent-skills"
SKILL_NAME = "rustworkx"
SKILL_DIR = SKILLS_ROOT / SKILL_NAME
PREFLIGHT_PY = SKILL_DIR / "scripts" / "preflight.py"

PINNED_REPO = "Qiskit/rustworkx"
PINNED_RELEASE = "0.18.1"
PINNED_COMMIT = "736a1bc382ef15a4c864b068d433436fb6dfaf5d"
PINNED_LICENSE = "Apache-2.0"
MAX_TOON_BYTES = 1536
MAX_DESCRIPTION_CHARS = 1024

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
LINK_RE = re.compile(r"!?\[[^\]\n]*\]\(<?([^\s)>]+)>?(?:\s+\"[^\"]*\")?\)")
BACKTICK_RE = re.compile(r"`([a-z0-9][a-z0-9-]*)`")

EXPECTED_REL_FILES = frozenset({
    "SKILL.md",
    "SKILL.toon",
    "references/source.json",
    "references/python-api-and-migration.md",
    "references/rust-core-and-petgraph.md",
    "references/algorithms-and-patterns.md",
    "references/route-outs.md",
    "scripts/preflight.py",
    "evals/evals.json",
})
FORBIDDEN_VENDORED_EXTS = frozenset({
    ".rs", ".pyi", ".so", ".dylib", ".dll", ".exe", ".pyd", ".whl", ".tar", ".gz", ".zip", ".png", ".jpg",
})
REQUIRED_EVAL_IDS = frozenset({
    "pydigraph-pydag-index-semantics",
    "networkx-migration-pitfalls",
    "core-algorithms-and-performance",
    "rustworkx-core-and-petgraph",
    "route-out-boundaries",
    "offline-preflight-safety",
})


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


def run_preflight_guarded(*args: str) -> subprocess.CompletedProcess[str]:
    runner = (
        "import runpy, sys\n"
        "def forbid(event, args):\n"
        "    if event.startswith('socket.') or event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.exec'):\n"
        "        raise RuntimeError('forbidden offline event: ' + event)\n"
        "sys.addaudithook(forbid)\n"
        "script = sys.argv.pop(1)\n"
        "sys.argv[0] = script\n"
        "runpy.run_path(script, run_name='__main__')\n"
    )
    return subprocess.run(
        [sys.executable, "-B", "-c", runner, str(PREFLIGHT_PY), *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )


def snapshot_tree(root: Path) -> dict[str, bytes | str]:
    snap: dict[str, bytes | str] = {}
    for entry in sorted(root.rglob("*")):
        rel = entry.relative_to(root).as_posix()
        if os.path.islink(entry):
            snap[rel] = f"SYMLINK:{os.readlink(entry)}"
        elif entry.is_file():
            snap[rel] = entry.read_bytes()
        elif entry.is_dir():
            snap[rel] = "DIR"
    return snap


class RustworkxSkillTest(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.catalog_names = {s["name"] for s in self.manifest["skills"]}

    def test_zero_vendored_upstream_files(self) -> None:
        actual = {
            p.relative_to(SKILL_DIR).as_posix()
            for p in SKILL_DIR.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        }
        self.assertEqual(actual, EXPECTED_REL_FILES)
        for rel in actual:
            self.assertNotIn(Path(rel).suffix.lower(), FORBIDDEN_VENDORED_EXTS)

    def test_frontmatter_links_and_skill_md_contract(self) -> None:
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        fm, body = parse_frontmatter(skill_md)

        self.assertEqual(fm["name"], SKILL_NAME)
        self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
        self.assertEqual(fm["license"], PINNED_LICENSE)
        self.assertEqual(fm["metadata"]["source"], f"https://github.com/{PINNED_REPO}")
        self.assertEqual(fm["metadata"]["upstream_commit"], PINNED_COMMIT)
        self.assertEqual(str(fm["metadata"]["release_tag"]), PINNED_RELEASE)
        self.assertTrue(HEX40.fullmatch(fm["metadata"]["upstream_commit"]))
        for forbidden in ("category", "subcategory", "tags", "relationships"):
            self.assertNotIn(forbidden, fm)
            self.assertNotIn(forbidden, fm.get("metadata", {}))

        desc = " ".join(str(fm["description"]).split())
        self.assertTrue(25 <= len(desc) <= MAX_DESCRIPTION_CHARS)
        self.assertNotIn("|", desc)
        for section in (
            "## When to use this skill",
            "## Quickstart install",
            "## Core index-based semantics",
            "## Instructions",
            "## References",
        ):
            self.assertIn(section, body)

        resolved_root = SKILL_DIR.resolve()
        for doc in SKILL_DIR.rglob("*.md"):
            for target in LINK_RE.findall(doc.read_text(encoding="utf-8")):
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                resolved = (doc.parent / unquote(parsed.path)).resolve()
                self.assertTrue(resolved.is_relative_to(resolved_root), f"Link escapes bundle: {doc}: {target}")
                self.assertTrue(resolved.is_file(), f"Broken local link: {doc}: {target}")

    def test_skill_toon_contract_and_size(self) -> None:
        raw = (SKILL_DIR / "SKILL.toon").read_bytes()
        self.assertLessEqual(len(raw), MAX_TOON_BYTES, f"SKILL.toon exceeds {MAX_TOON_BYTES}B: {len(raw)}")
        self.assertLessEqual(len(raw), 1600)
        text = raw.decode("utf-8")
        lines = text.splitlines()
        self.assertEqual(lines[0], f"N:{SKILL_NAME}")
        self.assertTrue(any(line.startswith("D:") for line in lines[1:]))
        self.assertTrue(any(line.startswith("G:") for line in lines[1:]))
        self.assertIn(PINNED_COMMIT, text)
        self.assertIn("preflight.py", text)

    def test_source_json_schema_and_pinning(self) -> None:
        src = json.loads((SKILL_DIR / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(src["schema_version"], 1)
        self.assertEqual(src["skill"], SKILL_NAME)
        self.assertEqual(src["repository"], PINNED_REPO)
        self.assertEqual(src["release_tag"], PINNED_RELEASE)
        self.assertEqual(src["commit"], PINNED_COMMIT)
        self.assertEqual(src["license"], PINNED_LICENSE)
        self.assertIn("official_urls", src)
        for key in ("repository", "release", "docs", "pypi", "crates_io", "security"):
            self.assertTrue(str(src["official_urls"].get(key, "")).startswith("https://"))

        files = src["files"]
        self.assertEqual(len(files), 12)
        seen_paths: set[str] = set()
        for item in files:
            path = item["path"]
            self.assertNotIn(path, seen_paths)
            seen_paths.add(path)
            self.assertTrue(HEX64.fullmatch(item["sha256"]))
            self.assertGreater(item["size"], 0)
            self.assertEqual(item["url"], f"https://github.com/{PINNED_REPO}/blob/{PINNED_COMMIT}/{path}")

    def test_manifest_registration_route_outs_and_attribution(self) -> None:
        self.assertEqual(self.manifest["skill_count"], len(self.manifest["skills"]))
        self.assertGreaterEqual(self.manifest["skill_count"], 636)
        entry = next((s for s in self.manifest["skills"] if s["name"] == SKILL_NAME), None)
        self.assertIsNotNone(entry)
        self.assertEqual(entry["category"], "research")
        self.assertEqual(entry["subcategory"], "data-analysis")
        self.assertEqual(entry["interface"], "library")
        self.assertEqual(entry["path"], f"{SKILL_NAME}/SKILL.md")
        self.assertEqual(entry["source"], f"https://github.com/{PINNED_REPO}")
        self.assertIn(SKILL_NAME, self.manifest["categories"]["research"])
        self.assertIn(SKILL_NAME, self.manifest["subcategories"]["research"]["data-analysis"])
        self.assertNotIn(SKILL_NAME, self.manifest.get("retired_skills", {}))

        fm, _ = parse_frontmatter((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(" ".join(entry["description"].split()), " ".join(str(fm["description"]).split()))

        grp = self.manifest["relationship_groups"]["graph-algorithms-and-scientific-compute"]
        self.assertIn("mode", grp)
        self.assertIn("note", grp)
        self.assertNotIn("description", grp)
        self.assertIn(SKILL_NAME, grp["members"])
        for member in grp["members"]:
            self.assertIn(member, self.catalog_names)

        # Every backticked slug in the route-outs table's second column must exist in skills.json.
        route_outs = (SKILL_DIR / "references" / "route-outs.md").read_text(encoding="utf-8")
        checked_slugs: set[str] = set()
        for line in route_outs.splitlines():
            if not line.startswith("|") or line.startswith("| Workload") or line.startswith("|---"):
                continue
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) >= 2:
                for slug in BACKTICK_RE.findall(cols[1]):
                    checked_slugs.add(slug)
                    self.assertIn(slug, self.catalog_names, f"Unknown route-out slug: {slug}")
        self.assertGreaterEqual(len(checked_slugs), 15)

        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        for token in (SKILL_NAME, PINNED_REPO, PINNED_COMMIT, PINNED_LICENSE):
            self.assertIn(token, attribution)

    def test_evals_json_schema_and_coverage(self) -> None:
        data = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(data["skill_name"], SKILL_NAME)
        ids = {ev["id"] for ev in data["evals"]}
        self.assertTrue(REQUIRED_EVAL_IDS.issubset(ids))
        for ev in data["evals"]:
            self.assertTrue(ev["prompt"].strip())
            self.assertTrue(ev["expected_output"].strip())
            self.assertGreaterEqual(len(ev["assertions"]), 2)

    def test_preflight_empty_python_rust_symlink_and_secret_probes(self) -> None:
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        base = Path(tempfile.mkdtemp(prefix="rx-preflight-test-", dir=tmp_base)).resolve()
        try:
            # 1. Empty directory
            empty_dir = base / "empty"
            empty_dir.mkdir()
            before_empty = snapshot_tree(empty_dir)
            proc = run_preflight_guarded("--json", "--project-dir", str(empty_dir))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "ok")
            self.assertTrue(payload["offline"])
            self.assertTrue(payload["read_only"])
            self.assertFalse(payload["runtime_verified"])
            self.assertEqual(payload["project"]["manifests_found"], [])
            self.assertEqual(payload["project"]["detected_tracks"], [])
            self.assertTrue(payload["bundle"]["all_files_present"])
            self.assertTrue(payload["bundle"]["toon_within_limit"])
            self.assertTrue(payload["bundle"]["source_pin_valid"])
            self.assertEqual(payload["bundle"]["source_file_digest_count"], 12)
            self.assertNotIn(str(empty_dir), proc.stdout)
            self.assertEqual(before_empty, snapshot_tree(empty_dir))

            # 2. Python project with fake secrets in .env and comments
            py_dir = base / "pyproj"
            py_dir.mkdir()
            secret_env = "FAKE_ENV_SECRET_VALUE_987654"
            secret_toml = "FAKE_TOML_TOKEN_112233"
            (py_dir / ".env").write_text(f"API_KEY={secret_env}\n", encoding="utf-8")
            (py_dir / "secrets.txt").write_text("TOP_SECRET_FILE_555666\n", encoding="utf-8")
            (py_dir / "api_key.pem").write_text("PRIVATE_KEY_SENTINEL_777888\n", encoding="utf-8")
            (py_dir / "pyproject.toml").write_text(
                f"# {secret_toml}\n"
                "[project]\n"
                "name = 'demo'\n"
                "dependencies = [\n"
                "  'rustworkx>=0.18.0',\n"
                "  'networkx>=3.2',\n"
                "  'numpy>=1.26',\n"
                "]\n"
                "[project.optional-dependencies]\n"
                "viz = ['matplotlib>=3.8', 'pillow>=10']\n",
                encoding="utf-8",
            )
            (py_dir / "requirements.txt").write_text(
                f"# {secret_toml}\nrustworkx==0.18.1\n",
                encoding="utf-8",
            )
            before_py = snapshot_tree(py_dir)
            proc = run_preflight_guarded("--json", "--project-dir", str(py_dir))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            for sentinel in (secret_env, secret_toml, "TOP_SECRET_FILE_555666", "PRIVATE_KEY_SENTINEL_777888", str(py_dir)):
                self.assertNotIn(sentinel, proc.stdout)
                self.assertNotIn(sentinel, proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["project"]["detected_tracks"], ["python"])
            self.assertTrue(payload["project"]["python_deps"]["rustworkx"]["declared"])
            self.assertTrue(payload["project"]["python_deps"]["networkx"]["declared"])
            self.assertTrue(payload["project"]["python_deps"]["matplotlib"]["declared"])
            self.assertEqual(before_py, snapshot_tree(py_dir))

            # 3. Rust project
            rs_dir = base / "rsproj"
            rs_dir.mkdir()
            rust_secret = "FAKE_RUST_SECRET_444555"
            (rs_dir / "Cargo.toml").write_text(
                f"# {rust_secret}\n"
                "[package]\n"
                "name = 'demo-graph'\n"
                "version = '0.1.0'\n"
                "[dependencies]\n"
                "rustworkx-core = '0.18.1'\n"
                "petgraph = { version = '0.8' }\n",
                encoding="utf-8",
            )
            before_rs = snapshot_tree(rs_dir)
            proc = run_preflight_guarded("--json", "--project-dir", str(rs_dir))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertNotIn(rust_secret, proc.stdout)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["project"]["detected_tracks"], ["rust"])
            self.assertTrue(payload["project"]["rust_deps"]["rustworkx-core"]["declared"])
            self.assertIn("0.18.1", payload["project"]["rust_deps"]["rustworkx-core"]["specs"])
            self.assertTrue(payload["project"]["rust_deps"]["petgraph"]["declared"])
            self.assertEqual(before_rs, snapshot_tree(rs_dir))

            # 4. Symlink escape attempt inside --project-dir AND symlinked --project-dir
            outside = base / "outside"
            outside.mkdir()
            outside_secret = "OUTSIDE_SYMLINK_SECRET_999000"
            outside_file = outside / "secret.toml"
            outside_file.write_text(
                f"[dependencies]\n# {outside_secret}\nrustworkx-core = '0.18.1'\n",
                encoding="utf-8",
            )
            escape_dir = base / "escape"
            escape_dir.mkdir()
            os.symlink(outside_file, escape_dir / "Cargo.toml")
            before_esc = snapshot_tree(escape_dir)
            proc = run_preflight_guarded("--json", "--project-dir", str(escape_dir))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertNotIn(outside_secret, proc.stdout)
            payload = json.loads(proc.stdout)
            self.assertFalse(payload["project"]["rust_deps"]["rustworkx-core"]["declared"])
            self.assertEqual(
                payload["project"]["symlinks_rejected"],
                [{"file": "Cargo.toml", "reason": "symlink_rejected"}],
            )
            self.assertEqual(before_esc, snapshot_tree(escape_dir))

            dir_link = base / "link-to-empty"
            os.symlink(empty_dir, dir_link)
            proc = run_preflight_guarded("--json", "--project-dir", str(dir_link))
            self.assertEqual(proc.returncode, 2)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "error")
            self.assertEqual(payload["error"], "project_dir_symlink_rejected")
        finally:
            shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
