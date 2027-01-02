#!/usr/bin/env python3
"""Offline packaging, provenance, route-out, and preflight contract tests for pdd-kit."""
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
SKILL_NAME = "pdd-kit"
SKILL_DIR = SKILLS_ROOT / SKILL_NAME
REPO_NAME = "githubnext/pdd-kit"
PINNED_COMMIT = "74543c6415e80b6c2c367ef8100eaeee650cc80d"
PINNED_RELEASE = "0.0.20"
LICENSE = "MIT"
CATEGORY = "engineering"
SUBCATEGORY = "code-quality"
MAX_TOON_BYTES = 1536
TASK_MAX_TOON_BYTES = 1600

EXPECTED_FILES = {
    "SKILL.md",
    "SKILL.toon",
    "evals/evals.json",
    "references/route-outs.md",
    "references/source.json",
    "references/upstream.md",
    "scripts/preflight.py",
}
REQUIRED_TOOLS = {"pdd-kit", "node", "npm", "git", "curl", "gh", "lake", "cargo", "go", "dotnet", "java"}
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
LINK_RE = re.compile(r"!?\[[^\]\n]*\]\(<?([^\s)>]+)>?(?:\s+\"[^\"]*\")?\)")
PIPE_TO_SHELL_RE = re.compile(
    r"(?:(?:curl|wget)[^\n|]{0,200}\|\s*(?:ba|z|da|k)?sh\b|(?:irm|iwr)[^\n|]{0,200}\|\s*iex\b)",
    re.I,
)
DISALLOWED_BINARY_EXTS = {".exe", ".dll", ".so", ".dylib", ".pyd", ".png", ".jpg", ".webp", ".woff", ".woff2", ".wasm"}
LOCAL_PATH_RE = re.compile(r"(/Users/|/home/)")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


