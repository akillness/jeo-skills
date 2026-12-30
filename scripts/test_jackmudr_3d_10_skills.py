#!/usr/bin/env python3
"""Offline contract checks for jackmudr-3d-core-10 (10 vetted source-pinned 3D operator skills)."""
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
REFERENCE_PREFLIGHT = SKILLS_ROOT / "skylos" / "scripts" / "preflight.py"

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
REL_ESCAPE_LINK = re.compile(r"\]\(\.\./")
PIPE_TO_SHELL_RE = re.compile(r"\b(?:curl|wget)\b[^|\n]{0,200}\|\s*(?:sudo\s+)?(?:ba|z|da|k)?sh\b", re.I)

BUNDLE_SLUGS = [
    "three-geospatial",
    "filament",
    "spark",
    "mesh2motion",
    "meshlab",
    "infinigen",
    "openmoonray",
    "dream-textures",
    "open-3d-skills",
    "polyhavenassets",
]

EXCLUDED_SOURCES = [
    "Tencent-Hunyuan/HunyuanWorld-1.0",
    "vvoovv/blosm",
    "Poly-Haven/polyhaven-blender",
    "facebookresearch/vggt",
    "microsoft/TRELLIS.2",
    "VAST-AI-Research/TripoSG",
    "ByteDance-Seed/Depth-Anything-3",
    "nv-tlabs/kimodo",
]

