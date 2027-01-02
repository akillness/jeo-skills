#!/usr/bin/env python3
"""Offline unit tests for scripts/refresh-host-links.py."""
from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "refresh-host-links.py"


class RefreshHostLinksTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="refresh-host-links-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / "home"
        self.shared = self.home / ".agents" / "skills"
        self.state = self.base / "state"
        self.shared.mkdir(parents=True)
        self.claude = self.home / ".claude" / "skills"
        self.pi = self.home / ".pi" / "agent" / "skills"
        self.gjc = self.home / ".gjc" / "agent" / "skills"
        self.antigravity = self.home / ".gemini" / "antigravity-cli" / "skills"
        self.aside_user = self.home / ".aside" / "u" / "0" / "skills" / "user"
        for d in (self.claude, self.pi, self.gjc, self.antigravity, self.aside_user):
            d.mkdir(parents=True)

        self.catalog_path = self.base / "skills.json"
        self.catalog_data = {
            "skills": [
                {"name": "alpha", "path": "alpha/SKILL.md"},
                {"name": "beta", "path": "beta/SKILL.md"},
                {"name": "gamma-parent", "path": "gamma-parent/SKILL.md"},
            ],
            "expanded_skills": [
                {
                    "name": "gamma-child",
                    "parent": "gamma-parent",
                    "source_path": "gamma-parent/extras/gamma-child/SKILL.md",
                }
            ],
        }
        self.catalog_path.write_text(json.dumps(self.catalog_data), encoding="utf-8")

        (self.shared / "alpha").mkdir()
        (self.shared / "alpha" / "SKILL.md").write_text("# alpha\n", encoding="utf-8")
        (self.shared / "beta").mkdir()
        (self.shared / "beta" / "SKILL.md").write_text("# beta\n", encoding="utf-8")
        (self.shared / "gamma-parent" / "extras" / "gamma-child").mkdir(parents=True)
        (self.shared / "gamma-parent" / "SKILL.md").write_text("# gamma-parent\n", encoding="utf-8")
        (self.shared / "gamma-parent" / "extras" / "gamma-child" / "SKILL.md").write_text("# gamma-child\n", encoding="utf-8")

    def run_cli(self, *args: str, state_env: str = "JEO_SKILL_STATE_DIR") -> dict:
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env["JEO_SKILLS_SHARED_ROOT"] = str(self.shared)
        env["JEO_SKILLS_CATALOG_JSON"] = str(self.catalog_path)
        env.pop("JEO_SKILLS_STATE_DIR", None)
        env.pop("JEO_SKILL_STATE_DIR", None)
        env[state_env] = str(self.state)
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"stderr={proc.stderr}\nstdout={proc.stdout}")
        return json.loads(proc.stdout)

    def test_symlinked_root_skipped_and_non_catalog_preserved(self) -> None:
        (self.gjc).rmdir()
        os.symlink(self.shared, self.gjc)
        (self.claude / "custom-user-skill").mkdir()
        (self.claude / "custom-user-skill" / "SKILL.md").write_text("# keep\n", encoding="utf-8")

        report = self.run_cli("--hosts", "claude,gjc", "--apply")
        actions = {(a["host"], a["name"]): a["action"] for a in report["actions"]}
        self.assertEqual(actions[("gjc", "<root>")], "skip-symlinked-root")
        self.assertEqual(actions[("claude", "alpha")], "create-link")
        self.assertTrue((self.claude / "custom-user-skill" / "SKILL.md").is_file())
        self.assertTrue(os.path.islink(self.claude / "alpha"))

    def test_relative_parent_symlink_relink_and_shared_prune(self) -> None:
        # Relative symlink with `..` pointing into shared under a stale name vs real name.
        os.symlink("../../.agents/skills/missing-target", self.claude / "alpha")
        opencode = self.home / ".config" / "opencode" / "skills"
        opencode.mkdir(parents=True)
        os.symlink("../../../.agents/skills/beta", opencode / "beta")
        external_dir = self.base / "external-skill"
        external_dir.mkdir()
        os.symlink(external_dir, opencode / "external-skill")

        report = self.run_cli("--hosts", "claude", "--prune-shared-links", "--apply")
        actions = {(a["host"], a["name"]): a["action"] for a in report["actions"]}
        self.assertEqual(actions[("claude", "alpha")], "relink")
        self.assertEqual(actions[("opencode-config", "beta")], "prune-shared-link")
        self.assertFalse(os.path.islink(opencode / "beta"))
        self.assertTrue(os.path.islink(opencode / "external-skill"))
        self.assertTrue((self.claude / "alpha").resolve().samefile(self.shared / "alpha"))

    def test_replace_copy_single_quarantine_dir_and_jeo_skill_state_env(self) -> None:
        for host_dir in (self.claude, self.pi):
            copy_dir = host_dir / "alpha"
            copy_dir.mkdir()
            (copy_dir / "SKILL.md").write_text("# stale copy\n", encoding="utf-8")
        # Unexpected regular dir present when create-link target doesn't look like symlink?
        # Already covered by replace-copy on claude and pi both sharing one quarantine dir.
        report = self.run_cli("--hosts", "claude,pi", "--replace-copies", "--apply", state_env="JEO_SKILL_STATE_DIR")
        actions = {(a["host"], a["name"]): a["action"] for a in report["actions"]}
        self.assertEqual(actions[("claude", "alpha")], "replace-copy")
        self.assertEqual(actions[("pi", "alpha")], "replace-copy")

        q_base = self.state / "quarantine" / "links"
        q_dirs = sorted(p for p in q_base.iterdir() if p.is_dir())
        self.assertEqual(len(q_dirs), 1)
        q_mode = stat.S_IMODE(q_dirs[0].stat().st_mode)
        self.assertEqual(q_mode, 0o700)
        self.assertTrue((q_dirs[0] / "claude__alpha" / "SKILL.md").is_file())
        self.assertTrue((q_dirs[0] / "pi__alpha" / "SKILL.md").is_file())
        self.assertTrue(os.path.islink(self.claude / "alpha"))
        self.assertTrue(os.path.islink(self.pi / "alpha"))

    def test_materialize_expanded_dry_run_matches_apply_tally(self) -> None:
        dry = self.run_cli("--hosts", "claude", "--materialize-expanded")
        self.assertFalse((self.shared / "gamma-child").exists())
        app = self.run_cli("--hosts", "claude", "--materialize-expanded", "--apply")
        self.assertTrue((self.shared / "gamma-child" / "SKILL.md").is_file())
        self.assertEqual(dry["tally"], app["tally"])
        self.assertTrue((self.claude / "gamma-child").resolve().samefile(self.shared / "gamma-child"))

    def test_quarantine_retention_keep_and_age(self) -> None:
        q_base = self.state / "quarantine" / "links"
        q_base.mkdir(parents=True)
        # Sibling unused-skill quarantine directory must never be pruned by link refresh.
        sibling = self.state / "quarantine" / "unused-skill-x"
        sibling.mkdir(parents=True)
        (sibling / "SKILL.md").write_text("# unused\n", encoding="utf-8")
        old_ts = time.time() - 90 * 86400.0
        os.utime(sibling, (old_ts, old_ts))
        now = time.time()
        names_and_ages = [
            ("upgrade-old-1", 30),
            ("upgrade-old-2", 10),
            ("upgrade-recent-1", 2),
            ("upgrade-newest", 0.1),
        ]
        for name, age_days in names_and_ages:
            d = q_base / name
            d.mkdir()
            (d / "dummy.txt").write_text("x", encoding="utf-8")
            ts = now - age_days * 86400.0
            os.utime(d, (ts, ts))

        dry = self.run_cli("--prune-quarantine", "--quarantine-keep", "1")
        pruned_dry = sorted(a["name"] for a in dry["actions"] if a["action"] == "prune-quarantine")
        self.assertEqual(pruned_dry, ["upgrade-old-1", "upgrade-old-2", "upgrade-recent-1"])
        self.assertTrue((q_base / "upgrade-old-1").exists())

        # Keep 2 newest AND test max-age-days: only upgrade-old-1 (>15d) & beyond keep=2 pruned.
        app = self.run_cli("--prune-quarantine", "--quarantine-keep", "1", "--quarantine-max-age-days", "5", "--apply")
        self.assertEqual(app["tally"].get("prune-quarantine"), 3)
        remaining = [p.name for p in q_base.iterdir() if p.is_dir()]
        self.assertEqual(remaining, ["upgrade-newest"])
        self.assertTrue((self.state / "quarantine" / "unused-skill-x" / "SKILL.md").is_file())

    def test_multi_aside_accounts_and_retired_symlink_pruning(self) -> None:
        aside_1 = self.home / ".aside" / "u" / "1" / "skills" / "user"
        aside_1.mkdir(parents=True)
        cat_data = json.loads(self.catalog_path.read_text(encoding="utf-8"))
        cat_data["retired_skills"] = {"old-retired": {"replacement": "alpha", "reason": "test"}}
        self.catalog_path.write_text(json.dumps(cat_data), encoding="utf-8")
        (self.shared / "old-retired").mkdir()
        os.symlink(self.shared / "old-retired", self.claude / "old-retired")

        report = self.run_cli("--apply")
        actions = {(a["host"], a["name"]): a["action"] for a in report["actions"]}
        self.assertEqual(actions.get(("aside-user", "alpha")), "create-link")
        self.assertEqual(actions.get(("aside-user-1", "alpha")), "create-link")
        self.assertEqual(actions.get(("claude", "old-retired")), "remove-stale-link")
        self.assertFalse(os.path.islink(self.claude / "old-retired"))
        self.assertTrue(os.path.islink(aside_1 / "alpha"))

    def test_config_agents_prunes_dangling_shared_links_only(self) -> None:
        cfg_agents = self.home / ".config" / "agents" / "skills"
        cfg_agents.mkdir(parents=True)

        # 1. Dangling relative symlink into shared root -> must be pruned.
        os.symlink("../../../.agents/skills/stale-sci", cfg_agents / "stale-sci")
        # 2. Valid relative symlink into shared root -> must be preserved.
        os.symlink("../../../.agents/skills/alpha", cfg_agents / "alpha")
        # 3. Valid chained symlink via shared root to an external orchestra dir -> preserved.
        orch_dir = self.base / "orchestra" / "orch-skill"
        orch_dir.mkdir(parents=True)
        (orch_dir / "SKILL.md").write_text("# orch\n", encoding="utf-8")
        os.symlink(orch_dir, self.shared / "orch-skill")
        os.symlink("../../../.agents/skills/orch-skill", cfg_agents / "orch-skill")
        # 4. Valid external symlink -> preserved.
        ext_valid = self.base / "external-valid"
        ext_valid.mkdir()
        os.symlink(ext_valid, cfg_agents / "ext-valid")
        # 5. Dangling external symlink (outside shared root) -> preserved.
        os.symlink(self.base / "nonexistent-external", cfg_agents / "ext-dangling")
        # 6. Real local directory -> preserved.
        local_real = cfg_agents / "local-real"
        local_real.mkdir()
        (local_real / "SKILL.md").write_text("# local\n", encoding="utf-8")

        dry = self.run_cli("--hosts", "config-agents")
        dry_actions = {(a["host"], a["name"]): a["action"] for a in dry["actions"]}
        self.assertEqual(dry_actions, {("config-agents", "stale-sci"): "remove-stale-link"})
        self.assertTrue(os.path.islink(cfg_agents / "stale-sci"))

        app = self.run_cli("--hosts", "config-agents", "--apply")
        app_actions = {(a["host"], a["name"]): a["action"] for a in app["actions"]}
        self.assertEqual(app_actions, {("config-agents", "stale-sci"): "remove-stale-link"})

        self.assertFalse(os.path.lexists(cfg_agents / "stale-sci"))
        self.assertFalse(os.path.lexists(cfg_agents / "beta"))  # must NOT create new catalog links
        self.assertTrue(os.path.islink(cfg_agents / "alpha"))
        self.assertTrue(os.path.islink(cfg_agents / "orch-skill"))
        self.assertTrue(os.path.islink(cfg_agents / "ext-valid"))
        self.assertTrue(os.path.islink(cfg_agents / "ext-dangling"))
        self.assertTrue((local_real / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