def run_preflight_guarded(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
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
        [sys.executable, "-B", "-c", runner, str(script), *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )


class PddKitSkillTest(unittest.TestCase):
    def test_catalog_registration_and_relationship_group(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        self.assertGreaterEqual(manifest["skill_count"], 636)

        by_name = {s["name"]: s for s in manifest["skills"]}
        self.assertIn(SKILL_NAME, by_name)
        entry = by_name[SKILL_NAME]
        self.assertEqual(entry["category"], CATEGORY)
        self.assertEqual(entry["subcategory"], SUBCATEGORY)
        self.assertEqual(entry["interface"], "cli")
        self.assertEqual(entry["path"], f"{SKILL_NAME}/SKILL.md")
        self.assertIn(SKILL_NAME, manifest["categories"][CATEGORY])
        self.assertIn(SKILL_NAME, manifest["subcategories"][CATEGORY][SUBCATEGORY])
        self.assertNotIn(SKILL_NAME, manifest.get("retired_skills", {}))

        group = manifest["relationship_groups"]["formal-verification-and-proofs"]
        self.assertEqual(set(group.keys()), {"mode", "members", "note"})
        self.assertEqual(group["mode"], "adjacent")
        self.assertTrue({"100x-engineer", "rattle", SKILL_NAME} <= set(group["members"]))

    def test_clean_room_file_inventory_and_hygiene(self) -> None:
        actual_files = {
            p.relative_to(SKILL_DIR).as_posix()
            for p in SKILL_DIR.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        }
        self.assertEqual(actual_files, EXPECTED_FILES)
        for rel in sorted(actual_files):
            path = SKILL_DIR / rel
            self.assertNotIn(path.suffix.lower(), DISALLOWED_BINARY_EXTS, f"Disallowed binary asset: {rel}")
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(PIPE_TO_SHELL_RE.search(text), f"Pipe-to-shell snippet in {rel}")
            self.assertIsNone(LOCAL_PATH_RE.search(text), f"Local user path in {rel}")

    def test_frontmatter_sections_links_and_toon(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        manifest_entry = next(s for s in manifest["skills"] if s["name"] == SKILL_NAME)

        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        fm, body = parse_frontmatter(skill_md)
        self.assertEqual(fm["name"], SKILL_NAME)
        for forbidden in ("category", "subcategory", "tags", "relationships"):
            self.assertNotIn(forbidden, fm)
            self.assertNotIn(forbidden, fm.get("metadata", {}))

        desc = " ".join(str(fm["description"]).split())
        self.assertTrue(desc)
        self.assertLessEqual(len(desc), 1024)
        self.assertNotIn("|", desc)
        self.assertEqual(manifest_entry["description"], desc)
        self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
        self.assertEqual(fm["license"], LICENSE)
        self.assertEqual(fm["metadata"]["source"], f"https://github.com/{REPO_NAME}")
        self.assertEqual(fm["metadata"]["upstream_commit"], PINNED_COMMIT)
        self.assertEqual(str(fm["metadata"]["upstream_release"]), PINNED_RELEASE)
        self.assertTrue(HEX40.match(fm["metadata"]["upstream_commit"]))

        for section in (
            "## When to use this skill",
            "## Boundaries & route-outs",
            "## Verified installation & setup",
            "## End-to-end PDD workflow",
            "## Supported languages, backends & CLI",
            "## Safety, privacy & approval guardrails",
            "## Instructions",
            "## Examples",
            "## Best practices",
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

        toon_bytes = (SKILL_DIR / "SKILL.toon").read_bytes()
        self.assertLessEqual(len(toon_bytes), MAX_TOON_BYTES)
        self.assertLessEqual(len(toon_bytes), TASK_MAX_TOON_BYTES)
        toon_text = toon_bytes.decode("utf-8")
        self.assertTrue(toon_text.startswith(f"N:{SKILL_NAME}\n"))
        for marker in ("D:", "G:", "U[", "S[", "R[", PINNED_COMMIT, PINNED_RELEASE):
            self.assertIn(marker, toon_text)
        self.assertIn("preflight.py", skill_md)

    def test_source_json_schema_and_pinning(self) -> None:
        src = json.loads((SKILL_DIR / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(src["schema_version"], 1)
        self.assertEqual(src["skill"], SKILL_NAME)
        self.assertEqual(src["repository"], REPO_NAME)
        self.assertEqual(src["release"], PINNED_RELEASE)
        self.assertEqual(src["commit"], PINNED_COMMIT)
        self.assertEqual(src["license"], LICENSE)
        self.assertTrue(re.match(r"^\d{4}-\d{2}-\d{2}$", src["retrieved_at"]))
        self.assertEqual(src["homepage"], f"https://github.com/{REPO_NAME}")
        self.assertEqual(len(src["files"]), 12)
        seen_paths: set[str] = set()
        for item in src["files"]:
            path = item["path"]
            self.assertNotIn(path, seen_paths)
            seen_paths.add(path)
            self.assertTrue(HEX64.match(item["sha256"]))
            self.assertGreater(item["size"], 0)
            self.assertEqual(item["url"], f"https://github.com/{REPO_NAME}/blob/{PINNED_COMMIT}/{path}")
        tool_names = {t["name"] for t in src["tools"]}
        self.assertTrue(REQUIRED_TOOLS <= tool_names)

        upstream_md = (SKILL_DIR / "references" / "upstream.md").read_text(encoding="utf-8")
        for token in (
            REPO_NAME, PINNED_COMMIT, PINNED_RELEASE, LICENSE,
            "verus", "lemmascript", "pulse-c", "pulse-csharp", "gobra", "tla", "UNCHECKED",
            "ATOMIC_OFFLINE=1", "PI_OFFLINE=1",
        ):
            self.assertIn(token, upstream_md)
        # L5: upstream.md lists `install` among universal registered backend commands.
        self.assertIn("provides `install`, `mutate`, `differential`, `spec-quality`, `source`, `knowledge`, and `ready`", upstream_md)

    def test_pass2_review_fixes_m1_m2_l1_l2_l3(self) -> None:
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        toon_text = (SKILL_DIR / "SKILL.toon").read_text(encoding="utf-8")
        evals_text = (SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8")
        on_demand = (ROOT / "docs" / "on-demand-runtimes.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")

        # M1: gh attestation verify command uses --cert-identity only (not mutually exclusive --signer-workflow).
        attest_match = re.search(r"gh attestation verify.*?(?=\n\s*```)", skill_md, re.S)
        self.assertIsNotNone(attest_match)
        attest_cmd = attest_match.group(0)
        self.assertIn("--cert-identity", attest_cmd)
        self.assertNotIn("--signer-workflow", attest_cmd)
        self.assertIn("require GitHub sign-in", skill_md)
        self.assertIn("--bundle pdd-kit-0.0.20-provenance.sigstore.json", skill_md)

        # M2 + L1: Two-gate lifecycle across SKILL.md, evals, and runtime/setup docs; pdd-setup also in compact SKILL.toon.
        self.assertIn("pdd-setup", toon_text, "SKILL.toon")
        for label, text in (
            ("SKILL.md", skill_md),
            ("evals.json", evals_text),
            ("on-demand-runtimes.md", on_demand),
            ("setup-all-skills-prompt.md", setup_doc),
        ):
            self.assertIn("plan check", text, label)
            self.assertIn("Status: ready to prove", text, label)
            self.assertIn("pdd-setup", text, label)
        for label, text in (
            ("SKILL.md", skill_md),
            ("evals.json", evals_text),
            ("on-demand-runtimes.md", on_demand),
            ("setup-all-skills-prompt.md", setup_doc),
        ):
            self.assertIn("mutate --kind spec", text, label)
            self.assertIn("spec-quality --phase plan", text, label)
            self.assertIn("two independent reviewers on two different model families", text.lower(), label)
            self.assertIn("neither the author's", text.lower(), label)
            self.assertIn("plan-only", text.lower().replace("plan only", "plan-only"), label)
        self.assertIn("Gate 1", skill_md)
        self.assertIn("Gate 2", skill_md)

        # L2: `lean` is NOT listed inside registered backend IDs, and native Lean workflow is separated.
        self.assertNotIn("backends (`lean`, `verus`", skill_md)
        self.assertIn("6 registered backends (`verus`, `lemmascript`, `pulse-c`, `pulse-csharp`, `gobra`, `tla`)", skill_md)
        self.assertIn("lake --wfail build", skill_md)
        self.assertIn("research/<key>.md", skill_md)
        self.assertIn("no `trust`, `mutate`, or `proved`", skill_md)

        # L3: Offline switch for proof-tool downloads is explicitly distinguished.
        for label, text in (("SKILL.md", skill_md), ("evals.json", evals_text)):
            self.assertIn("PDD_KIT_OFFLINE=1", text, label)
            self.assertIn("ATOMIC_OFFLINE=1", text, label)
            self.assertIn("PI_OFFLINE=1", text, label)

    def test_route_outs_reference_only_real_catalog_slugs(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        real_slugs = {s["name"] for s in manifest["skills"]}
        route_outs = (SKILL_DIR / "references" / "route-outs.md").read_text(encoding="utf-8")

        table_slugs: set[str] = set()
        for line in route_outs.splitlines():
            if line.startswith("|") and not line.startswith("|---") and not line.startswith("| Request"):
                cols = [c.strip() for c in line.strip("|").split("|")]
                if len(cols) >= 2:
                    table_slugs.update(re.findall(r"`([a-z0-9][a-z0-9-]*)`", cols[1]))
        heading_slugs = {
            slug
            for heading in re.findall(r"^###\s+(.+)$", route_outs, re.M)
            for slug in re.findall(r"`([a-z0-9][a-z0-9-]*)`", heading)
        }
        referenced = table_slugs | heading_slugs
        self.assertTrue({"spec-kit", "100x-engineer", "rattle", "pequalnp-proofs", "ooo", "tdd", "testing-strategies", "superpowers", "agentic-skills", "aidlc-workflows", "to-spec", "to-tickets", "plannotator", "bmad", "revfactory-harness"} <= referenced)
        missing = sorted(referenced - real_slugs)
        self.assertEqual(missing, [], f"route-outs.md references nonexistent catalog slugs: {missing}")

    def test_evals_schema_and_coverage(self) -> None:
        evals = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals["skill_name"], SKILL_NAME)
        self.assertEqual(evals["execution_status"], "not-run")
        cases = evals["evals"]
        self.assertGreaterEqual(len(cases), 6)
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        self.assertEqual(len({c["prompt"] for c in cases}), len(cases))
        for case in cases:
            self.assertTrue(case["prompt"].strip())
            self.assertTrue(case["expected_output"].strip())
            self.assertGreaterEqual(len(case["assertions"]), 2)
        blob = " ".join(c["prompt"] + " " + c["expected_output"] for c in cases)
        for token in ("plans/__plan__.md", "Status: ready to prove", "spec-kit", "100x-engineer", "rattle", "preflight.py --json"):
            self.assertIn(token, blob)

    def test_docs_and_attribution_entries(self) -> None:
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        on_demand = (ROOT / "docs" / "on-demand-runtimes.md").read_text(encoding="utf-8")
        self.assertIn("## Proof-Driven Development Kit operator", attribution)
        self.assertIn(REPO_NAME, attribution)
        self.assertIn(PINNED_COMMIT, attribution)
        self.assertIn("### PDD Kit Proof-Driven Development Operator (On-Demand)", setup_doc)
        self.assertIn("### PDD Kit Proof-Driven Development Operator (On-Demand)", on_demand)
        self.assertIn(f"[`{SKILL_NAME}`](.agent-skills/pdd-kit/SKILL.md)", setup_doc)
        self.assertIn(f"[`{SKILL_NAME}`](../.agent-skills/pdd-kit/SKILL.md)", on_demand)

    def test_preflight_empty_sample_symlink_secret_and_linked_skill(self) -> None:
        preflight = SKILL_DIR / "scripts" / "preflight.py"
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        empty_dir = Path(tempfile.mkdtemp(prefix="pddkit-empty-", dir=tmp_base)).resolve()
        sample_dir = Path(tempfile.mkdtemp(prefix="pddkit-sample-", dir=tmp_base)).resolve()
        outside_dir = Path(tempfile.mkdtemp(prefix="pddkit-outside-", dir=tmp_base)).resolve()
        link_parent = Path(tempfile.mkdtemp(prefix="pddkit-links-", dir=tmp_base)).resolve()
        canary = "FAKE_PDDKIT_CANARY_SECRET_774411"
        try:
            # 1. Empty directory
            proc_empty = run_preflight_guarded(preflight, "--json", "--project-dir", str(empty_dir))
            self.assertEqual(proc_empty.returncode, 0, proc_empty.stdout + proc_empty.stderr)
            self.assertEqual(proc_empty.stderr, "")
            empty_data = json.loads(proc_empty.stdout)
            self.assertEqual(empty_data["status"], "ok")
            self.assertFalse(empty_data["project"]["initialized"])
            self.assertFalse(empty_data["runtime_verified"])
            self.assertFalse(empty_data["mutations_performed"])
            self.assertFalse(empty_data["file_contents_read"])
            self.assertEqual(list(empty_dir.iterdir()), [])
            self.assertNotIn(str(empty_dir), proc_empty.stdout)

            # 2. Sample PDD project with embedded fake secrets
            (sample_dir / "plans").mkdir()
            (sample_dir / "plans" / "__plan__.md").write_text(f"# Plan\n{canary}\n", encoding="utf-8")
            (sample_dir / "plans" / "checkout").mkdir()
            (sample_dir / "plans" / "checkout" / "shipping.md").write_text(f"Status: draft\n{canary}\n", encoding="utf-8")
            (sample_dir / "research").mkdir()
            (sample_dir / "research" / "__research__.md").write_text(f"# Research\n{canary}\n", encoding="utf-8")
            (sample_dir / ".pdd-kit" / "state").mkdir(parents=True)
            (sample_dir / ".pdd-kit" / "backends.json").write_text(json.dumps({"token": canary}), encoding="utf-8")
            (sample_dir / ".pdd-kit" / "state" / "progress.json").write_text(json.dumps({"secret": canary}), encoding="utf-8")
            (sample_dir / ".github" / "pdd-kit").mkdir(parents=True)
            (sample_dir / ".github" / "pdd-kit" / "trust-gate.mjs").write_text(f"// {canary}\n", encoding="utf-8")
            (sample_dir / "Cargo.toml").write_text("[package]\nname = 'demo'\n", encoding="utf-8")
            (sample_dir / "package.json").write_text("{}", encoding="utf-8")
            (sample_dir / "src" / "Lease.model").mkdir(parents=True)
            (sample_dir / "src" / "Lease.model" / "Lease.tla").write_text("---- MODULE Lease ----\n", encoding="utf-8")
            for secret_name in (".env", "prod.env.local", "credentials.json", "secrets.json", "id_rsa"):
                (sample_dir / secret_name).write_text(canary, encoding="utf-8")

            proc_sample = run_preflight_guarded(preflight, "--json", "--project-dir", str(sample_dir))
            self.assertEqual(proc_sample.returncode, 0, proc_sample.stdout + proc_sample.stderr)
            self.assertEqual(proc_sample.stderr, "")
            self.assertNotIn(canary, proc_sample.stdout)
            for secret_name in (".env", "prod.env.local", "credentials.json", "secrets.json", "id_rsa"):
                self.assertNotIn(secret_name, proc_sample.stdout)
            sample_data = json.loads(proc_sample.stdout)
            self.assertEqual(sample_data["status"], "ok")
            self.assertTrue(sample_data["project"]["initialized"])
            self.assertTrue(sample_data["project"]["plans_index"])
            self.assertEqual(sample_data["project"]["plan_md_count"], 1)
            self.assertTrue(sample_data["project"]["research_index"])
            self.assertTrue(sample_data["project"]["backends_config"])
            self.assertTrue(sample_data["project"]["progress_state"])
            self.assertTrue(sample_data["project"]["trust_gate"])
            self.assertTrue({"verus", "lemmascript", "tla"} <= set(sample_data["project"]["candidate_backends"]))
            self.assertFalse(sample_data["file_contents_read"])

            # 3. Symlinked skill install works cleanly
            sym_skill = link_parent / SKILL_NAME
            os.symlink(SKILL_DIR, sym_skill)
            proc_linked = run_preflight_guarded(sym_skill / "scripts" / "preflight.py", "--json", "--project-dir", str(empty_dir))
            self.assertEqual(proc_linked.returncode, 0, proc_linked.stdout + proc_linked.stderr)
            self.assertEqual(json.loads(proc_linked.stdout)["status"], "ok")

            # 4. Symlinked --project-dir (with and without trailing slash) fails closed
            sym_proj = link_parent / "proj-link"
            os.symlink(empty_dir, sym_proj)
            for arg in (str(sym_proj), str(sym_proj) + os.sep):
                proc_sym_proj = run_preflight_guarded(preflight, "--json", "--project-dir", arg)
                self.assertEqual(proc_sym_proj.returncode, 2)
                self.assertEqual(json.loads(proc_sym_proj.stdout)["status"], "error")
                self.assertEqual(json.loads(proc_sym_proj.stdout)["checks"][-1]["code"], "project_dir_is_symlink")

            # 5. Internal symlinks escaping project_root fail closed without leaking target/canary
            outside_secret = outside_dir / "secret.txt"
            outside_secret.write_text(canary, encoding="utf-8")
            os.symlink(outside_secret, sample_dir / "plans" / "escape.md")
            os.symlink(outside_secret, sample_dir / "outlink")
            os.symlink(outside_secret, sample_dir / "leak.env")
            proc_escape = run_preflight_guarded(preflight, "--json", "--project-dir", str(sample_dir))
            self.assertEqual(proc_escape.returncode, 2, proc_escape.stdout + proc_escape.stderr)
            self.assertEqual(proc_escape.stderr, "")
            self.assertNotIn(canary, proc_escape.stdout)
            self.assertNotIn(str(outside_dir), proc_escape.stdout)
            self.assertNotIn("secret.txt", proc_escape.stdout)
            self.assertNotIn("leak.env", proc_escape.stdout)
            esc_data = json.loads(proc_escape.stdout)
            self.assertEqual(esc_data["status"], "blocked")
            self.assertGreaterEqual(esc_data["project"]["symlink_escapes_detected"], 3)
            self.assertIn("<sensitive-symlink>", esc_data["project"]["symlink_escape_labels"])

            # 6. L4: Escaping symlinks matching SKIP_DIRS (.venv, node_modules, .ssh) are blocked.
            for skip_name in (".venv", "node_modules", ".ssh"):
                skip_dir = Path(tempfile.mkdtemp(prefix="pddkit-skip-", dir=tmp_base)).resolve()
                try:
                    os.symlink(outside_secret, skip_dir / skip_name)
                    proc_skip = run_preflight_guarded(preflight, "--json", "--project-dir", str(skip_dir))
                    self.assertEqual(proc_skip.returncode, 2, (skip_name, proc_skip.stdout, proc_skip.stderr))
                    self.assertNotIn(canary, proc_skip.stdout)
                    self.assertNotIn(str(outside_dir), proc_skip.stdout)
                    skip_data = json.loads(proc_skip.stdout)
                    self.assertEqual(skip_data["status"], "blocked")
                    self.assertGreaterEqual(skip_data["project"]["symlink_escapes_detected"], 1)
                    if skip_name == ".ssh":
                        self.assertNotIn(".ssh", proc_skip.stdout)
                        self.assertEqual(skip_data["project"]["symlink_escape_labels"], ["<sensitive-symlink>"])
                finally:
                    shutil.rmtree(skip_dir, ignore_errors=True)

            # 7. L4: Deep nested directory beyond MAX_SCAN_DEPTH reports partial containment.
            deep_dir = Path(tempfile.mkdtemp(prefix="pddkit-deep-", dir=tmp_base)).resolve()
            try:
                (deep_dir / "plans" / "a" / "b" / "c" / "x").mkdir(parents=True)
                proc_deep = run_preflight_guarded(preflight, "--json", "--project-dir", str(deep_dir))
                self.assertEqual(proc_deep.returncode, 0, proc_deep.stdout + proc_deep.stderr)
                deep_data = json.loads(proc_deep.stdout)
                self.assertEqual(deep_data["status"], "ok")
                self.assertTrue(deep_data["project"]["depth_limited"])
                contain_check = next(c for c in deep_data["checks"] if c["name"] == "project:symlink_containment")
                self.assertEqual(contain_check["status"], "partial")
                self.assertTrue(contain_check["depth_limited"])
            finally:
                shutil.rmtree(deep_dir, ignore_errors=True)

            # 8. L5: Three distinct escaping .env symlinks report symlink_escapes_detected == 3.
            env3_dir = Path(tempfile.mkdtemp(prefix="pddkit-env3-", dir=tmp_base)).resolve()
            try:
                for env_name in ("a.env", "b.env", "c.env"):
                    os.symlink(outside_secret, env3_dir / env_name)
                proc_env3 = run_preflight_guarded(preflight, "--json", "--project-dir", str(env3_dir))
                self.assertEqual(proc_env3.returncode, 2, proc_env3.stdout + proc_env3.stderr)
                for forbidden in ("a.env", "b.env", "c.env", "secret.txt", canary, str(outside_dir)):
                    self.assertNotIn(forbidden, proc_env3.stdout)
                env3_data = json.loads(proc_env3.stdout)
                self.assertEqual(env3_data["status"], "blocked")
                self.assertEqual(env3_data["project"]["symlink_escapes_detected"], 3)
                self.assertEqual(env3_data["project"]["symlink_escape_labels"], ["<sensitive-symlink>"])
            finally:
                shutil.rmtree(env3_dir, ignore_errors=True)
        finally:
            shutil.rmtree(empty_dir, ignore_errors=True)
            shutil.rmtree(sample_dir, ignore_errors=True)
            shutil.rmtree(outside_dir, ignore_errors=True)
            shutil.rmtree(link_parent, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
