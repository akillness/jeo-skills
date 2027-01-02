#!/usr/bin/env python3
"""Offline contract tests for .agents/rules/jeo-branch-workflow.md and push-with-backup.sh."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULE_FILE = ROOT / ".agents" / "rules" / "jeo-branch-workflow.md"
HELPER_SRC = ROOT / ".agents" / "scripts" / "push-with-backup.sh"


def _git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env.setdefault("GIT_AUTHOR_NAME", "Test User")
    env.setdefault("GIT_AUTHOR_EMAIL", "test@example.com")
    env.setdefault("GIT_COMMITTER_NAME", "Test User")
    env.setdefault("GIT_COMMITTER_EMAIL", "test@example.com")
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=check,
    )


class BranchWorkflowRuleTests(unittest.TestCase):
    def test_rule_frontmatter_and_gitignore_allowlist(self) -> None:
        self.assertTrue(RULE_FILE.is_file(), f"missing {RULE_FILE}")
        lines = RULE_FILE.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], "---")
        end = lines.index("---", 1)
        keys = {}
        for line in lines[1:end]:
            if ":" in line:
                k, v = line.split(":", 1)
                keys[k.strip()] = v.strip()
        self.assertTrue(keys.get("description"))
        self.assertEqual(keys.get("alwaysApply"), "true")

        # Surgical .gitignore allowlist: track only the two new files, keep local runtime dirs ignored.
        for tracked in (".agents/rules/jeo-branch-workflow.md", ".agents/scripts/push-with-backup.sh"):
            proc = _git(ROOT, "check-ignore", "-q", tracked, check=False)
            self.assertNotEqual(proc.returncode, 0, f"{tracked} must not be gitignored")
        for ignored in (".agents/rules/jeo-workflows.md", ".agents/skills/some-skill/SKILL.md", ".cursor/rules/jeo-branch-workflow.mdc"):
            proc = _git(ROOT, "check-ignore", "-q", ignored, check=False)
            self.assertEqual(proc.returncode, 0, f"{ignored} must remain gitignored")


class PushWithBackupTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="jeo-push-backup-")
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.origin = base / "origin.git"
        self.repo = base / "repo"

        _git(base, "init", "--bare", "-b", "main", str(self.origin))
        _git(base, "clone", str(self.origin), str(self.repo))
        _git(self.repo, "config", "user.name", "Test User")
        _git(self.repo, "config", "user.email", "test@example.com")

        (self.repo / ".agent-skills").mkdir(parents=True)
        (self.repo / ".agent-skills" / "skills.json").write_text(
            json.dumps({"version": "2.1.0", "skills": []}) + "\n", encoding="utf-8"
        )
        helper_dst = self.repo / ".agents" / "scripts" / "push-with-backup.sh"
        helper_dst.parent.mkdir(parents=True)
        shutil.copy2(HELPER_SRC, helper_dst)
        helper_dst.chmod(0o755)
        self.helper = helper_dst

        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-m", "initial")
        _git(self.repo, "push", "-u", "origin", "main")
        _git(self.repo, "checkout", "-b", "work-brench")

    def run_helper(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(self.helper), *args],
            cwd=self.repo,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_help_and_dry_run_default_version_and_prefix_strip(self) -> None:
        h = self.run_helper("--help")
        self.assertEqual(h.returncode, 0, h.stderr)
        self.assertIn("--allow-untracked", h.stdout)

        before = _git(self.repo, "rev-parse", "HEAD").stdout.strip()
        d1 = self.run_helper("--dry-run")
        self.assertEqual(d1.returncode, 0, d1.stderr)
        self.assertIn("backup/v2.1.0", d1.stdout)
        self.assertNotIn("backup/backup/", d1.stdout)

        d2 = self.run_helper("--dry-run", "--version", "backup/backup/v2.1.0-rc1")
        self.assertEqual(d2.returncode, 0, d2.stderr)
        self.assertIn("backup/v2.1.0-rc1", d2.stdout)
        self.assertNotIn("backup/backup/", d2.stdout)
        self.assertEqual(_git(self.repo, "rev-parse", "HEAD").stdout.strip(), before)

    def test_refuses_wrong_branch_dirty_tree_untracked_and_invalid_version(self) -> None:
        bad_ver = self.run_helper("--dry-run", "--version", "v2.1.0 bad")
        self.assertNotEqual(bad_ver.returncode, 0)
        flag_ver = self.run_helper("--dry-run", "--version", "--dry-run")
        self.assertNotEqual(flag_ver.returncode, 0)

        # Untracked file refused without --allow-untracked
        (self.repo / "local.tmp").write_text("scratch\n", encoding="utf-8")
        r_untracked = self.run_helper()
        self.assertNotEqual(r_untracked.returncode, 0)
        self.assertIn("--allow-untracked", r_untracked.stderr)
        (self.repo / "local.tmp").unlink()

        # Dirty tracked file refused even with --allow-untracked
        (self.repo / ".agent-skills" / "skills.json").write_text("{}\n", encoding="utf-8")
        r_dirty = self.run_helper("--allow-untracked")
        self.assertNotEqual(r_dirty.returncode, 0)
        _git(self.repo, "checkout", "--", ".agent-skills/skills.json")

        # Wrong branch refused
        _git(self.repo, "checkout", "main")
        r_branch = self.run_helper()
        self.assertNotEqual(r_branch.returncode, 0)
        self.assertIn("work-brench", r_branch.stderr)

    def test_refuses_existing_local_or_remote_backup(self) -> None:
        (self.repo / "feature.txt").write_text("change\n", encoding="utf-8")
        _git(self.repo, "add", "feature.txt")
        _git(self.repo, "commit", "-m", "feat")

        _git(self.repo, "branch", "backup/v2.1.0", "main")
        r_local = self.run_helper()
        self.assertNotEqual(r_local.returncode, 0)
        self.assertIn("already exists locally", r_local.stderr)

        _git(self.repo, "push", "origin", "backup/v2.1.0")
        _git(self.repo, "branch", "-D", "backup/v2.1.0")
        r_remote = self.run_helper()
        self.assertNotEqual(r_remote.returncode, 0)
        self.assertIn("already exists on origin", r_remote.stderr)

    def test_happy_path_merges_creates_backup_pushes_and_preserves_untracked(self) -> None:
        (self.repo / "feature.txt").write_text("hello\n", encoding="utf-8")
        _git(self.repo, "add", "feature.txt")
        _git(self.repo, "commit", "-m", "feat: add feature")
        untracked = self.repo / "keep-local.log"
        untracked.write_text("keep me\n", encoding="utf-8")

        res = self.run_helper("--allow-untracked")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(_git(self.repo, "branch", "--show-current").stdout.strip(), "work-brench")
        self.assertTrue(untracked.is_file())
        self.assertEqual(untracked.read_text(encoding="utf-8"), "keep me\n")

        main_sha = _git(self.repo, "rev-parse", "main").stdout.strip()
        wb_sha = _git(self.repo, "rev-parse", "work-brench").stdout.strip()
        bak_sha = _git(self.repo, "rev-parse", "backup/v2.1.0").stdout.strip()
        remote_main = _git(self.origin, "rev-parse", "refs/heads/main").stdout.strip()
        remote_bak = _git(self.origin, "rev-parse", "refs/heads/backup/v2.1.0").stdout.strip()

        self.assertEqual(main_sha, wb_sha)
        self.assertEqual(main_sha, bak_sha)
        self.assertEqual(main_sha, remote_main)
        self.assertEqual(main_sha, remote_bak)
        self.assertEqual(_git(self.repo, "ls-files", "keep-local.log").stdout.strip(), "")


if __name__ == "__main__":
    unittest.main()
