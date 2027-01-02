#!/usr/bin/env python3
"""Offline unit tests for scripts/skills-upgrade.sh."""
from __future__ import annotations

import hashlib
import http.server
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPGRADE_SH = ROOT / "scripts" / "skills-upgrade.sh"


class SkillsUpgradeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="skills-upgrade-test-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.repo = self.base / "repo"
        self.home = self.base / "home"
        self.bin = self.base / "bin"
        self.calls = self.base / "calls.log"
        self.calls.write_text("", encoding="utf-8")

        for d in (
            self.repo / ".agent-skills" / "alpha",
            self.repo / ".agent-skills" / "beta",
            self.repo / ".agent-skills" / "context7",
            self.repo / "scripts",
            self.repo / "jev" / "plugins" / "jeopi",
            self.home / ".agents" / "skills" / "context7",
            self.home / ".agents" / "jev" / "plugins" / "jeopi",
            self.home / ".claude" / "skills",
            self.bin,
        ):
            d.mkdir(parents=True, exist_ok=True)

        # Copy required repo scripts & install_support
        shutil.copy2(UPGRADE_SH, self.repo / "scripts" / "skills-upgrade.sh")
        shutil.copy2(ROOT / "scripts" / "refresh-host-links.py", self.repo / "scripts" / "refresh-host-links.py")
        shutil.copytree(ROOT / "scripts" / "lib", self.repo / "scripts" / "lib")
        shutil.copy2(ROOT / "scripts" / "build-skill-routing-index.mjs", self.repo / "scripts" / "build-skill-routing-index.mjs")
        shutil.copytree(ROOT / ".agent-skills" / "jeo-skill" / "scripts", self.repo / ".agent-skills" / "jeo-skill" / "scripts")
        shutil.copy2(self.repo / ".agent-skills" / "jeo-skill" / "scripts" / "SKILL.md" if (self.repo / ".agent-skills" / "jeo-skill" / "scripts" / "SKILL.md").exists() else ROOT / ".agent-skills" / "jeo-skill" / "SKILL.md", self.repo / ".agent-skills" / "jeo-skill" / "SKILL.md")

        (self.repo / ".agent-skills" / "alpha" / "SKILL.md").write_text("---\nname: alpha\ndescription: Alpha v1\n---\n# alpha v1\n", encoding="utf-8")
        (self.repo / ".agent-skills" / "beta" / "SKILL.md").write_text("---\nname: beta\ndescription: Beta v1\n---\n# beta v1\n", encoding="utf-8")
        (self.repo / ".agent-skills" / "context7" / "SKILL.md").write_text("---\nname: context7\ndescription: Context7\n---\n# context7\n", encoding="utf-8")
        (self.home / ".agents" / "skills" / "context7" / "SKILL.md").write_text("---\nname: context7\ndescription: Context7\n---\n# context7\n", encoding="utf-8")

        catalog = {
            "skills": [
                {"name": "alpha", "category": "dev", "subcategory": "core", "description": "Alpha v1", "path": "alpha/SKILL.md"},
                {"name": "beta", "category": "dev", "subcategory": "core", "description": "Beta v1", "path": "beta/SKILL.md"},
            ],
            "expanded_skills": [],
            "relationship_groups": {},
        }
        (self.repo / ".agent-skills" / "skills.json").write_text(json.dumps(catalog), encoding="utf-8")
        (self.home / ".agents" / "jev" / "skills.json").write_text(json.dumps(catalog), encoding="utf-8")

        # Jev runtime assets (including BGE plists)
        for name in (
            "jev-harness.mjs",
            "routing-engine.mjs",
            "jev-plugin.mjs",
            "jev-gateway.mjs",
            "com.jeo-skills.qev-server.plist",
            "com.jeo-skills.qev-gateway.plist",
            "com.jeo-skills.bge-m3-embed.plist",
            "com.jeo-skills.bge-reranker-v2-m3.plist",
        ):
            (self.repo / "jev" / name).write_text(f"// {name}\n", encoding="utf-8")
        (self.repo / "jev" / "plugins" / "jeopi" / "index.mjs").write_text("// plugin\n", encoding="utf-8")

        # Stub jeo-skill & npx that log invocations
        jeo_stub = self.bin / "jeo-skill"
        jeo_stub.write_text(
            f'#!/bin/sh\n'
            f'echo "jeo-skill $*" >> "{self.calls}"\n'
            f'exit 0\n',
            encoding="utf-8",
        )
        jeo_stub.chmod(0o755)
        npx_stub = self.bin / "npx"
        npx_stub.write_text(f'#!/bin/sh\necho "npx $*" >> "{self.calls}"\nexit 0\n', encoding="utf-8")
        npx_stub.chmod(0o755)

    def run_upgrade(self, *args: str, extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env["PATH"] = f"{self.bin}:{env.get('PATH', '/usr/bin:/bin')}"
        env["JEO_SKILL_CMD"] = str(self.bin / "jeo-skill")
        env["JEO_SKILLS_WORKSPACE"] = "skip"
        env["JEO_SKILLS_HOST_CONTEXT"] = "skip"
        env["JEO_SKILL_STATE_DIR"] = str(self.base / "state")
        env["SKILLS_UPGRADE_HOSTS"] = "claude"
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            ["bash", str(self.repo / "scripts" / "skills-upgrade.sh"), "--skip-pull", *args],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_incremental_sync_skips_install_all_preserves_mtimes_and_syncs_bge_plists(self) -> None:
        res1 = self.run_upgrade()
        self.assertEqual(res1.returncode, 0, res1.stdout + res1.stderr)
        calls = self.calls.read_text(encoding="utf-8").splitlines()
        self.assertFalse(any("install --all" in c for c in calls), f"unexpected full install: {calls}")
        self.assertIn("updated 2/", res1.stdout)
        self.assertTrue((self.home / ".agents" / "skills" / "alpha" / "SKILL.md").is_file())
        self.assertTrue((self.home / ".agents" / "jev" / "com.jeo-skills.bge-m3-embed.plist").is_file())
        self.assertTrue((self.home / ".agents" / "jev" / "com.jeo-skills.bge-reranker-v2-m3.plist").is_file())
        self.assertTrue((self.home / ".claude" / "skills" / "alpha").is_symlink())

        # Record mtime of an unchanged Jev asset; second run must report 0 changed & keep mtime identical
        harness_dst = self.home / ".agents" / "jev" / "jev-harness.mjs"
        mtime_before = harness_dst.stat().st_mtime_ns
        time.sleep(0.02)
        res2 = self.run_upgrade()
        self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
        self.assertIn("updated 0/", res2.stdout)
        self.assertEqual(harness_dst.stat().st_mtime_ns, mtime_before)

        # Modify alpha only -> incremental sync updates 1 skill
        (self.repo / ".agent-skills" / "alpha" / "SKILL.md").write_text("---\nname: alpha\ndescription: Alpha v2\n---\n# alpha v2\n", encoding="utf-8")
        res3 = self.run_upgrade()
        self.assertEqual(res3.returncode, 0, res3.stdout + res3.stderr)
        self.assertIn("updated 1/", res3.stdout)
        self.assertIn("Alpha v2", (self.home / ".agents" / "skills" / "alpha" / "SKILL.md").read_text(encoding="utf-8"))

    def test_force_flag_and_dry_run(self) -> None:
        dry = self.run_upgrade("--dry-run")
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertIn("incremental sync plan:", dry.stdout)
        self.assertIn("would refresh:", dry.stdout)
        self.assertFalse((self.home / ".agents" / "skills" / "alpha").exists())

        forced = self.run_upgrade("--force")
        self.assertEqual(forced.returncode, 0, forced.stdout + forced.stderr)
        calls = self.calls.read_text(encoding="utf-8").splitlines()
        self.assertTrue(any("install --all" in c for c in calls), f"expected install --all on --force: {calls}")

    def test_conditional_routing_index_preserves_f32_when_offline_and_rebuilds_when_healthy(self) -> None:
        jev_dir = self.home / ".agents" / "jev"
        idx_path = jev_dir / "routing-index.v1.json"
        bin_path = jev_dir / "routing-index.v1.f32"
        cat_raw = (self.repo / ".agent-skills" / "skills.json").read_bytes()
        cat_sha = hashlib.sha256(cat_raw).hexdigest()

        # 1. Fresh index -> skips rebuild
        idx_path.write_text(json.dumps({"catalogSha256": cat_sha, "skillCount": 2, "dim": 4, "vectorsFile": "routing-index.v1.f32"}), encoding="utf-8")
        bin_path.write_bytes(b"FAKEF32")
        res_fresh = self.run_upgrade(extra_env={"JEV_EMBED_PORT": "1"})
        self.assertEqual(res_fresh.returncode, 0, res_fresh.stdout + res_fresh.stderr)
        self.assertIn("routing-index.v1.json: up to date", res_fresh.stdout)
        self.assertEqual(bin_path.read_bytes(), b"FAKEF32")

        # 2. Stale index + unreachable embed server -> preserves existing .f32, never runs --skip-embed!
        idx_path.write_text(json.dumps({"catalogSha256": "old-sha", "skillCount": 1, "dim": 4, "vectorsFile": "routing-index.v1.f32"}), encoding="utf-8")
        res_offline = self.run_upgrade(extra_env={"JEV_EMBED_PORT": "1"})
        self.assertEqual(res_offline.returncode, 0, res_offline.stdout + res_offline.stderr)
        self.assertIn("preserving existing .f32 routing index", res_offline.stderr)
        self.assertEqual(bin_path.read_bytes(), b"FAKEF32")
        self.assertEqual(json.loads(idx_path.read_text(encoding="utf-8"))["catalogSha256"], "old-sha")

        # 3. Stale index + healthy mock embed server -> rebuilds index with vectors!
        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args): pass
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"status":"ok"}')
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
                rows = [{"index": i, "embedding": [1.0, 0.0, 0.0, 0.0]} for i, _ in enumerate(payload.get("input", []))]
                body = json.dumps({"data": rows}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(body)

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            port = server.server_address[1]
            res_rebuilt = self.run_upgrade(extra_env={"JEV_EMBED_PORT": str(port)})
            self.assertEqual(res_rebuilt.returncode, 0, res_rebuilt.stdout + res_rebuilt.stderr)
            rebuilt = json.loads(idx_path.read_text(encoding="utf-8"))
            self.assertEqual(rebuilt["catalogSha256"], cat_sha)
            self.assertEqual(rebuilt["skillCount"], 2)
            self.assertEqual(rebuilt["dim"], 4)
            self.assertNotEqual(bin_path.read_bytes(), b"FAKEF32")
        finally:
            server.shutdown()
            server.server_close()

    def test_existing_route_hooks_refreshed_and_absent_hooks_untouched(self) -> None:
        route_hooks = self.repo / ".agent-skills/openspace/scripts/route-hooks.py"
        route_hooks.parent.mkdir(parents=True, exist_ok=True)
        hook_log = self.base / "route-hooks.log"
        route_hooks.write_text(
            f'import pathlib, sys\n'
            f'pathlib.Path({str(hook_log)!r}).open("a").write(" ".join(sys.argv[1:]) + "\\n")\n',
            encoding="utf-8",
        )
        # No ~/.agents/hooks/openspace-route.sh -> must NOT run route-hooks.py
        res_absent = self.run_upgrade()
        self.assertEqual(res_absent.returncode, 0, res_absent.stdout + res_absent.stderr)
        self.assertFalse(hook_log.exists(), "must not install route hooks when absent")

        # Existing managed wrapper -> --dry-run forwards --dry-run, real run runs install
        wrapper = self.home / ".agents/hooks/openspace-route.sh"
        wrapper.parent.mkdir(parents=True, exist_ok=True)
        wrapper.write_text("#!/bin/sh\n", encoding="utf-8")
        res_dry = self.run_upgrade("--dry-run")
        self.assertEqual(res_dry.returncode, 0, res_dry.stdout + res_dry.stderr)
        res_real = self.run_upgrade()
        self.assertEqual(res_real.returncode, 0, res_real.stdout + res_real.stderr)
        calls = hook_log.read_text(encoding="utf-8").splitlines()
        self.assertEqual(calls, ["install --dry-run", "install"])

    def test_catalog_prune_removes_stale_files_and_preserves_non_catalog_skills(self) -> None:
        res1 = self.run_upgrade()
        self.assertEqual(res1.returncode, 0, res1.stdout + res1.stderr)

        # Plant stale extra files inside catalog skill alpha.
        alpha_dst = self.home / ".agents" / "skills" / "alpha"
        (alpha_dst / "Tools" / "python").mkdir(parents=True)
        (alpha_dst / "Tools" / "python" / "stale.pyd").write_bytes(b"MZstale")
        (alpha_dst / "scripts" / "lib").mkdir(parents=True)
        (alpha_dst / "scripts" / "lib" / "stale_cookie.py").write_text("# stale\n", encoding="utf-8")
        (alpha_dst / "old_dir").mkdir(parents=True)
        (alpha_dst / "old_dir" / "nested.txt").write_text("stale\n", encoding="utf-8")

        # Plant non-catalog skills in ~/.agents/skills/ that MUST remain untouched.
        shared = self.home / ".agents" / "skills"
        remotion_dir = shared / "remotion"
        (remotion_dir / "scripts").mkdir(parents=True)
        (remotion_dir / "SKILL.md").write_text("# remotion\n", encoding="utf-8")
        (remotion_dir / "scripts" / "helper.sh").write_text("#!/bin/sh\n", encoding="utf-8")
        orch_dir = self.base / "orchestra" / "orch-skill"
        orch_dir.mkdir(parents=True)
        (orch_dir / "SKILL.md").write_text("# orch\n", encoding="utf-8")
        os.symlink(orch_dir, shared / "orch-skill")
        custom_dir = shared / "custom-local"
        custom_dir.mkdir(parents=True)
        (custom_dir / "SKILL.md").write_text("# custom\n", encoding="utf-8")

        dry = self.run_upgrade("--dry-run")
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertIn("would prune 3 stale file(s)", dry.stdout)
        self.assertTrue((alpha_dst / "Tools" / "python" / "stale.pyd").exists())

        res2 = self.run_upgrade()
        self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
        self.assertIn("pruned 3 stale file(s)", res2.stdout)
        self.assertFalse((alpha_dst / "Tools" / "python" / "stale.pyd").exists())
        self.assertFalse((alpha_dst / "scripts" / "lib" / "stale_cookie.py").exists())
        self.assertFalse((alpha_dst / "old_dir").exists())
        self.assertTrue((alpha_dst / "SKILL.md").is_file())

        # Non-catalog entries strictly preserved.
        self.assertTrue((remotion_dir / "SKILL.md").is_file())
        self.assertTrue((remotion_dir / "scripts" / "helper.sh").is_file())
        self.assertTrue(os.path.islink(shared / "orch-skill"))
        self.assertTrue((custom_dir / "SKILL.md").is_file())

        # Idempotent subsequent run.
        res3 = self.run_upgrade()
        self.assertEqual(res3.returncode, 0, res3.stdout + res3.stderr)
        self.assertIn("updated 0/", res3.stdout)
        self.assertIn("pruned 0 stale file(s)", res3.stdout)

    def test_config_agents_dangling_symlink_pruned_and_verified(self) -> None:
        cfg_agents = self.home / ".config" / "agents" / "skills"
        cfg_agents.mkdir(parents=True)
        ext_skill = self.base / "ext-skill"
        ext_skill.mkdir()
        (ext_skill / "SKILL.md").write_text("# ext\n", encoding="utf-8")

        os.symlink("../../../.agents/skills/removed-bio", cfg_agents / "removed-bio")
        os.symlink("../../../.agents/skills/alpha", cfg_agents / "alpha")
        os.symlink(ext_skill, cfg_agents / "ext")

        res = self.run_upgrade(extra_env={"SKILLS_UPGRADE_HOSTS": "claude,config-agents"})
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertFalse(os.path.lexists(cfg_agents / "removed-bio"))
        self.assertTrue(os.path.islink(cfg_agents / "alpha"))
        self.assertTrue(os.path.islink(cfg_agents / "ext"))
        self.assertIn("broken_links=0", res.stdout)
        self.assertIn("verification: PASS", res.stdout)


if __name__ == "__main__":
    unittest.main()
