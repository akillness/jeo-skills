#!/usr/bin/env python3
"""Offline contract checks for design-studio-15 (4 preserved + 11 newly added source-pinned skills)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / ".agent-skills"
REFERENCE_PREFLIGHT = SKILLS_ROOT / "beads" / "scripts" / "preflight.py"

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
REL_ESCAPE_LINK = re.compile(r"\]\(\.\./")

DESIGN_STUDIO_15 = [
    "design-taste-frontend",
    "open-design",
    "frontend-design",
    "superdesign",
    "react-bits",
    "magicui",
    "scroll-craft",
    "threeui",
    "morphicons",
    "pattern-craft",
    "flexoki",
    "departure-mono",
    "fluentui-emoji",
    "app-store-screenshots",
    "figma-to-code",
]

PRESERVED_EXISTING = [
    "design-taste-frontend",
    "open-design",
    "superdesign",
    "react-bits",
]

NEW_SKILLS = {
    "frontend-design": {
        "repo": "anthropics/skills",
        "commit": "719bc4d770751e89b8937629f83a2f87bcdef070",
        "license": "Apache-2.0",
        "category": "web",
        "subcategory": "design",
        "caveat_tokens": ["THIRD_PARTY_NOTICES.md", "skills/frontend-design"],
    },
    "magicui": {
        "repo": "magicuidesign/magicui",
        "commit": "137127801e6eae71132d01ab01d915aa0e68e9ad",
        "license": "MIT",
        "category": "web",
        "subcategory": "frontend",
        "caveat_tokens": ["Magic UI Pro", "shadcn@4.24.1"],
    },
    "scroll-craft": {
        "repo": "nateherkai/scroll-craft",
        "commit": "75d81f74e83692add18cd7a8a8e078b8a887a579",
        "license": "MIT",
        "category": "web",
        "subcategory": "design",
        "caveat_tokens": ["EXAMPLES.md", "kie.ai"],
    },
    "threeui": {
        "repo": "MengTo/threeui",
        "commit": "68802d5428071ada5c20db8094b1649e6bb770ed",
        "license": "MIT",
        "category": "web",
        "subcategory": "graphics",
        "caveat_tokens": ["ThreeUI Pro", "OFL-1.1"],
    },
    "morphicons": {
        "repo": "guillermolg00/morphicons",
        "commit": "8c3e3c7cd717b2381f8f35cf6c245afd80d8d7df",
        "license": "MIT",
        "category": "web",
        "subcategory": "frontend",
        "caveat_tokens": ["lucide-react", "morphicons/react"],
    },
    "pattern-craft": {
        "repo": "megh-bari/pattern-craft",
        "commit": "1550af7903f50b4f19a1b44786f27ca01f3ef6ab",
        "license": "MIT",
        "category": "web",
        "subcategory": "design",
        "caveat_tokens": ["JSX (React/Next.js) and Tailwind CSS", "pointer-events-none"],
    },
    "flexoki": {
        "repo": "kepano/flexoki",
        "commit": "8d723bac4a9ac46adfdf99d42155286977aac72a",
        "license": "MIT",
        "category": "web",
        "subcategory": "design",
        "caveat_tokens": ["#FFFCF0", "css/flexoki.css"],
    },
    "departure-mono": {
        "repo": "rektdeckard/departure-mono",
        "commit": "75152a3f1e6dacdd248a6c397c97dbf27e33eea0",
        "license": "MIT AND OFL-1.1",
        "category": "creative-media",
        "subcategory": "design",
        "caveat_tokens": ["OFL-1.1", "11px"],
    },
    "fluentui-emoji": {
        "repo": "microsoft/fluentui-emoji",
        "commit": "1ffb34c752ecf5d402f04cfb4b392c77f57c54bc",
        "license": "MIT",
        "category": "creative-media",
        "subcategory": "design",
        "caveat_tokens": ["sparse-checkout", "High Contrast"],
    },
    "app-store-screenshots": {
        "repo": "ParthJadhav/app-store-screenshots",
        "commit": "6c45ef6368b3f818a30eaceeacc9153acddfec7d",
        "license": "MIT",
        "category": "creative-media",
        "subcategory": "design",
        "caveat_tokens": ["capture-iphone-duo.sh", "eval"],
    },
    "figma-to-code": {
        "repo": "bernaferrari/FigmaToCode",
        "commit": "d279a7149cc305da2b8fad8072b7a230068a0395",
        "license": "GPL-3.0-only",
        "category": "web",
        "subcategory": "frontend",
        "caveat_tokens": ["GPL-3.0-only", "FIGMA_TOKEN"],
    },
}


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class DesignStudio15SkillsTests(unittest.TestCase):
    def test_manifest_bundle_relationships_and_preserved_invariants(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        self.assertGreaterEqual(manifest["skill_count"], 618)

        by_name = {s["name"]: s for s in manifest["skills"]}
        for skill in DESIGN_STUDIO_15:
            self.assertIn(skill, by_name)

        self.assertEqual(manifest["bundles"]["design-studio-15"], DESIGN_STUDIO_15)
        self.assertEqual(len(manifest["bundles"]["ui-design-repositories"]), 10)
        self.assertNotIn("frontend-design", manifest["bundles"]["ui-design-repositories"])

        stack = manifest["relationship_groups"]["design-studio-stack"]
        self.assertEqual(stack["mode"], "adjacent")
        self.assertEqual(stack["members"], DESIGN_STUDIO_15)
        self.assertIn("frontend-design", manifest["relationship_groups"]["web-design"]["members"])

        for name, cfg in NEW_SKILLS.items():
            self.assertEqual(by_name[name]["category"], cfg["category"])
            self.assertEqual(by_name[name]["subcategory"], cfg["subcategory"])
            self.assertIn(name, manifest["categories"][cfg["category"]])
            self.assertIn(name, manifest["subcategories"][cfg["category"]][cfg["subcategory"]])

        for preserved in PRESERVED_EXISTING:
            self.assertTrue((SKILLS_ROOT / preserved / "SKILL.md").is_file())

    def test_new_skills_structure_toon_source_pins_and_caveats(self) -> None:
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()
        for name, cfg in NEW_SKILLS.items():
            with self.subTest(skill=name):
                sdir = SKILLS_ROOT / name
                for rel in (
                    "SKILL.md",
                    "SKILL.toon",
                    "references/upstream.md",
                    "references/source.json",
                    "evals/evals.json",
                    "scripts/preflight.py",
                ):
                    self.assertTrue((sdir / rel).is_file(), f"Missing {name}/{rel}")

                skill_md = (sdir / "SKILL.md").read_text(encoding="utf-8")
                fm, body = parse_frontmatter(skill_md)
                self.assertEqual(fm["name"], name)
                collapsed_desc = " ".join(str(fm["description"]).split())
                self.assertLessEqual(len(collapsed_desc), 1024)
                self.assertNotIn("|", collapsed_desc)
                self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
                self.assertEqual(fm["license"], cfg["license"])
                self.assertEqual(fm["metadata"]["source"], f"https://github.com/{cfg['repo']}")
                self.assertEqual(fm["metadata"]["upstream_commit"], cfg["commit"])
                if name == "frontend-design":
                    self.assertEqual(fm["metadata"]["upstream_subpath"], "skills/frontend-design")

                self.assertIsNone(REL_ESCAPE_LINK.search(skill_md), f"{name}/SKILL.md contains ../ link")
                for section in (
                    "## When to use this skill",
                    "## Instructions",
                    "## Examples",
                    "## Best practices",
                    "## References",
                ):
                    self.assertIn(section, body)
                for token in cfg["caveat_tokens"]:
                    self.assertIn(token, body, f"{name}/SKILL.md missing caveat token {token!r}")

                toon_bytes = (sdir / "SKILL.toon").read_bytes()
                self.assertLessEqual(len(toon_bytes), 1536, f"{name}/SKILL.toon exceeds 1536B")
                self.assertTrue(toon_bytes.decode("utf-8").startswith(f"N:{name}\n"))

                src = json.loads((sdir / "references" / "source.json").read_text(encoding="utf-8"))
                self.assertEqual(src["schema_version"], 1)
                self.assertEqual(src["skill"], name)
                self.assertEqual(src["repository"], cfg["repo"])
                self.assertEqual(src["branch"], "main")
                self.assertEqual(src["commit"], cfg["commit"])
                self.assertTrue(HEX40.match(src["commit"]))
                self.assertEqual(src["license"], cfg["license"])
                self.assertGreaterEqual(len(src["files"]), 6)
                for item in src["files"]:
                    self.assertTrue(HEX64.match(item["sha256"]), f"Bad hash in {name}/{item['path']}")
                    self.assertGreater(item["size"], 0)
                    self.assertEqual(
                        item["url"],
                        f"https://github.com/{cfg['repo']}/blob/{cfg['commit']}/{item['path']}",
                    )

                evals = json.loads((sdir / "evals" / "evals.json").read_text(encoding="utf-8"))
                self.assertEqual(evals["skill_name"], name)
                self.assertGreaterEqual(len(evals["evals"]), 4)
                for ev in evals["evals"]:
                    self.assertTrue(ev["prompt"])
                    self.assertTrue(ev["expected_output"])
                    self.assertGreaterEqual(len(ev["assertions"]), 2)

                preflight_py = sdir / "scripts" / "preflight.py"
                self.assertTrue(preflight_py.stat().st_mode & stat.S_IXUSR)
                self.assertEqual(preflight_py.read_bytes(), ref_bytes)

    def test_preflight_offline_and_synthetic_repo_match_mismatch(self) -> None:
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        for name in NEW_SKILLS:
            with self.subTest(skill=name):
                preflight_py = SKILLS_ROOT / name / "scripts" / "preflight.py"
                proc = subprocess.run(
                    [sys.executable, "-B", str(preflight_py), "--json"],
                    cwd=str(SKILLS_ROOT / name),
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                data = json.loads(proc.stdout)
                self.assertEqual(data["skill"], name)
                self.assertEqual(data["status"], "ok")
                self.assertFalse(data["runtime_verified"])
                self.assertFalse(data["source_checked"])

                manifest = json.loads((SKILLS_ROOT / name / "references" / "source.json").read_text(encoding="utf-8"))
                repo_dir = Path(tempfile.mkdtemp(prefix=f"{name}-repo-", dir=tmp_base)).resolve()
                skill_parent = Path(tempfile.mkdtemp(prefix=f"{name}-skill-", dir=tmp_base)).resolve()
                try:
                    for item in manifest["files"]:
                        dest = repo_dir / item["path"]
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(b"mismatch\n")
                    bad = subprocess.run(
                        [sys.executable, "-B", str(preflight_py), "--repo", str(repo_dir), "--json"],
                        cwd=str(SKILLS_ROOT / name),
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
                    self.assertEqual(json.loads(bad.stdout)["status"], "blocked")

                    skill_copy = skill_parent / name
                    (skill_copy / "scripts").mkdir(parents=True)
                    (skill_copy / "references").mkdir(parents=True)
                    shutil.copy2(preflight_py, skill_copy / "scripts" / "preflight.py")
                    synthetic_files = []
                    for item in manifest["files"]:
                        raw = f"synthetic-{item['path']}\n".encode("utf-8")
                        (repo_dir / item["path"]).write_bytes(raw)
                        synthetic_files.append({
                            "path": item["path"],
                            "size": len(raw),
                            "sha256": hashlib.sha256(raw).hexdigest(),
                            "url": item["url"],
                        })
                    (skill_copy / "references" / "source.json").write_text(
                        json.dumps(dict(manifest, files=synthetic_files), indent=2),
                        encoding="utf-8",
                    )
                    good = subprocess.run(
                        [sys.executable, "-B", str(skill_copy / "scripts" / "preflight.py"), "--repo", str(repo_dir), "--json"],
                        cwd=str(skill_copy),
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
                    good_data = json.loads(good.stdout)
                    self.assertEqual(good_data["status"], "ok")
                    self.assertTrue(good_data["source_checked"])
                    file_checks = [c for c in good_data["checks"] if c["name"].startswith("file:")]
                    self.assertEqual(len(file_checks), len(manifest["files"]))
                    self.assertTrue(all(c["status"] == "match" for c in file_checks))
                finally:
                    shutil.rmtree(repo_dir, ignore_errors=True)
                    shutil.rmtree(skill_parent, ignore_errors=True)

    def test_docs_synced(self) -> None:
        attribution = (REPO_ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        on_demand = (REPO_ROOT / "docs" / "on-demand-runtimes.md").read_text(encoding="utf-8")
        setup_doc = (REPO_ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        self.assertIn("## Design studio 15 operators", attribution)
        self.assertIn("### Design Studio 15 Operators (On-Demand)", on_demand)
        self.assertIn("### Design Studio 15 Operators (On-Demand)", setup_doc)
        for name, cfg in NEW_SKILLS.items():
            self.assertIn(f"`{name}`", attribution)
            self.assertIn(cfg["repo"], attribution)
            self.assertIn(f"[`{name}`]", on_demand)
            self.assertIn(f"[`{name}`]", setup_doc)


if __name__ == "__main__":
    unittest.main()
