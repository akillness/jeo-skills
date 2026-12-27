#!/usr/bin/env python3
"""Offline contract tests for the refreshed web-design skill bundle."""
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
SKILL_DIR = SKILLS_ROOT / "web-design"
SKILL_NAME = "web-design"
MAX_TOON_BYTES = 1536
MAX_DESCRIPTION_CHARS = 1024

LINK_RE = re.compile(r"!?\[[^\]\n]*\]\(<?([^\s)>]+)>?(?:\s+\"[^\"]*\")?\)")
PIPE_TO_SHELL_RE = re.compile(
    r"(?:(?:curl|wget)[^\n|]{0,200}\|\s*(?:ba|z|da|k)?sh\b|(?:irm|iwr)[^\n|]{0,200}\|\s*iex\b)",
    re.I,
)
DISALLOWED_BINARY_EXTS = {".ttf", ".otf", ".woff", ".woff2", ".png", ".ico", ".exe", ".dll", ".dylib", ".so", ".pyd"}
FORBIDDEN_LOCAL_PATH_RE = re.compile(r"(/Users/|/home/|/var/folders/)")
SOURCE_POST_VERBATIM_SNIPPETS = (
    "卧槽！终于知道",
    "问题可能根本不在模型",
    "苹果、谷歌、微软、IBM",
    "不要只输出理论和建议",
)

