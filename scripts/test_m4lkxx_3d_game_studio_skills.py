#!/usr/bin/env python3
"""Offline packaging, provenance, absorb-reference, and blender-mcp refresh tests for m4lkxx 3D Game Studio skills."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / ".agent-skills"
JS_REF_PREFLIGHT = SKILLS_ROOT / "react-three-fiber" / "scripts" / "preflight.py"
RUST_REF_PREFLIGHT = SKILLS_ROOT / "beads" / "scripts" / "preflight.py"

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")

NEW_SKILLS = [
    {
        "name": "playcanvas",
        "repo": "playcanvas/engine",
        "commit": "c76b6ff5c608484d46be0047803697ef97634b68",
        "license": "MIT",
        "category": "game",
        "subcategory": "web",
        "ref_preflight": JS_REF_PREFLIGHT,
        "sample_pkg": {"dependencies": {"playcanvas": "^2.25.0"}},
        "expected_dep": "dep:playcanvas",
    },
    {
        "name": "babylonjs",
        "repo": "BabylonJS/Babylon.js",
        "commit": "4da6161ea459fd813a16fb5abd1f38a89e61c02e",
        "license": "Apache-2.0",
        "category": "game",
        "subcategory": "web",
        "ref_preflight": JS_REF_PREFLIGHT,
        "sample_pkg": {"dependencies": {"@babylonjs/core": "^9.40.0", "@babylonjs/loaders": "^9.40.0"}},
        "expected_dep": "dep:@babylonjs/core",
    },
    {
        "name": "bevy",
        "repo": "bevyengine/bevy",
        "commit": "58afec7ae93e6e62f3ab800e1e5ce98e77446655",
        "license": "MIT OR Apache-2.0",
        "category": "game",
        "subcategory": "client",
        "ref_preflight": RUST_REF_PREFLIGHT,
        "sample_pkg": None,
        "expected_dep": None,
    },
    {
        "name": "three-quarks",
        "repo": "Alchemist0823/three.quarks",
        "commit": "9d0445c5949c7da570f412ad7007efecd0357886",
        "license": "MIT",
        "category": "game",
        "subcategory": "motion-vfx",
        "ref_preflight": JS_REF_PREFLIGHT,
        "sample_pkg": {"dependencies": {"three": "^0.188.0", "three.quarks": "^0.18.0"}},
        "expected_dep": "dep:three.quarks",
    },
    {
        "name": "tonejs",
        "repo": "Tonejs/Tone.js",
        "commit": "92135cae10d5f9791a65f7fdccd069f8a83f38a0",
        "license": "MIT",
        "category": "creative-media",
        "subcategory": "audio",
        "ref_preflight": JS_REF_PREFLIGHT,
        "sample_pkg": {"dependencies": {"tone": "^15.1.22"}},
        "expected_dep": "dep:tone",
    },
]

ABSORB_CHECKS = [
    (
        "react-three-fiber",
        "references/drei-helpers.md",
        ["pmndrs/drei", "cde4f6aedb2a8a2cc22ea6b6b5209ce4dca3d823", "preset", "Lightformer"],
    ),
    (
        "threejs-postprocessing",
        "references/pmndrs-postprocessing.md",
        ["pmndrs/postprocessing", "a1f103559d15cf56cbcbb15d4373711b09418f3f", "Zlib", "EffectPass", "ACES_FILMIC"],
    ),
    (
        "godot-ai",
        "references/godot-mcp-alternatives.md",
        ["Coding-Solo/godot-mcp", "1209744fad78f3998f98c7394fd0f6ef50da5281", "2026-04-16", "@modelcontextprotocol/sdk", "0.6.0"],
    ),
    (
        "video-production",
        "references/deterministic-motion-qa.md",
        ["timing.json", "renderAt(t)", "-nostdin", "bt709", "-14 LUFS", "-1 dBTP"],
    ),
    (
        "threejs-fundamentals",
        "references/r187-r188-migration-notes.md",
        ["THREE.Timer", "PCFShadowMap", "await renderer.init()", "?pass=clay|wire"],
    ),
    (
        "blender-gamedev-skills",
        "references/blender-52-lts-api-notes.md",
        ["action_slot", "BLENDER_EEVEE", "Emission Color", "Specular IOR Level", "compositing_node_group", "--python-exit-code 1"],
    ),
]


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class M4lkxx3DGameStudioSkillsTest(unittest.TestCase):
    def test_catalog_manifest_bundle_and_groups(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        by_name = {s["name"]: s for s in manifest["skills"]}
        self.assertEqual(manifest["bundles"]["m4lkxx-3d-game-studio"], [s["name"] for s in NEW_SKILLS])

        for cfg in NEW_SKILLS:
            name = cfg["name"]
            self.assertIn(name, by_name)
            entry = by_name[name]
            self.assertEqual(entry["category"], cfg["category"])
            self.assertEqual(entry["subcategory"], cfg["subcategory"])
            self.assertIn(name, manifest["categories"][cfg["category"]])
            self.assertIn(name, manifest["subcategories"][cfg["category"]][cfg["subcategory"]])

        self.assertIn("playcanvas", manifest["relationship_groups"]["web-3d-game-engines"]["members"])
        self.assertIn("babylonjs", manifest["relationship_groups"]["web-3d-game-engines"]["members"])
        self.assertIn("bevy", manifest["relationship_groups"]["rust-3d-and-physics"]["members"])
        self.assertIn("tonejs", manifest["relationship_groups"]["procedural-web-audio-and-vfx"]["members"])
        self.assertIn("three-quarks", manifest["relationship_groups"]["procedural-web-audio-and-vfx"]["members"])

    def test_new_skills_structure_toon_source_evals_and_preflight(self) -> None:
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        for cfg in NEW_SKILLS:
            name = cfg["name"]
            sdir = SKILLS_ROOT / name
            skill_md = (sdir / "SKILL.md").read_text(encoding="utf-8")
            fm, body = parse_frontmatter(skill_md)

            self.assertEqual(fm["name"], name)
            self.assertLessEqual(len(fm["description"]), 1024)
            self.assertNotIn("|", fm["description"])
            self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
            self.assertEqual(fm["license"], cfg["license"])
            self.assertEqual(fm["metadata"]["source"], f"https://github.com/{cfg['repo']}")
            self.assertEqual(fm["metadata"]["upstream_commit"], cfg["commit"])
            self.assertTrue(HEX40.match(fm["metadata"]["upstream_commit"]))
            self.assertNotIn("category", fm)
            self.assertNotIn("subcategory", fm)
            self.assertNotIn("tags", fm)
            self.assertIn("## When to use this skill", body)
            self.assertIn("## Instructions", body)
            self.assertIn("## References", body)

            toon_bytes = (sdir / "SKILL.toon").read_bytes()
            self.assertLessEqual(len(toon_bytes), 1536, f"{name}/SKILL.toon exceeds 1536B")
            self.assertIn(name, toon_bytes.decode("utf-8"))

            src = json.loads((sdir / "references" / "source.json").read_text(encoding="utf-8"))
            self.assertEqual(src["schema_version"], 1)
            self.assertEqual(src["skill"], name)
            self.assertEqual(src["repository"], cfg["repo"])
            self.assertEqual(src["commit"], cfg["commit"])
            self.assertEqual(src["license"], cfg["license"])
            self.assertGreaterEqual(len(src["files"]), 3)
            for item in src["files"]:
                self.assertTrue(HEX64.match(item["sha256"]))
                self.assertGreater(item["size"], 0)
                self.assertEqual(item["url"], f"https://github.com/{cfg['repo']}/blob/{cfg['commit']}/{item['path']}")

            upstream_md = (sdir / "references" / "upstream.md").read_text(encoding="utf-8")
            self.assertIn(cfg["repo"], upstream_md)
            self.assertIn(cfg["commit"], upstream_md)
            self.assertIn(cfg["license"], upstream_md)

            evals = json.loads((sdir / "evals" / "evals.json").read_text(encoding="utf-8"))
            self.assertEqual(evals["skill_name"], name)
            self.assertGreaterEqual(len(evals["evals"]), 3)
            for ev in evals["evals"]:
                self.assertGreaterEqual(len(ev["assertions"]), 2)

            preflight_py = sdir / "scripts" / "preflight.py"
            self.assertEqual(preflight_py.read_bytes(), cfg["ref_preflight"].read_bytes())

            # Offline inventory
            proc = subprocess.run(
                [sys.executable, "-B", str(preflight_py), "--json"],
                cwd=str(sdir),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"{name} preflight failed: {proc.stdout} {proc.stderr}")
            data = json.loads(proc.stdout)
            self.assertEqual(data["skill"], name)
            self.assertEqual(data["status"], "ok")
            self.assertFalse(data["runtime_verified"])

            # Synthetic /private/tmp --repo match & mismatch check
            repo_dir = Path(tempfile.mkdtemp(prefix=f"{name}-repo-", dir=tmp_base)).resolve()
            skill_parent = Path(tempfile.mkdtemp(prefix=f"{name}-skill-", dir=tmp_base)).resolve()
            try:
                for item in src["files"]:
                    dest = repo_dir / item["path"]
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(b"mismatch\n")
                bad = subprocess.run(
                    [sys.executable, "-B", str(preflight_py), "--repo", str(repo_dir), "--json"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(bad.returncode, 1)
                self.assertEqual(json.loads(bad.stdout)["status"], "blocked")

                skill_copy = skill_parent / name
                (skill_copy / "scripts").mkdir(parents=True)
                (skill_copy / "references").mkdir(parents=True)
                shutil.copy2(preflight_py, skill_copy / "scripts" / "preflight.py")
                synth_files = []
                for item in src["files"]:
                    raw = f"synthetic-{name}-{item['path']}\n".encode("utf-8")
                    (repo_dir / item["path"]).write_bytes(raw)
                    synth_files.append({
                        "path": item["path"],
                        "sha256": hashlib.sha256(raw).hexdigest(),
                        "size": len(raw),
                        "url": item["url"],
                    })
                synth_src = dict(src, files=synth_files)
                (skill_copy / "references" / "source.json").write_text(json.dumps(synth_src), encoding="utf-8")
                good = subprocess.run(
                    [sys.executable, "-B", str(skill_copy / "scripts" / "preflight.py"), "--repo", str(repo_dir), "--json"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(good.returncode, 0, good.stdout)
                self.assertEqual(json.loads(good.stdout)["status"], "ok")

                if cfg["sample_pkg"] is not None:
                    (repo_dir / "package.json").write_text(json.dumps(cfg["sample_pkg"]), encoding="utf-8")
                    proj = subprocess.run(
                        [sys.executable, "-B", str(preflight_py), "--project", str(repo_dir), "--json"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(proj.returncode, 0, proj.stdout)
                    checks = {c["name"]: c for c in json.loads(proj.stdout)["checks"]}
                    self.assertEqual(checks[cfg["expected_dep"]]["status"], "declared")
            finally:
                shutil.rmtree(repo_dir, ignore_errors=True)
                shutil.rmtree(skill_parent, ignore_errors=True)

    def test_bevy_dual_license_strictly_recorded(self) -> None:
        fm, body = parse_frontmatter((SKILLS_ROOT / "bevy" / "SKILL.md").read_text(encoding="utf-8"))
        src = json.loads((SKILLS_ROOT / "bevy" / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(fm["license"], "MIT OR Apache-2.0")
        self.assertEqual(src["license"], "MIT OR Apache-2.0")
        self.assertIn("MIT OR Apache-2.0", body)

    def test_absorb_references_and_links(self) -> None:
        for skill, rel, tokens in ABSORB_CHECKS:
            sdir = SKILLS_ROOT / skill
            ref_path = sdir / rel
            self.assertTrue(ref_path.is_file(), f"Missing {skill}/{rel}")
            ref_text = ref_path.read_text(encoding="utf-8")
            for tok in tokens:
                self.assertIn(tok, ref_text, f"Missing {tok!r} in {skill}/{rel}")
            skill_md = (sdir / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(rel, skill_md, f"{skill}/SKILL.md missing link to {rel}")

        cine_md = (SKILLS_ROOT / "threejs-cinematic-scenes" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("../threejs-fundamentals/references/r187-r188-migration-notes.md", cine_md)
        self.assertIn("../video-production/references/deterministic-motion-qa.md", cine_md)

    def test_blender_mcp_urgent_refresh(self) -> None:
        bdir = SKILLS_ROOT / "blender-mcp"
        skill_md = (bdir / "SKILL.md").read_text(encoding="utf-8")
        fm, body = parse_frontmatter(skill_md)
        self.assertEqual(fm["license"], "GPL-3.0-or-later")
        self.assertEqual(fm["metadata"]["source"], "https://github.com/ahujasid/mcp-for-blender")
        self.assertEqual(fm["metadata"]["upstream_commit"], "ed60f22a78d1a30e57178622092dcb6bda0fa9e6")
        self.assertNotIn("tags", fm.get("metadata", {}))
        self.assertIn("rust-blender-mcp", body)
        self.assertIn("RenderBoy", body)
        self.assertIn("render_cloud", body)
        self.assertIn("Hunyuan3D-2", body)
        self.assertIn("South Korea", body)
        self.assertIn("6105436", body)

        toon_bytes = (bdir / "SKILL.toon").read_bytes()
        self.assertLessEqual(len(toon_bytes), 1536)

        src = json.loads((bdir / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(src["repository"], "ahujasid/mcp-for-blender")
        self.assertEqual(src["commit"], "ed60f22a78d1a30e57178622092dcb6bda0fa9e6")
        self.assertEqual(src["license"], "GPL-3.0-or-later")
        self.assertEqual(len(src["files"]), 5)
        for item in src["files"]:
            self.assertTrue(HEX64.match(item["sha256"]))
            self.assertGreater(item["size"], 0)

        for cmd in ("doctor", "posture"):
            proc = subprocess.run(
                [sys.executable, "-B", str(bdir / "scripts" / "blender-mcp-check.py"), cmd, "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["pinned_commit"], "ed60f22a78d1a30e57178622092dcb6bda0fa9e6")
            self.assertEqual(payload["expected_addon_protocol_version"], 23)

    def test_attribution_setup_docs_and_clean_room_exclusions(self) -> None:
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        runtimes_doc = (ROOT / "docs" / "on-demand-runtimes.md").read_text(encoding="utf-8")

        for cfg in NEW_SKILLS:
            self.assertIn(f"`{cfg['name']}`", attribution)
            self.assertIn(cfg["repo"], attribution)
            self.assertIn(f"[`{cfg['name']}`]", setup_doc)
        self.assertIn("ahujasid/mcp-for-blender", attribution)
        self.assertIn("GPL-3.0-or-later", attribution)
        self.assertIn("ahujasid/mcp-for-blender", setup_doc)
        self.assertIn("ahujasid/mcp-for-blender", runtimes_doc)

        # Clean-room & privacy check across all touched skill files
        touched_paths: list[Path] = []
        for cfg in NEW_SKILLS:
            touched_paths.extend(p for p in (SKILLS_ROOT / cfg["name"]).rglob("*") if p.is_file())
        for skill, rel, _ in ABSORB_CHECKS:
            touched_paths.append(SKILLS_ROOT / skill / rel)
        touched_paths.extend(p for p in (SKILLS_ROOT / "blender-mcp").rglob("*") if p.is_file())

        for p in touched_paths:
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("t.me/", txt, f"Disallowed t.me/ link in {p}")
            self.assertNotIn("/Users/", txt, f"Disallowed local path in {p}")


if __name__ == "__main__":
    unittest.main()
