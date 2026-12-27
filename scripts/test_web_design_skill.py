#!/usr/bin/env python3
"""Offline contract and behavioral tests for the refreshed web-design skill bundle."""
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

VALID_DESIGN_MD = (
    "# DESIGN.md\n\n"
    "Primary System: IBM Carbon\n"
    "Typography & font scale\n"
    "Color and dark theme contrast 4.5:1\n"
    "Spacing 4px grid\n"
    "Breakpoints: mobile 390px, tablet 768px, desktop 1440px\n"
    "Verification audit at 1440x900, 768x1024, 390x844\n"
)
VALID_TOKENS_CSS = (
    ":root { --font-sans: sans-serif; --color-bg: #fff; --space-4: 16px; "
    "--grid-columns: 16; --radius-md: 4px; --shadow-sm: none; --size-touch-min: 44px; }\n"
    "@media (min-width: 768px) { :root { --grid-columns: 16; } }\n"
)


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


def _srgb_to_lin(channel: int) -> float:
    c = channel / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _rel_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * _srgb_to_lin(r) + 0.7152 * _srgb_to_lin(g) + 0.0722 * _srgb_to_lin(b)


def _contrast_ratio(c1: str, c2: str) -> float:
    l1, l2 = sorted((_rel_luminance(c1), _rel_luminance(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def _run_preflight(script: Path, *args: str, guarded: bool = False) -> subprocess.CompletedProcess[str]:
    if guarded:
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
        cmd = [sys.executable, "-B", "-c", runner, str(script), *args]
    else:
        cmd = [sys.executable, "-B", str(script), *args]
    return subprocess.run(
        cmd,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )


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
            "## Closed-Loop Visual Verification",
            "## Instructions",
            "## Cross-routing & route-outs",
            "## Examples",
            "## Best practices",
            "## References",
        ):
            self.assertIn(section, body)

        links = set(LINK_RE.findall(body))
        for expected in (*EXPECTED_REFS, "scripts/preflight.py", "scripts/fetch-upstream-skills.sh"):
            self.assertIn(expected, links)

        resolved_root = SKILL_DIR.resolve()
        for doc in SKILL_DIR.rglob("*.md"):
            for target in LINK_RE.findall(doc.read_text(encoding="utf-8")):
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                resolved = (doc.parent / unquote(parsed.path)).resolve()
                self.assertTrue(resolved.is_relative_to(resolved_root), f"Link escapes bundle: {doc}: {target}")
                self.assertTrue(resolved.is_file(), f"Broken local link: {doc}: {target}")

    def test_skill_toon_contract_and_workflow_steps(self) -> None:
        toon_path = SKILL_DIR / "SKILL.toon"
        self.assertTrue(toon_path.is_file())
        raw = toon_path.read_bytes()
        self.assertLessEqual(len(raw), MAX_TOON_BYTES, f"SKILL.toon exceeds {MAX_TOON_BYTES} bytes: {len(raw)}")
        text = raw.decode("utf-8")
        lines = text.splitlines()
        self.assertTrue(lines)
        self.assertEqual(lines[0], f"N:{SKILL_NAME}")
        self.assertTrue(any(line.startswith("D:") for line in lines[1:]))
        self.assertTrue(any(line.startswith("G:") for line in lines[1:]))
        for token in ("preflight.py", "DESIGN.md", "1440×900", "768×1024", "390×844", "scrollWidth <= clientWidth", "auto-fix"):
            self.assertIn(token, text)
        self.assertNotIn("Follow repository conventions and verify changes", text)
        self.assertIn("route to design-system", text)

    def test_h1_overflow_check_uses_client_width(self) -> None:
        visual_doc = (SKILL_DIR / "references/visual-verification-loop.md").read_text(encoding="utf-8")
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        evals_raw = (SKILL_DIR / "evals/evals.json").read_text(encoding="utf-8")
        for label, content in (
            ("visual-verification-loop.md", visual_doc),
            ("SKILL.md", skill_md),
            ("evals.json", evals_raw),
        ):
            self.assertIn("document.documentElement.clientWidth", content, label)
            self.assertNotIn("scrollWidth <= window.innerWidth", content, label)
            self.assertNotIn("scrollWidth <= innerWidth", content, label)
            self.assertIn("is_mobile", content, label)
        self.assertIn("const overflowX = Math.max(scrollWidth - clientWidth, scrollWidth - targetWidth, 0);", visual_doc)
        self.assertIn("})();", visual_doc)
        self.assertNotIn("})(390);", visual_doc)

    def test_reference_docs_official_urls_and_contrast_tokens(self) -> None:
        enterprise = (SKILL_DIR / "references/enterprise-design-systems.md").read_text(encoding="utf-8")
        for token in (
            "Apple Human Interface Guidelines",
            "Google Material Design 3",
            "Microsoft Fluent 2",
            "IBM Carbon Design System",
            "44 × 44",
            "48 × 48",
            "8px` mini-unit",
            "0, 2, 4, 6, 8, 10, 12, 16, 20, 24, 28, 32, 36, 40, 48, 52, 56",
            "480",
            "640",
            "1024",
            "1366",
            "1920",
            "20px / 26px",
            "@fluentui/tokens",
            "lineHeightBase500",
            "dynamic optical sizes",
            "looser tracking",
            "expanded navigation rail",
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
            "--color-border-control",
            "--color-warning",
            "--color-success",
            "--color-danger",
            "--space-10",
            "--grid-",
            "--radius-",
            "--shadow-",
            "--size-",
            "prefers-color-scheme: dark",
            "4.5:1",
            "nextjs-app-router-default",
            "tokens.json",
        ):
            self.assertIn(token, tokens_doc)

        # Parse embedded tokens.json and verify consistency + DTCG composite shadow objects + WCAG contrast.
        json_block = re.search(r"```json\n(.*?)\n```", tokens_doc, re.S)
        self.assertIsNotNone(json_block)
        tok = json.loads(json_block.group(1))
        self.assertIn("10", tok["space"])
        self.assertIn("2xl", tok["font"]["size"])
        self.assertIn("3xl", tok["font"]["size"])
        for shadow_name, shadow_obj in tok["shadow"].items():
            self.assertEqual(shadow_obj["$type"], "shadow", shadow_name)
            val = shadow_obj["$value"]
            layers = val if isinstance(val, list) else [val]
            for layer in layers:
                self.assertIsInstance(layer, dict, shadow_name)
                self.assertTrue({"color", "offsetX", "offsetY", "blur", "spread"} <= set(layer.keys()))

        for theme in ("light", "dark"):
            pal = {k: v["$value"] for k, v in tok["color"][theme].items()}
            for role in ("borderControl", "accentHover", "danger", "warning", "success", "focus"):
                self.assertIn(role, pal, f"{theme}.{role}")
            for fg in ("text", "textMuted", "accent", "accentHover", "danger", "warning", "success"):
                for bg in ("bg", "surface1", "surface2"):
                    self.assertGreaterEqual(_contrast_ratio(pal[fg], pal[bg]), 4.5, f"{theme} {fg} on {bg}")
            self.assertGreaterEqual(_contrast_ratio(pal["onAccent"], pal["accent"]), 4.5, f"{theme} onAccent/accent")
            for ui in ("borderControl", "focus"):
                for bg in ("bg", "surface1", "surface2"):
                    self.assertGreaterEqual(_contrast_ratio(pal[ui], pal[bg]), 3.0, f"{theme} {ui} on {bg}")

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

    def test_preflight_bundle_and_symlinked_skill_install_m4(self) -> None:
        preflight = SKILL_DIR / "scripts/preflight.py"
        res = _run_preflight(preflight, "--json", guarded=True)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stderr, "")
        payload = json.loads(res.stdout)
        self.assertEqual(payload["skill"], SKILL_NAME)
        self.assertEqual(payload["status"], "ok")
        self.assertFalse(payload["runtime_verified"])
        self.assertFalse(payload["project_checked"])

        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        link_parent = Path(tempfile.mkdtemp(prefix="wd-skill-link-", dir=tmp_base)).resolve()
        ready_proj = Path(tempfile.mkdtemp(prefix="wd-proj-ready-", dir=tmp_base)).resolve()
        try:
            (ready_proj / "DESIGN.md").write_text(VALID_DESIGN_MD, encoding="utf-8")
            (ready_proj / "tokens.css").write_text(VALID_TOKENS_CSS, encoding="utf-8")
            sym_skill = link_parent / "web-design"
            os.symlink(SKILL_DIR, sym_skill)
            res_sym_skill = _run_preflight(sym_skill / "scripts/preflight.py", "--json", "--project", str(ready_proj))
            self.assertEqual(res_sym_skill.returncode, 0, res_sym_skill.stdout + res_sym_skill.stderr)
            self.assertEqual(res_sym_skill.stderr, "")
            self.assertNotIn(str(ready_proj), res_sym_skill.stdout)
            data = json.loads(res_sym_skill.stdout)
            self.assertEqual(data["status"], "ok")
            self.assertTrue(data["project_ready"])
        finally:
            shutil.rmtree(link_parent, ignore_errors=True)
            shutil.rmtree(ready_proj, ignore_errors=True)

    def test_preflight_m1_rejects_empty_binary_and_incomplete_specs(self) -> None:
        preflight = SKILL_DIR / "scripts/preflight.py"
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        proj = Path(tempfile.mkdtemp(prefix="wd-m1-", dir=tmp_base)).resolve()
        try:
            # 0-byte DESIGN.md + single-token tokens.css
            (proj / "DESIGN.md").write_text("", encoding="utf-8")
            (proj / "tokens.css").write_text(":root { --color-x: red; }\n", encoding="utf-8")
            res_empty = _run_preflight(preflight, "--json", "--project", str(proj))
            self.assertEqual(res_empty.returncode, 1, res_empty.stdout + res_empty.stderr)
            self.assertEqual(res_empty.stderr, "")
            data = json.loads(res_empty.stdout)
            self.assertEqual(data["status"], "incomplete_spec")
            self.assertFalse(data["project_ready"])
            checks = {c["name"]: c for c in data["checks"]}
            self.assertEqual(checks["project:design_md"]["status"], "invalid")
            self.assertTrue(checks["project:design_md"]["missing_sections"])
            self.assertEqual(checks["project:design_tokens"]["status"], "incomplete")
            self.assertEqual(set(checks["project:design_tokens"]["missing_categories"]), {"font", "space"})

            # Non-UTF-8 binary DESIGN.md
            (proj / "DESIGN.md").write_bytes(b"\xff\xfe\x00\x81")
            (proj / "tokens.css").write_text(VALID_TOKENS_CSS, encoding="utf-8")
            res_bin = _run_preflight(preflight, "--json", "--project", str(proj))
            self.assertEqual(res_bin.returncode, 1, res_bin.stdout + res_bin.stderr)
            self.assertEqual(res_bin.stderr, "")
            bin_data = json.loads(res_bin.stdout)
            self.assertEqual(bin_data["status"], "incomplete_spec")
            self.assertFalse(bin_data["project_ready"])
            bin_checks = {c["name"]: c for c in bin_data["checks"]}
            self.assertEqual(bin_checks["project:design_md"]["status"], "invalid")

            # Incomplete DESIGN.md (only title)
            (proj / "DESIGN.md").write_text("# My App\n", encoding="utf-8")
            res_inc = _run_preflight(preflight, "--json", "--project", str(proj))
            self.assertEqual(res_inc.returncode, 1, res_inc.stdout + res_inc.stderr)
            inc_checks = {c["name"]: c for c in json.loads(res_inc.stdout)["checks"]}
            self.assertEqual(inc_checks["project:design_md"]["status"], "incomplete")
            self.assertIn("design_system", inc_checks["project:design_md"]["missing_sections"])
        finally:
            shutil.rmtree(proj, ignore_errors=True)

    def test_preflight_m2_nextjs_app_router_layouts(self) -> None:
        preflight = SKILL_DIR / "scripts/preflight.py"
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        for layout_rel in ("app/layout.tsx", "src/app/layout.js"):
            with self.subTest(layout=layout_rel):
                proj = Path(tempfile.mkdtemp(prefix="wd-m2-", dir=tmp_base)).resolve()
                try:
                    (proj / "DESIGN.md").write_text(VALID_DESIGN_MD, encoding="utf-8")
                    (proj / "tokens.css").write_text(VALID_TOKENS_CSS, encoding="utf-8")
                    layout_path = proj / layout_rel
                    layout_path.parent.mkdir(parents=True, exist_ok=True)
                    layout_path.write_text("export default function RootLayout({ children }) { return <html><body>{children}</body></html>; }\n", encoding="utf-8")
                    res = _run_preflight(preflight, "--json", "--project", str(proj))
                    self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                    self.assertEqual(res.stderr, "")
                    data = json.loads(res.stdout)
                    self.assertEqual(data["status"], "ok")
                    self.assertTrue(data["project_ready"])
                    vp = next(c for c in data["checks"] if c["name"] == "project:responsive_viewport")
                    self.assertEqual(vp["status"], "present")
                    self.assertEqual(vp["viewport_mode"], "nextjs-app-router-default")
                finally:
                    shutil.rmtree(proj, ignore_errors=True)

    def test_preflight_n2_tailwind_v4_spacing_tokens(self) -> None:
        preflight = SKILL_DIR / "scripts/preflight.py"
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        cases = (
            ("app/globals.css", "@theme { --font-sans: system-ui, sans-serif; --color-bg: #fff; --spacing-4: 1rem; }\n"),
            ("src/index.css", "@theme { --font-sans: system-ui, sans-serif; --color-bg: #fff; --spacing: 0.25rem; }\n"),
        )
        for css_rel, css_text in cases:
            with self.subTest(css=css_rel):
                proj = Path(tempfile.mkdtemp(prefix="wd-n2-", dir=tmp_base)).resolve()
                try:
                    (proj / "DESIGN.md").write_text(VALID_DESIGN_MD, encoding="utf-8")
                    css_path = proj / css_rel
                    css_path.parent.mkdir(parents=True, exist_ok=True)
                    css_path.write_text(css_text, encoding="utf-8")
                    res = _run_preflight(preflight, "--json", "--project", str(proj))
                    self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                    self.assertEqual(res.stderr, "")
                    data = json.loads(res.stdout)
                    self.assertEqual(data["status"], "ok")
                    self.assertTrue(data["project_ready"])
                    tok = next(c for c in data["checks"] if c["name"] == "project:design_tokens")
                    self.assertEqual(tok["status"], "present")
                    self.assertIn("space", tok["categories_found"])
                finally:
                    shutil.rmtree(proj, ignore_errors=True)

    def test_preflight_m3_deep_json_and_bom_and_malformed(self) -> None:
        preflight = SKILL_DIR / "scripts/preflight.py"
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        proj = Path(tempfile.mkdtemp(prefix="wd-m3-", dir=tmp_base)).resolve()
        try:
            (proj / "DESIGN.md").write_text(VALID_DESIGN_MD, encoding="utf-8")

            # 1. Deeply nested JSON array
            (proj / "tokens.json").write_text("[" * 50000 + "]" * 50000, encoding="utf-8")
            res_arr = _run_preflight(preflight, "--json", "--project", str(proj))
            self.assertEqual(res_arr.returncode, 2, res_arr.stdout + res_arr.stderr)
            self.assertEqual(res_arr.stderr, "")
            self.assertNotIn(str(proj), res_arr.stdout)
            arr_data = json.loads(res_arr.stdout)
            self.assertEqual(arr_data["status"], "error")
            self.assertEqual(arr_data["checks"][-1]["code"], "json_depth_exceeded")

            # 2. Deeply nested JSON object (3,000 nested "theme" objects)
            nested_obj = '{"theme":' * 3000 + '{}' + '}' * 3000
            (proj / "tokens.json").write_text(nested_obj, encoding="utf-8")
            res_obj = _run_preflight(preflight, "--json", "--project", str(proj))
            self.assertEqual(res_obj.returncode, 2, res_obj.stdout + res_obj.stderr)
            self.assertEqual(res_obj.stderr, "")
            self.assertNotIn(str(proj), res_obj.stdout)
            obj_data = json.loads(res_obj.stdout)
            self.assertEqual(obj_data["status"], "error")
            self.assertEqual(obj_data["checks"][-1]["code"], "json_depth_exceeded")

            # 3. UTF-8 BOM valid tokens.json
            bom_payload = json.dumps({"font": {"sans": "sans"}, "color": {"bg": "#fff"}, "space": {"4": "16px"}})
            (proj / "tokens.json").write_bytes(b"\xef\xbb\xbf" + bom_payload.encode("utf-8"))
            res_bom = _run_preflight(preflight, "--json", "--project", str(proj))
            self.assertEqual(res_bom.returncode, 0, res_bom.stdout + res_bom.stderr)
            self.assertEqual(res_bom.stderr, "")
            bom_data = json.loads(res_bom.stdout)
            self.assertEqual(bom_data["status"], "ok")
            self.assertTrue(bom_data["project_ready"])
            bom_tok = next(c for c in bom_data["checks"] if c["name"] == "project:design_tokens")
            self.assertEqual(bom_tok["status"], "present")

            # 4. Malformed tokens.json and non-UTF-8 tokens.css
            (proj / "tokens.json").write_text("{not valid json", encoding="utf-8")
            (proj / "tokens.css").write_bytes(b"\xff\xfe\x00\x80")
            res_bad = _run_preflight(preflight, "--json", "--project", str(proj))
            self.assertEqual(res_bad.returncode, 1, res_bad.stdout + res_bad.stderr)
            self.assertEqual(res_bad.stderr, "")
            bad_data = json.loads(res_bad.stdout)
            self.assertEqual(bad_data["status"], "incomplete_spec")
            bad_tok = next(c for c in bad_data["checks"] if c["name"] == "project:design_tokens")
            self.assertEqual(bad_tok["status"], "invalid")
            self.assertIn("tokens.json", bad_tok["malformed_json_files"])
            self.assertIn("tokens.css", bad_tok["invalid_files"])
        finally:
            shutil.rmtree(proj, ignore_errors=True)

    def test_preflight_symlink_and_sensitive_file_boundaries(self) -> None:
        preflight = SKILL_DIR / "scripts/preflight.py"
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        proj = Path(tempfile.mkdtemp(prefix="wd-sec-", dir=tmp_base)).resolve()
        outside = Path(tempfile.mkdtemp(prefix="wd-outside-", dir=tmp_base)).resolve()
        link_parent = Path(tempfile.mkdtemp(prefix="wd-proj-link-", dir=tmp_base)).resolve()
        canary = "CANARY_SECRET_VALUE_99887766"
        try:
            # 1. Sensitive files only must yield needs_spec and leak nothing.
            for fname in (".env", "credentials.json", "auth-tokens.json", "secret-tokens.json"):
                (proj / fname).write_text(json.dumps({"color": {"bg": canary}}), encoding="utf-8")
            res_sens_only = _run_preflight(preflight, "--json", "--project", str(proj))
            self.assertEqual(res_sens_only.returncode, 1, res_sens_only.stdout + res_sens_only.stderr)
            self.assertEqual(res_sens_only.stderr, "")
            self.assertNotIn(canary, res_sens_only.stdout)
            for fname in (".env", "credentials.json", "auth-tokens.json", "secret-tokens.json"):
                self.assertNotIn(fname, res_sens_only.stdout)
            sens_data = json.loads(res_sens_only.stdout)
            self.assertEqual(sens_data["status"], "needs_spec")
            sens_checks = {c["name"]: c["status"] for c in sens_data["checks"]}
            self.assertEqual(sens_checks["project:design_tokens"], "missing")

            # 2. Valid project alongside sensitive files passes without mentioning sensitive files.
            (proj / "DESIGN.md").write_text(VALID_DESIGN_MD, encoding="utf-8")
            (proj / "tokens.css").write_text(VALID_TOKENS_CSS, encoding="utf-8")
            res_valid = _run_preflight(preflight, "--json", "--project", str(proj))
            self.assertEqual(res_valid.returncode, 0, res_valid.stdout + res_valid.stderr)
            self.assertNotIn(canary, res_valid.stdout)
            for fname in (".env", "credentials.json", "auth-tokens.json", "secret-tokens.json"):
                self.assertNotIn(fname, res_valid.stdout)

            # 3. Symlinked --project fails closed.
            sym_proj = link_parent / "proj-link"
            os.symlink(proj, sym_proj)
            res_sym_proj = _run_preflight(preflight, "--json", "--project", str(sym_proj))
            self.assertEqual(res_sym_proj.returncode, 2)
            self.assertEqual(json.loads(res_sym_proj.stdout)["status"], "error")

            # 4. Symlinked tokens.json inside a real --project fails closed without reading target.
            secret_target = outside / "target.json"
            secret_target.write_text(json.dumps({"secret": canary}), encoding="utf-8")
            os.symlink(secret_target, proj / "tokens.json")
            res_sym_tok = _run_preflight(preflight, "--json", "--project", str(proj))
            self.assertEqual(res_sym_tok.returncode, 2)
            self.assertNotIn(canary, res_sym_tok.stdout + res_sym_tok.stderr)
            self.assertEqual(json.loads(res_sym_tok.stdout)["status"], "error")
        finally:
            shutil.rmtree(proj, ignore_errors=True)
            shutil.rmtree(outside, ignore_errors=True)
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