EXPECTED_REFS = (
    "references/enterprise-design-systems.md",
    "references/design-tokens-blueprint.md",
    "references/visual-verification-loop.md",
    "references/family-routing.md",
    "references/skill-catalog.md",
    "references/route-outs.md",
)


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class WebDesignSkillTest(unittest.TestCase):
    def test_manifest_and_frontmatter_contract(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        self.assertGreaterEqual(manifest["skill_count"], 630)

        entry = next((s for s in manifest["skills"] if s["name"] == SKILL_NAME), None)
        self.assertIsNotNone(entry)
        self.assertEqual(entry["category"], "web")
        self.assertEqual(entry["subcategory"], "design")
        self.assertEqual(entry["path"], f"{SKILL_NAME}/SKILL.md")
        self.assertEqual(str(entry["version"]), "2.0")
        self.assertIn(SKILL_NAME, manifest["categories"]["web"])
        self.assertIn(SKILL_NAME, manifest["subcategories"]["web"]["design"])
        self.assertNotIn(SKILL_NAME, manifest.get("retired_skills", {}))
        self.assertIn(SKILL_NAME, manifest["relationship_groups"]["web-design"]["members"])

        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        fm, body = parse_frontmatter(skill_md)
        self.assertEqual(fm["name"], SKILL_NAME)
        for forbidden in ("category", "subcategory", "tags", "relationships"):
            self.assertNotIn(forbidden, fm)
        if isinstance(fm.get("metadata"), dict):
            for forbidden in ("category", "subcategory", "tags", "relationships"):
                self.assertNotIn(forbidden, fm["metadata"])

        desc = " ".join(str(fm["description"]).split())
        self.assertTrue(desc)
        self.assertLessEqual(len(desc), MAX_DESCRIPTION_CHARS)
        self.assertNotIn("|", desc)
        self.assertEqual(" ".join(str(entry["description"]).split()), desc)

        for section in (
            "## When to use this skill",
            "## 4-System Enterprise Decision Matrix",
            "## Design Spec First (DESIGN.md + Design Tokens)",
            "## Closed-Loop Visual Verification Workflow",
            "## Instructions",
            "## Cross-routing boundaries",
            "## Examples",
            "## Best practices",
            "## References",
        ):
            self.assertIn(section, body)

        links = set(LINK_RE.findall(body))
        for expected in (*EXPECTED_REFS, "scripts/preflight.py", "scripts/fetch-upstream-skills.sh"):
            self.assertIn(expected, links)

        # Ensure every relative markdown link across the bundle stays inside SKILL_DIR.
        resolved_root = SKILL_DIR.resolve()
        for doc in SKILL_DIR.rglob("*.md"):
            for target in LINK_RE.findall(doc.read_text(encoding="utf-8")):
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                resolved = (doc.parent / unquote(parsed.path)).resolve()
                self.assertTrue(resolved.is_relative_to(resolved_root), f"Link escapes bundle: {doc}: {target}")
                self.assertTrue(resolved.is_file(), f"Broken local link: {doc}: {target}")

    def test_skill_toon_contract(self) -> None:
        toon_path = SKILL_DIR / "SKILL.toon"
        self.assertTrue(toon_path.is_file())
        raw = toon_path.read_bytes()
        self.assertLessEqual(len(raw), MAX_TOON_BYTES, f"SKILL.toon exceeds {MAX_TOON_BYTES} bytes: {len(raw)}")
        lines = raw.decode("utf-8").splitlines()
        self.assertTrue(lines)
        self.assertEqual(lines[0], f"N:{SKILL_NAME}")
        self.assertTrue(any(line.startswith("D:") for line in lines[1:]))
        self.assertTrue(any(line.startswith("G:") for line in lines[1:]))

    def test_reference_docs_and_official_urls(self) -> None:
        enterprise = (SKILL_DIR / "references/enterprise-design-systems.md").read_text(encoding="utf-8")
        for token in (
            "Apple Human Interface Guidelines",
            "Google Material Design 3",
            "Microsoft Fluent 2",
            "IBM Carbon Design System",
            "44",
            "48",
            "4px",
            "16 columns",
            "32px",
            "600",
            "840",
            "672",
            "1056",
            "1312",
            "1584",
            "Productive",
            "Expressive",
            "https://developer.apple.com/design/human-interface-guidelines/layout",
            "https://m3.material.io/foundations/layout/canonical-layouts",
            "https://m3.material.io/foundations/layout/breakpoints",
            "https://fluent2.microsoft.design/layout",
            "https://carbondesignsystem.com/building-blocks/foundations/spacing/overview",
        ):
            self.assertIn(token, enterprise)

        tokens_doc = (SKILL_DIR / "references/design-tokens-blueprint.md").read_text(encoding="utf-8")
        for token in (
            "DESIGN.md",
            "--font-",
            "--color-",
            "--space-",
            "--grid-",
            "--radius-",
            "--shadow-",
            "--size-",
            "prefers-color-scheme: dark",
            "4.5:1",
            "tokens.json",
        ):
            self.assertIn(token, tokens_doc)

        visual_doc = (SKILL_DIR / "references/visual-verification-loop.md").read_text(encoding="utf-8")
        for token in (
            "1440×900",
            "768×1024",
            "390×844",
            "scrollWidth",
            "playwright",
            "browser-harness",
            "agent-browser",
            "localhost",
            "127.0.0.1",
            "auto-fix",
        ):
            self.assertIn(token, visual_doc)

        route_outs = (SKILL_DIR / "references/route-outs.md").read_text(encoding="utf-8")
        for sibling in (
            "design-system",
            "design-md",
            "frontend-design",
            "responsive-design",
            "web-accessibility",
            "audit-ai-design-slop",
            "playwright",
            "browser-harness",
            "agent-browser",
        ):
            self.assertIn(sibling, route_outs)

    def test_evals_contract(self) -> None:
        evals = json.loads((SKILL_DIR / "evals/evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals["skill_name"], SKILL_NAME)
        self.assertEqual(evals["execution_status"], "not-run")
        cases = evals["evals"]
        self.assertGreaterEqual(len(cases), 9)
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        self.assertEqual(len({c["prompt"] for c in cases}), len(cases))
        for case in cases:
            self.assertTrue(case["prompt"].strip())
            self.assertTrue(case["expected_output"].strip())
            self.assertGreaterEqual(len(case["assertions"]), 2)
        combined = " ".join(c["prompt"] + " " + c["expected_output"] for c in cases)
        for pillar in ("IBM Carbon", "DESIGN.md", "1440×900", "768×1024", "390×844", "audit-ai-design-slop"):
            self.assertIn(pillar, combined)

    def test_offline_preflight_bundle_and_synthetic_projects(self) -> None:
        preflight = SKILL_DIR / "scripts/preflight.py"
        self.assertTrue(preflight.is_file())

        # Audit-hook run proves zero socket or subprocess operations inside preflight.py.
        guarded_runner = (
            "import runpy, sys\n"
            "def forbid(event, args):\n"
            "    if event.startswith('socket.') or event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.exec'):\n"
            "        raise RuntimeError('forbidden offline event: ' + event)\n"
            "sys.addaudithook(forbid)\n"
            "script = sys.argv.pop(1)\n"
            "sys.argv[0] = script\n"
            "runpy.run_path(script, run_name='__main__')\n"
        )
        proc = subprocess.run(
            [sys.executable, "-B", "-c", guarded_runner, str(preflight), "--json"],
            cwd=str(SKILL_DIR),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["skill"], SKILL_NAME)
        self.assertEqual(payload["status"], "ok")
        self.assertFalse(payload["runtime_verified"])
        self.assertFalse(payload["project_checked"])

        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        empty_proj = Path(tempfile.mkdtemp(prefix="wd-preflight-empty-", dir=tmp_base)).resolve()
        ready_proj = Path(tempfile.mkdtemp(prefix="wd-preflight-ready-", dir=tmp_base)).resolve()
        link_parent = Path(tempfile.mkdtemp(prefix="wd-preflight-link-", dir=tmp_base)).resolve()
        try:
            # 1. Project missing DESIGN.md and tokens.
            (empty_proj / "index.html").write_text("<html><body>hi</body></html>\n", encoding="utf-8")
            res_empty = subprocess.run(
                [sys.executable, "-B", str(preflight), "--json", "--project", str(empty_proj)],
                cwd=str(SKILL_DIR),
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            self.assertEqual(res_empty.returncode, 1, res_empty.stdout + res_empty.stderr)
            self.assertNotIn(str(empty_proj), res_empty.stdout)
            empty_data = json.loads(res_empty.stdout)
            self.assertEqual(empty_data["status"], "needs_spec")
            self.assertTrue(empty_data["project_checked"])
            self.assertFalse(empty_data["project_ready"])
            empty_checks = {c["name"]: c["status"] for c in empty_data["checks"]}
            self.assertEqual(empty_checks["project:design_md"], "missing")
            self.assertEqual(empty_checks["project:design_tokens"], "missing")
            self.assertEqual(empty_checks["project:responsive_viewport"], "missing")

            # 2. Project with DESIGN.md, tokens.css, tokens.json, and responsive viewport.
            (ready_proj / "DESIGN.md").write_text(
                "# DESIGN.md\n\nPrimary System: IBM Carbon\nTypography & font scale\n"
                "Color and dark theme contrast 4.5:1\nSpacing 4px grid\n"
                "Breakpoints: mobile 390px, tablet 768px, desktop 1440px\n"
                "Verification audit at 1440x900, 768x1024, 390x844\n",
                encoding="utf-8",
            )
            (ready_proj / "tokens.css").write_text(
                ":root { --font-sans: sans-serif; --color-bg: #fff; --space-4: 16px; "
                "--grid-columns: 16; --radius-md: 4px; --shadow-sm: none; --size-touch-min: 44px; }\n"
                "@media (min-width: 768px) { :root { --grid-columns: 16; } }\n",
                encoding="utf-8",
            )
            (ready_proj / "tokens.json").write_text(
                json.dumps({"color": {"bg": "#fff"}, "space": {"4": "16px"}, "breakpoint": {"tablet": "768px"}}),
                encoding="utf-8",
            )
            (ready_proj / "index.html").write_text(
                '<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head><body></body></html>\n',
                encoding="utf-8",
            )
            res_ready = subprocess.run(
                [sys.executable, "-B", "-c", guarded_runner, str(preflight), "--json", "--project", str(ready_proj)],
                cwd=str(SKILL_DIR),
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            self.assertEqual(res_ready.returncode, 0, res_ready.stdout + res_ready.stderr)
            self.assertNotIn(str(ready_proj), res_ready.stdout)
            ready_data = json.loads(res_ready.stdout)
            self.assertEqual(ready_data["status"], "ok")
            self.assertTrue(ready_data["project_checked"])
            self.assertTrue(ready_data["project_ready"])
            ready_checks = {c["name"]: c["status"] for c in ready_data["checks"]}
            self.assertEqual(ready_checks["project:design_md"], "present")
            self.assertEqual(ready_checks["project:design_tokens"], "present")
            self.assertEqual(ready_checks["project:responsive_viewport"], "present")

            # 3. Symlinked --project must fail closed.
            sym = link_parent / "symlink-proj"
            os.symlink(ready_proj, sym)
            res_sym = subprocess.run(
                [sys.executable, "-B", str(preflight), "--json", "--project", str(sym)],
                cwd=str(SKILL_DIR),
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            self.assertNotEqual(res_sym.returncode, 0)
            self.assertEqual(json.loads(res_sym.stdout)["status"], "error")
        finally:
            shutil.rmtree(empty_proj, ignore_errors=True)
            shutil.rmtree(ready_proj, ignore_errors=True)
            shutil.rmtree(link_parent, ignore_errors=True)

    def test_clean_room_and_security_hygiene(self) -> None:
        for path in SKILL_DIR.rglob("*"):
            if not path.is_file():
                continue
            self.assertNotIn(path.suffix.lower(), DISALLOWED_BINARY_EXTS, f"Disallowed binary asset: {path}")
            if path.suffix.lower() in {".md", ".py", ".sh", ".json", ".toon"}:
                text = path.read_text(encoding="utf-8")
                self.assertIsNone(PIPE_TO_SHELL_RE.search(text), f"Pipe-to-shell found in {path}")
                self.assertIsNone(FORBIDDEN_LOCAL_PATH_RE.search(text), f"Local path leaked in {path}")
                for snippet in SOURCE_POST_VERBATIM_SNIPPETS:
                    self.assertNotIn(snippet, text, f"Verbatim post text found in {path}")

        attribution = (ROOT / "docs/attribution.md").read_text(encoding="utf-8")
        self.assertIn("## Web Design enterprise design-system references (`web-design` refresh)", attribution)
        self.assertIn("https://developer.apple.com/design/human-interface-guidelines/layout", attribution)
        self.assertIn("https://m3.material.io/foundations/layout/canonical-layouts", attribution)
        self.assertIn("https://fluent2.microsoft.design/layout", attribution)
        self.assertIn("https://carbondesignsystem.com/building-blocks/foundations/spacing/overview", attribution)


if __name__ == "__main__":
    unittest.main()
