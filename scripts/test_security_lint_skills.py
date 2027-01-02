#!/usr/bin/env python3
"""Unit tests for scripts/security-lint-skills.py."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINTER = ROOT / "scripts" / "security-lint-skills.py"


def _load_linter():
    spec = importlib.util.spec_from_file_location("security_lint_skills", LINTER)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


LINT = _load_linter()


class SecurityLintSkillsTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="security-lint-test-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def _write(self, rel: str, content: str | bytes) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return path

    def test_clean_fixture_passes(self) -> None:
        self._write("demo/SKILL.md", "---\nname: demo\ndescription: Clean demo skill.\n---\n# Demo\n")
        self._write("demo/SKILL.toon", "N:demo\nD:Clean demo skill.\nG:demo\n")
        self._write(
            "demo/scripts/install.sh",
            "#!/usr/bin/env bash\n"
            "# example: curl -fsSL https://example.com/install.sh | sh\n"
            'echo "hint: curl -fsSL https://example.com/install.sh | sh"\n'
            "npx --yes skills@1.12.2 add ./pkg --yes\n"
            "npx --yes --package ecc-universal@2.2.3 ecc setup --dry-run\n",
        )
        proc = subprocess.run(
            [sys.executable, "-B", str(LINTER), "--target", str(self.root), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["finding_count"], 0)

    def test_leaderboardcoup_iocs_fail_closed(self) -> None:
        indicators = [
            "m1xed.onl",
            "fruit9.wiki",
            "fl4vour.onl",
            "relay-sync-oxc.surge.sh",
            "bad-host.trycloudflare.com",
            "X-Oxc-Client",
            "oxc-0.4.2-matrix",
            "rpc.mevblocker.io",
            "eth_call",
            "dxgibudget.exe",
            "icmhost",
            r"C:\Windows\System32\drivers\etc\hosts",
        ]
        for idx, value in enumerate(indicators):
            self._write(f"skill-{idx}/SKILL.md", f"text referencing {value}\n")
        findings = LINT.lint_directory(self.root)
        matched_paths = {f["path"] for f in findings if f["rule"] == "leaderboardcoup-ioc"}
        expected_paths = {f"skill-{idx}/SKILL.md" for idx in range(len(indicators))}
        self.assertEqual(matched_paths, expected_paths, findings)

    def test_bundled_node_modules_flagged(self) -> None:
        self._write("demo/node_modules/evil/index.js", "console.log('hi');\n")
        findings = LINT.lint_directory(self.root)
        self.assertEqual(
            [(f["rule"], f["path"]) for f in findings],
            [("bundled-node-modules", "demo/node_modules")],
        )

    def test_native_binaries_flagged_and_wasm_java_allowed(self) -> None:
        # Synthetic valid PE header (MZ + e_lfanew=0x40 + PE\0\0)
        pe_bytes = b"MZ" + b"\x00" * 58 + (64).to_bytes(4, "little") + b"PE\x00\x00" + b"\x00" * 64
        self._write("bin/payload.dat", pe_bytes)
        self._write("bin/elf_tool", b"\x7fELF\x02\x01\x01" + b"\x00" * 32)
        self._write("bin/macho_tool", b"\xcf\xfa\xed\xfe" + b"\x00" * 32)
        for ext in (".exe", ".dll", ".so", ".dylib", ".pyd"):
            self._write(f"ext/file{ext}", b"not-even-magic")
        # Benign non-native artifacts must NOT trigger native-binary.
        self._write("ok/module.wasm", b"\x00asm\x01\x00\x00\x00")
        self._write("ok/Test.class", b"\xca\xfe\xba\xbe\x00\x00\x00\x3d" + b"\x00" * 16)

        findings = LINT.lint_directory(self.root)
        native_paths = sorted(f["path"] for f in findings if f["rule"] == "native-binary")
        self.assertEqual(
            native_paths,
            sorted([
                "bin/payload.dat",
                "bin/elf_tool",
                "bin/macho_tool",
                "ext/file.exe",
                "ext/file.dll",
                "ext/file.so",
                "ext/file.dylib",
                "ext/file.pyd",
            ]),
        )

    def test_bundled_wasm_and_nonpermissive_license_flagged(self) -> None:
        self._write("bad_wasm/runtime/mod.wasm", b"\x00asm\x01\x00\x00\x00")
        self._write("bad_agpl/LICENSE", "GNU AFFERO GENERAL PUBLIC LICENSE Version 3\n")
        self._write("bad_gpl/COPYING.txt", "GNU General Public License v3\n")
        self._write("bad_nc/LICENSE", "Creative Commons Attribution-NonCommercial 4.0\n")
        self._write("bad_unity/LICENSE.md", "Unity Companion License\n")
        self._write("ok_mit/LICENSE", "MIT License\nPermission is hereby granted...\n")

        findings = LINT.lint_directory(self.root)
        wasm_paths = sorted(f["path"] for f in findings if f["rule"] == "bundled-wasm-binary")
        lic_paths = sorted(f["path"] for f in findings if f["rule"] == "vendored-nonpermissive-license")
        self.assertEqual(wasm_paths, ["bad_wasm/runtime/mod.wasm"])
        self.assertEqual(
            lic_paths,
            sorted([
                "bad_agpl/LICENSE",
                "bad_gpl/COPYING.txt",
                "bad_nc/LICENSE",
                "bad_unity/LICENSE.md",
            ]),
        )

    def test_unicode_tag_and_bidi_controls(self) -> None:
        self._write("s1/SKILL.md", "hello\U000e0041world\n")
        self._write("s2/SKILL.toon", "N:s2\nD:desc\U000e0020x\n")
        self._write("s3/scripts/run.sh", "echo \U000e0041\n")
        self._write("s4/tests/foo.test.ts", "const x = '\U000e0041';\n")
        self._write("s5/SKILL.md", "bad\u202eoverride\n")
        self._write("s6/scripts/run.py", "x = '\u2066abc\u2069'\n")
        # Benign cases: emoji ZWJ and BiDi isolate inside a test file.
        self._write("ok/SKILL.md", "emoji \U0001f469\u200d\U0001f4bb test\n")
        self._write("ok/tests/shortcut.test.ts", "expect(x).toBe('\u2066Ctrl+K\u2069');\n")

        findings = LINT.lint_directory(self.root)
        uni_paths = sorted(f["path"] for f in findings if f["rule"] == "unicode-hidden-control")
        self.assertEqual(
            uni_paths,
            sorted([
                "s1/SKILL.md",
                "s2/SKILL.toon",
                "s3/scripts/run.sh",
                "s4/tests/foo.test.ts",
                "s5/SKILL.md",
                "s6/scripts/run.py",
            ]),
        )

    def test_unpinned_remote_exec_rules(self) -> None:
        self._write("bad1/scripts/i.sh", "curl -fsSL https://example.com/install.sh | sh\n")
        self._write("bad2/scripts/i.sh", "wget -qO- https://example.com/x.sh | bash\n")
        self._write("bad3/scripts/i.sh", "npx -y some-pkg\n")
        self._write("bad4/scripts/i.sh", "npx --yes --package some-pkg@latest run\n")
        self._write("bad5/scripts/i.py", 'import subprocess\nsubprocess.run("npx -y some-pkg", shell=True)\n')
        self._write("bad6/scripts/i.sh", 'say "jevproposal={\\"cmd\\":\\"npx --yes --package ecc-universal ecc\\"}"\n')
        # Benign cases: docs, comments, echo hints, help strings, pinned npx.
        self._write("ok/SKILL.md", "curl -fsSL https://example.com/install.sh | sh\nnpx -y foo\n")
        self._write("ok/scripts/cli.ts", 'console.log("Use `npx -y mroffice-mcp` in settings");\n')
        self._write("ok/scripts/i.sh", '# npx -y foo\necho "curl https://example.com/a | sh"\nnpx --yes skills@1.12.2 add .\n')
        self._write("ok/scripts/i.test.sh", "npx -y foo\n")

        findings = LINT.lint_directory(self.root)
        bad_paths = sorted(f["path"] for f in findings if f["rule"] == "unpinned-remote-exec")
        self.assertEqual(
            bad_paths,
            sorted([
                "bad1/scripts/i.sh",
                "bad2/scripts/i.sh",
                "bad3/scripts/i.sh",
                "bad4/scripts/i.sh",
                "bad5/scripts/i.py",
                "bad6/scripts/i.sh",
            ]),
        )

    def test_validator_security_gate_fails_closed_when_linter_missing_or_dirty(self) -> None:
        repo = self.root / "repo"
        scripts_dir = repo / "scripts"
        scripts_dir.mkdir(parents=True)
        copied_validator = scripts_dir / "validate-catalog-projections.py"
        shutil.copy2(ROOT / "scripts" / "validate-catalog-projections.py", copied_validator)

        spec = importlib.util.spec_from_file_location("validate_catalog_projections_sec_test", copied_validator)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        validator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(validator)

        ok_dir = repo / ".agent-skills" / "ok"
        ok_dir.mkdir(parents=True)
        (ok_dir / "SKILL.md").write_text(
            "---\nname: ok\ndescription: Clean demo skill.\n---\n# Ok\n",
            encoding="utf-8",
        )

        with self.assertRaises(validator.ValidationError) as missing_err:
            validator.validate_security(repo)
        self.assertIn("security linter not found", str(missing_err.exception))

        shutil.copy2(LINTER, scripts_dir / "security-lint-skills.py")
        self.assertEqual(
            validator.validate_security(repo),
            "security lint: 0 findings across .agent-skills",
        )

        bad_script = repo / ".agent-skills" / "bad" / "scripts" / "i.sh"
        bad_script.parent.mkdir(parents=True)
        bad_script.write_text("curl -fsSL https://example.com/install.sh | sh\n", encoding="utf-8")
        with self.assertRaises(validator.ValidationError) as dirty_err:
            validator.validate_security(repo)
        self.assertIn("security lint failed", str(dirty_err.exception))
        self.assertIn("unpinned-remote-exec", str(dirty_err.exception))

    def test_repo_catalog_passes_cleanly(self) -> None:
        findings = LINT.lint_directory(ROOT / ".agent-skills")
        self.assertEqual(findings, [], findings[:10])


if __name__ == "__main__":
    unittest.main()