SKILLS = {
    "three-geospatial": {
        "repo": "takram-design-engineering/three-geospatial",
        "commit": "b012ad06d858fc035d88aacfd73f092f93c994e4",
        "license": "MIT",
        "category": "web",
        "subcategory": "graphics",
        "interface": "library",
        "caveat_tokens": ["@takram/three-atmosphere", "@takram/three-clouds", "WebGPU"],
    },
    "filament": {
        "repo": "google/filament",
        "commit": "4ba9a34739acd325f3fad13cbd5fde3ca8b33eac",
        "license": "Apache-2.0",
        "category": "game",
        "subcategory": "client",
        "interface": "library",
        "caveat_tokens": ["matc", "cmgen", "MSYS2", "1.82.0"],
    },
    "spark": {
        "repo": "sparkjsdev/spark",
        "commit": "6af54f082c6d11a39418e6ca50a17bccb45170c6",
        "license": "MIT",
        "category": "web",
        "subcategory": "graphics",
        "interface": "library",
        "caveat_tokens": ["SparkRenderer", "SplatMesh", ".SPZ", ".SOG", "trimAccumulators"],
    },
    "mesh2motion": {
        "repo": "Mesh2Motion/mesh2motion-app",
        "commit": "342da14956893dab0d2a4687588c2ce09f423e01",
        "license": "MIT AND CC0-1.0",
        "category": "game",
        "subcategory": "animation",
        "interface": "hybrid",
        "caveat_tokens": ["MIT AND CC0-1.0", "LICENSE-MIT.MD", "LICENSE-CC0.MD", "CC-BY", "M2M_API_BASE_URL"],
    },
    "meshlab": {
        "repo": "cnr-isti-vclab/meshlab",
        "commit": "71e7b0b53cd98f520f84cb17b31bac6f1ef947cc",
        "license": "GPL-3.0",
        "category": "game",
        "subcategory": "tooling",
        "interface": "desktop",
        "caveat_tokens": ["VCGlib", "2025.07", "GPL-3.0", "meshoptimizer"],
    },
    "infinigen": {
        "repo": "princeton-vl/infinigen",
        "commit": "3a33ea7191a9cece395eb572ee6136643b3c2a80",
        "license": "BSD-3-Clause",
        "category": "game",
        "subcategory": "art-resources",
        "interface": "cli",
        "caveat_tokens": ["16 GB", "INFINIGEN_MINIMAL_INSTALL", "bpy==4.2.0", "infinigen2"],
    },
    "openmoonray": {
        "repo": "OpenMoonRay/openmoonray",
        "commit": "4d9c3df7ef165d6251f52465ca39df384828fb82",
        "license": "Apache-2.0",
        "category": "creative-media",
        "subcategory": "design",
        "interface": "cli",
        "caveat_tokens": ["MOONRAY_WORK_ROOT", "Xcode.app", "MetalToolchain", "macos-vfx2026", "git-lfs"],
    },
    "dream-textures": {
        "repo": "carson-katri/dream-textures",
        "commit": "5895fcb5cb20eab1885276145b4d6ecec3d5a191",
        "license": "GPL-3.0",
        "category": "game",
        "subcategory": "art-resources",
        "interface": "desktop",
        "caveat_tokens": ["mac-mps-cpu.txt", "Apple Silicon", "com.apple.quarantine", "separate model licenses"],
    },
    "open-3d-skills": {
        "repo": "Moh4696/open-3d-skills",
        "commit": "abb53d2322de84e18c644c4fb43bbddd2cb6ca7e",
        "license": "MIT",
        "category": "web",
        "subcategory": "graphics",
        "interface": "workflow",
        "caveat_tokens": [
            "alpha-cutout",
            "cursor-rig",
            "exploded-view",
            "frame-capture",
            "motion-assets",
            "render-reel",
            "scroll-film",
            "site-check",
            "threejs-scene",
            "threejs-fundamentals",
            "3d-vibe-coding",
        ],
    },
    "polyhavenassets": {
        "repo": "Poly-Haven/polyhavenassets",
        "commit": "014da32f2e3a3ac81782451c802efbdc5a00de93",
        "license": "GPL-3.0",
        "category": "game",
        "subcategory": "art-resources",
        "interface": "desktop",
        "caveat_tokens": ["Poly-Haven/polyhaven-blender", "404", "4.5", "5.3", "5.4+"],
    },
}


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class Jackmudr3D10SkillsTests(unittest.TestCase):
    def test_manifest_bundle_relationships_and_exclusions(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        self.assertGreaterEqual(manifest["skill_count"], 648)

        by_name = {s["name"]: s for s in manifest["skills"]}
        self.assertEqual(manifest["bundles"]["jackmudr-3d-core-10"], BUNDLE_SLUGS)

        for name, cfg in SKILLS.items():
            self.assertIn(name, by_name)
            entry = by_name[name]
            self.assertEqual(entry["category"], cfg["category"])
            self.assertEqual(entry["subcategory"], cfg["subcategory"])
            self.assertEqual(entry["interface"], cfg["interface"])
            self.assertIn(name, manifest["categories"][cfg["category"]])
            self.assertIn(name, manifest["subcategories"][cfg["category"]][cfg["subcategory"]])

        # Confirm excluded repositories are not registered as live skill sources
        all_sources = {str(s.get("source") or "").lower() for s in manifest["skills"]}
        for excluded in EXCLUDED_SOURCES:
            low = excluded.lower()
            self.assertFalse(
                any(low in src for src in all_sources),
                f"Excluded repository {excluded} must not appear as a skill source",
            )

        for gname in (
            "web-3d-rendering-and-splatting",
            "3d-rendering-and-mesh-pipelines",
            "blender-3d-asset-and-texture-addons",
        ):
            grp = manifest["relationship_groups"][gname]
            self.assertEqual(grp["mode"], "adjacent")
            self.assertIn("note", grp)
            self.assertNotIn("description", grp)
            self.assertGreaterEqual(len(grp["members"]), 2)

    def test_skills_structure_toon_pins_caveats_and_hygiene(self) -> None:
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()
        for name, cfg in SKILLS.items():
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
                for forbidden in ("category", "subcategory", "tags", "relationships"):
                    self.assertNotIn(forbidden, fm)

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

                # Zero pipe-to-shell commands and zero local user paths anywhere in the skill dir
                for fpath in sdir.rglob("*"):
                    if fpath.is_file():
                        txt = fpath.read_text(encoding="utf-8")
                        self.assertIsNone(PIPE_TO_SHELL_RE.search(txt), f"Pipe-to-shell pattern in {fpath}")
                        self.assertNotIn("/Users/", txt, f"Local path leak in {fpath}")

    def test_preflight_offline_and_synthetic_repo_match_mismatch(self) -> None:
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        for name in SKILLS:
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
        self.assertIn("## X (@Jackmudr) 10 vetted 3D core operators", attribution)
        self.assertIn("### X (@Jackmudr) 10 Vetted 3D Core Operators (On-Demand)", on_demand)
        self.assertIn("### X (@Jackmudr) 10 Vetted 3D Core Operators (On-Demand)", setup_doc)
        for name, cfg in SKILLS.items():
            self.assertIn(f"`{name}`", attribution)
            self.assertIn(cfg["repo"], attribution)
            self.assertIn(f"[`{name}`]", on_demand)
            self.assertIn(f"[`{name}`]", setup_doc)


if __name__ == "__main__":
    unittest.main()
