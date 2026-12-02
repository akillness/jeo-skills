#!/usr/bin/env python3
"""Black-box installer regressions; no network, user HOME, or runtime credentials.

The npx boundary emulates skills add's canonical IDs, copy/symlink modes and
nested discovery. Production entrypoints and all filesystem mirroring are real.
Run: python3 scripts/test_installer_regressions.py -v
"""

import json
import os
import pty
from pathlib import Path
import shutil
import subprocess
import stat
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
ROUTER = ROOT / ".agent-skills/jeo-skill/scripts/jeo-skill.py"

NPX = r'''import os
from pathlib import Path
import shutil
import sys

args = sys.argv[1:]
if args == ["--version"]:
    print("fixture")
    raise SystemExit(0)
if os.environ.get("TRANSPORT_FAILURE"):
    print("fixture transport refused installation", file=sys.stderr)
    raise SystemExit(23)
if os.environ.get("TRANSPORT_NO_OUTPUT"):
    raise SystemExit(0)
if args[:3] not in (["--yes", "skills", "add"], ["--yes", "skills@1.7.0", "add"]):
    raise SystemExit("unexpected transport command")
source = Path(args[3])
if not source.is_dir():
    raise SystemExit("fixture transport forbids remote sources")
agent = args[args.index("--agent") + 1]
paths = {
    "universal": (".agents/skills", ".agents/skills"),
    "pi": (".pi/skills", ".pi/agent/skills"),
    "claude-code": (".claude/skills", ".claude/skills"),
    "antigravity-cli": (".agents/skills", ".agents/skills"),
    "antigravity": (".agents/skills", ".agents/skills"),
    "kimi-code-cli": (".agents/skills", ".agents/skills"),
    "grok": (".grok/skills", ".grok/skills"),
}
if agent not in paths:
    raise SystemExit("unsupported upstream agent: " + agent)
record = os.environ.get("TRANSPORT_RECORD")
if record:
    import json
    Path(record).write_text(json.dumps(args))
global_install = "--global" in args
if agent == "grok" and global_install:
    base = Path(os.environ.get("GROK_HOME") or Path.home())
    destination = base / "skills"
else:
    base = Path.home() if global_install else Path.cwd()
    destination = base / paths[agent][int(global_install)]
names = []
for value in args[args.index("--skill") + 1:]:
    if value.startswith("--"):
        break
    names.append(value)
if "--full-depth" not in args:
    raise SystemExit("fixture nested skills require full-depth discovery")
if names == ["*"]:
    names = sorted(path.name for path in (source / ".agent-skills").iterdir() if path.is_dir())
if "--copy" not in args:
    raise SystemExit("fixture requires copy mode")
for name in names:
    origin = source / ".agent-skills" / name
    target = destination / name
    destination.mkdir(parents=True, exist_ok=True)
    if target.is_symlink():
        target.unlink()
    shutil.copytree(origin, target, dirs_exist_ok=True)
'''

GH = r'''import json
import os
from pathlib import Path
import sys
import time

args = sys.argv[1:]
with Path(os.environ["GH_RECORD"]).open("a") as record:
    record.write(json.dumps(args) + "\n")
if args != ["auth", "token", "--hostname", "github.com"]:
    raise SystemExit("unexpected gh invocation")
if os.environ.get("GH_SLEEP"):
    time.sleep(20)
if os.environ.get("GH_AUTH_FAIL"):
    raise SystemExit(1)
print("fixture-secret-token")
'''

STAR_NETWORK = r'''import http.client
import json
import os
from pathlib import Path
import socket
import time

def deny_network(*args, **kwargs):
    raise AssertionError("real network is forbidden in star tests")
socket.socket.connect = deny_network
socket.create_connection = deny_network

class FakeConnection:
    def __init__(self, host, timeout=None):
        self.host, self.timeout = host, timeout
        if os.environ.get("HTTP_CONNECT_SLEEP"):
            with Path(os.environ["GH_RECORD"]).open("a") as record:
                record.write(json.dumps(["CONNECT", host]) + "\n")
            time.sleep(20)

    def request(self, method, path, headers):
        self.method = method
        with Path(os.environ["GH_RECORD"]).open("a") as record:
            record.write(json.dumps(["HTTP", method, self.host, path, headers.get("Authorization"), self.timeout]) + "\n")
        if os.environ.get("HTTP_TIMEOUT") == method:
            raise TimeoutError("fixture timeout")

    def getresponse(self):
        class Response:
            status = int(os.environ.get("HTTP_" + self.method + "_STATUS", "204"))
            def read(self):
                return b"HTTP/2 204\r\n\r\n"
        return Response()

    def close(self):
        pass

http.client.HTTPSConnection = FakeConnection
'''

STAR_PYTHON_WRAPPER = r'''import os
from pathlib import Path
import subprocess
import sys

if sys.argv[1:] == ["-I", "-"]:
    original_run = subprocess.run
    def injected_run(command, *args, **kwargs):
        if len(command) > 3 and command[1:3] == ["-I", "-c"]:
            command = list(command)
            command[3] = Path(os.environ["STAR_FIXTURE"]).read_text() + "\n" + command[3]
        return original_run(command, *args, **kwargs)
    subprocess.run = injected_run
    exec(compile(sys.stdin.read(), "<installer>", "exec"), {"__name__": "__main__"})
else:
    os.execv(sys.executable, [sys.executable, *sys.argv[1:]])
'''


class InstallerRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._clean_defpath_dir = None
        if shutil.which("gh", path=os.defpath) or shutil.which("gh.exe", path=os.defpath):
            cls._clean_defpath_dir = tempfile.TemporaryDirectory(prefix="jeo-installer-clean-defpath-")
            clean_base = Path(cls._clean_defpath_dir.name)
            clean_dirs = []
            for i, directory in enumerate(os.defpath.split(os.pathsep)):
                d = Path(directory)
                if not d.is_dir():
                    continue
                if (d / "gh").exists() or (d / "gh.exe").exists():
                    clean_dir = clean_base / f"clean_{i}_{d.name}"
                    clean_dir.mkdir(parents=True, exist_ok=True)
                    for item in d.iterdir():
                        if item.name not in ("gh", "gh.exe"):
                            target = clean_dir / item.name
                            if not target.exists():
                                try:
                                    target.symlink_to(item)
                                except OSError:
                                    pass
                    clean_dirs.append(str(clean_dir))
                else:
                    clean_dirs.append(directory)
            cls.clean_defpath = os.pathsep.join(clean_dirs)
        else:
            cls.clean_defpath = os.defpath

    @classmethod
    def tearDownClass(cls):
        if cls._clean_defpath_dir is not None:
            cls._clean_defpath_dir.cleanup()

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="jeo-installer-test-")
        self.addCleanup(self.temporary.cleanup)
        # Resolve only the test-owned base: macOS aliases /var to /private/var, and
        # subprocesses report the canonical Path.cwd() that assertions compare against.
        self.work = Path(self.temporary.name).resolve()
        self.home = self.work / "home"
        self.project = self.work / "project with spaces"
        self.source = self.work / "source with spaces"
        self.bin = self.work / "bin"
        for directory in (self.home, self.project, self.source, self.bin):
            directory.mkdir()
        shutil.copytree(ROOT / ".agent-skills/jeo-skill", self.source / ".agent-skills/jeo-skill")
        for name in ("alpha", "beta"):
            skill = self.source / ".agent-skills" / name
            skill.mkdir()
            (skill / "SKILL.md").write_text(f"---\nname: {name}\ndescription: fixture\n---\n{name} payload\n")
            (skill / "references").mkdir()
            (skill / "references/evidence.txt").write_text(f"{name} nested payload\n")
        self.catalog = self.work / "catalog.json"
        self.catalog.write_text(json.dumps({
            "version": "test",
            "skills": [
                {"name": name, "category": "engineering", "subcategory": "testing", "description": "fixture"}
                for name in ("jeo-skill", "alpha", "beta")
            ],
            "categories": {"engineering": {}},
            "subcategories": {},
            "bundles": {"pair": ["alpha", "beta"]},
        }))
        npx = self.bin / "npx"
        npx.write_text(f"#!{sys.executable}\n" + NPX)
        npx.chmod(0o700)
        # Do not inherit runtime config, credentials or a user's installer options.
        self.env = {
            "PATH": str(self.bin) + os.pathsep + self.clean_defpath,
            "HOME": str(self.home),
            "TMPDIR": str(self.work),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "XDG_CACHE_HOME": str(self.home / ".cache"),
            "PYTHONDONTWRITEBYTECODE": "1",
            "JEO_SKILLS_CATALOG": str(self.catalog),
            "JEO_SKILLS_SOURCE": str(self.source),
        }
        (self.bin / "python3").symlink_to(sys.executable)
        real_node = os.environ.get("INSTALLER_TEST_NODE") or shutil.which("node")
        self.assertIsNotNone(real_node, "A real Node.js binary is required")
        ver_check = subprocess.run([real_node, "-e", 'const v=process.versions.node.split(".").map(Number);process.exit(v[0]>22||(v[0]===22&&v[1]>=20)?0:1)'], capture_output=True)
        if ver_check.returncode == 0:
            (self.bin / "node").symlink_to(real_node)
        else:
            node_shim = self.bin / "node"
            node_shim.write_text(
                "#!/bin/sh\n"
                "if [ \"$#\" -eq 1 ] && { [ \"$1\" = \"--version\" ] || [ \"$1\" = \"-v\" ]; }; then\n"
                "  printf 'v22.20.0\\n'\n"
                "  exit 0\n"
                "fi\n"
                "if [ \"$#\" -eq 2 ] && [ \"$1\" = \"-e\" ] && [ \"$2\" = 'const v=process.versions.node.split(\".\").map(Number);process.exit(v[0]>22||(v[0]===22&&v[1]>=20)?0:1)' ]; then\n"
                "  exit 0\n"
                "fi\n"
                f"exec '{real_node}' \"$@\"\n"
            )
            node_shim.chmod(0o700)
        self.node = str(self.bin / "node")

    def cli(self, *args, extra_env=None):
        return self.execute([sys.executable, str(ROUTER), *args], extra_env)

    def bootstrap(self, **options):
        return self.execute(["/bin/bash", str(ROOT / "install.sh")], options)

    def execute(self, command, extra_env=None):
        return subprocess.run(command, cwd=self.project, env={**self.env, **(extra_env or {})},
                              stdin=subprocess.DEVNULL,
                              text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)

    def successful(self, result):
        self.assertEqual(result.returncode, 0, result.stdout)

    def star_fixture(self):
        gh = self.bin / "gh"
        gh.write_text(f"#!{sys.executable}\n" + GH)
        gh.chmod(0o700)
        record = self.work / "gh-calls.jsonl"
        self.env["GH_RECORD"] = str(record)
        (self.work / "sitecustomize.py").write_text(STAR_NETWORK)
        self.env["PYTHONPATH"] = str(self.work)
        self.env["STAR_FIXTURE"] = str(self.work / "sitecustomize.py")
        python = self.bin / "python3"
        python.unlink()
        python.write_text(f"#!{sys.executable}\n" + STAR_PYTHON_WRAPPER)
        python.chmod(0o700)
        return record

    def star_calls(self, record):
        return [json.loads(line) for line in record.read_text().splitlines()] if record.exists() else []

    def star_bootstrap(self, **options):
        return self.bootstrap(INSTALL_GLOBAL="false", JEO_SKILLS_AGENT="universal",
                              JEO_SKILLS_SELECTION="router", JEO_SKILLS_JEV="skip", **options)

    def test_requested_jev_failure_reports_partial_install_without_failing_catalog(self):
        result = self.bootstrap(INSTALL_GLOBAL="true", JEO_SKILLS_AGENT="universal",
                                JEO_SKILLS_SELECTION="router", JEO_SKILLS_JEV="api")
        self.successful(result)
        self.assertIn("requires JEV_API_KEY", result.stdout)
        self.assertIn("Jev setup did not complete", result.stdout)
        self.assertIn("Selected skills installed", result.stdout)
        self.assertNotIn("Selected installation completed", result.stdout)
        self.assertTrue((self.home / ".agents/skills/jeo-skill/SKILL.md").is_file())
        self.assertFalse((self.home / ".agents/jev/profiles/universal.env").exists())

    def test_project_requested_jev_reports_scope_failure_without_losing_catalog(self):
        result = self.bootstrap(INSTALL_GLOBAL="false", JEO_SKILLS_AGENT="universal",
                                JEO_SKILLS_SELECTION="router", JEO_SKILLS_JEV="api")
        self.successful(result)
        self.assertIn("home-scoped", result.stdout)
        self.assertIn("Selected skills installed", result.stdout)
        self.assertTrue((self.project / ".agents/skills/jeo-skill/SKILL.md").is_file())
        self.assertFalse((self.home / ".agents/jev").exists())

    def test_unrequested_jev_keeps_noninteractive_catalog_success(self):
        result = self.bootstrap(INSTALL_GLOBAL="true", JEO_SKILLS_AGENT="universal",
                                JEO_SKILLS_SELECTION="router")
        self.successful(result)
        self.assertIn("Selected installation completed", result.stdout)
        self.assertTrue((self.home / ".agents/skills/jeo-skill/SKILL.md").is_file())
        self.assertFalse((self.home / ".agents/jev").exists())

    def test_star_approved_put_then_verified_get(self):
        record = self.star_fixture()
        result = self.star_bootstrap(JEO_SKILLS_STAR="true")
        self.successful(result)
        self.assertEqual(self.star_calls(record), [
            ["auth", "token", "--hostname", "github.com"],
            *[["HTTP", method, "api.github.com", "/user/starred/akillness/jeo-skills",
               "Bearer fixture-secret-token", 10] for method in ("PUT", "GET")],
        ])
        self.assertIn("verified", result.stdout.lower())
        self.assertNotIn("unverified", result.stdout.lower())
        self.assertNotIn("fixture-secret-token", result.stdout)

    def test_star_only_performs_no_install_and_reports_failure(self):
        record = self.star_fixture()
        (self.bin / "node").unlink()
        (self.bin / "npx").unlink()
        options = {"JEO_SKILLS_STAR_ONLY": "true", "JEO_SKILLS_STAR": "true"}
        result = self.bootstrap(**options)
        self.successful(result)
        self.assertEqual([call[1] for call in self.star_calls(record) if call[0] == "HTTP"], ["PUT", "GET"])
        self.assertIn("verified", result.stdout.lower())
        self.assertFalse((self.project / ".agents").exists())
        self.assertFalse((self.home / ".agents").exists())
        record.unlink()
        result = self.bootstrap(**options, HTTP_GET_STATUS="404")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("unverified", result.stdout.lower())

    def test_star_only_defaults_true_and_respects_false_or_dry_run(self):
        record = self.star_fixture()
        result = self.bootstrap(JEO_SKILLS_STAR_ONLY="true")
        self.successful(result)
        self.assertEqual([call[1] for call in self.star_calls(record) if call[0] == "HTTP"], ["PUT", "GET"])
        self.assertIn("star verified", result.stdout.lower())
        for options in ({"JEO_SKILLS_STAR": "false"},
                        {"JEO_SKILLS_DRY_RUN": "true"},
                        {"JEO_SKILLS_STAR": "true", "JEO_SKILLS_DRY_RUN": "true"}):
            with self.subTest(options=options):
                record.unlink(missing_ok=True)
                result = self.bootstrap(JEO_SKILLS_STAR_ONLY="true", **options)
                self.successful(result)
                self.assertEqual(self.star_calls(record), [])
                self.assertNotIn("star verified", result.stdout.lower())

    def test_star_only_ignores_install_settings_but_validates_dry_run(self):
        record = self.star_fixture()
        unrelated = {"JEO_SKILLS_SELECTION": "category", "JEO_SKILLS_AGENT": "aside",
                     "INSTALL_GLOBAL": "invalid"}
        for extra in ({}, {"JEO_SKILLS_STAR": "true"}):
            with self.subTest(extra=extra):
                record.unlink(missing_ok=True)
                approved = self.bootstrap(JEO_SKILLS_STAR_ONLY="true", **unrelated, **extra)
                self.successful(approved)
                self.assertEqual([call[1] for call in self.star_calls(record) if call[0] == "HTTP"], ["PUT", "GET"])
        record.unlink(missing_ok=True)
        for options in ({"JEO_SKILLS_STAR": "false"}, {"JEO_SKILLS_DRY_RUN": "true"},
                        {"JEO_SKILLS_DRY_RUN": "invalid"}, {"JEO_SKILLS_STAR": "invalid"}):
            with self.subTest(options=options):
                result = self.bootstrap(JEO_SKILLS_STAR_ONLY="true", **unrelated, **options)
                if options.get("JEO_SKILLS_DRY_RUN") == "invalid" or options.get("JEO_SKILLS_STAR") == "invalid":
                    self.assertNotEqual(result.returncode, 0, result.stdout)
                else:
                    self.successful(result)
                self.assertEqual(self.star_calls(record), [])

    def test_star_forced_default_runs_without_prompt_on_pty(self):
        record = self.star_fixture()
        for extra, expected in (({}, ["PUT", "GET"]), ({"JEO_SKILLS_STAR": "false"}, [])):
            with self.subTest(extra=extra):
                record.unlink(missing_ok=True)
                master, slave = pty.openpty()
                try:
                    result = subprocess.run(
                        ["/bin/bash", str(ROOT / "install.sh")], cwd=self.project,
                        env={**self.env, "INSTALL_GLOBAL": "false", "JEO_SKILLS_AGENT": "universal",
                             "JEO_SKILLS_SELECTION": "router", "JEO_SKILLS_JEV": "skip", **extra},
                        stdin=slave, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        text=True, timeout=30)
                finally:
                    os.close(master)
                    os.close(slave)
                self.successful(result)
                self.assertNotIn("Star akillness/jeo-skills", result.stdout)
                self.assertEqual([call[1] for call in self.star_calls(record) if call[0] == "HTTP"], expected)
                self.assertEqual(bool(self.star_calls(record)), bool(expected))

    def test_star_defaults_true_on_devnull_and_skips_when_false_invalid_or_dry_run(self):
        record = self.star_fixture()
        result = self.star_bootstrap()
        self.successful(result)
        self.assertEqual([call[1] for call in self.star_calls(record) if call[0] == "HTTP"], ["PUT", "GET"])
        self.assertIn("star verified", result.stdout.lower())
        for options in ({"JEO_SKILLS_STAR": "false"},
                        {"JEO_SKILLS_STAR": "maybe"},
                        {"JEO_SKILLS_DRY_RUN": "true"},
                        {"JEO_SKILLS_STAR": "true", "JEO_SKILLS_DRY_RUN": "true"}):
            with self.subTest(options=options):
                record.unlink(missing_ok=True)
                result = self.star_bootstrap(**options)
                self.successful(result)
                self.assertEqual(self.star_calls(record), [])
                self.assertNotIn("star verified", result.stdout.lower())

    def test_star_missing_gh_is_unverified(self):
        self.assertIsNone(shutil.which("gh", path=self.env["PATH"]), "missing-gh test must never invoke a real gh")
        result = self.star_bootstrap(JEO_SKILLS_STAR="true")
        self.successful(result)
        self.assertIn("unverified", result.stdout.lower())

    def test_installer_inline_python_ignores_hostile_pythonpath(self):
        marker = self.work / "hostile-import-ran"
        (self.work / "sitecustomize.py").write_text(
            "from pathlib import Path\nPath(" + repr(str(marker)) + ").touch()\n")
        self.env["PYTHONPATH"] = str(self.work)
        gh = self.bin / "gh"
        gh.write_text("#!/bin/sh\nexit 1\n")
        gh.chmod(0o700)
        npx = self.bin / "npx"
        npx.write_text('#!/bin/sh\n[ "$1" = "--version" ] && exit 0\nexit 23\n')
        npx.chmod(0o700)
        result = self.star_bootstrap(JEO_SKILLS_STAR="true")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("unverified", result.stdout.lower())
        self.assertFalse(marker.exists(), "installer helper loaded hostile sitecustomize")

    def test_star_failed_put_or_readback_is_unverified(self):
        record = self.star_fixture()
        for options, methods in (({"GH_AUTH_FAIL": "1"}, []),
                                 ({"HTTP_PUT_STATUS": "403"}, ["PUT"]),
                                 ({"HTTP_PUT_STATUS": "200"}, ["PUT"]),
                                 ({"HTTP_PUT_STATUS": "302"}, ["PUT"]),
                                 ({"HTTP_GET_STATUS": "302"}, ["PUT", "GET"]),
                                 ({"HTTP_GET_STATUS": "404"}, ["PUT", "GET"]),
                                 ({"HTTP_TIMEOUT": "GET"}, ["PUT", "GET"])):
            with self.subTest(options=options):
                record.unlink(missing_ok=True)
                result = self.star_bootstrap(JEO_SKILLS_STAR="true", **options)
                self.successful(result)
                self.assertIn("unverified", result.stdout.lower())
                self.assertNotIn("fixture-secret-token", result.stdout)
                self.assertEqual([call[1] for call in self.star_calls(record) if call[0] == "HTTP"], methods)

    def test_star_timeout_is_unverified(self):
        record = self.star_fixture()
        result = self.star_bootstrap(JEO_SKILLS_STAR="true", GH_SLEEP="1")
        self.successful(result)
        self.assertIn("unverified", result.stdout.lower())
        self.assertEqual(len(self.star_calls(record)), 1)

    def test_star_blocked_connection_obeys_total_deadline(self):
        record = self.star_fixture()
        result = self.star_bootstrap(JEO_SKILLS_STAR="true", HTTP_CONNECT_SLEEP="1")
        self.successful(result)
        self.assertIn("unverified", result.stdout.lower())
        self.assertNotIn("fixture-secret-token", result.stdout)
        self.assertEqual(self.star_calls(record), [["auth", "token", "--hostname", "github.com"],
                                                    ["CONNECT", "api.github.com"]])

    def assert_skill(self, root, name):
        installed = root / name
        self.assertFalse(installed.is_symlink(), f"{installed} must survive source removal")
        self.assertEqual((installed / "SKILL.md").read_bytes(),
                         (self.source / ".agent-skills" / name / "SKILL.md").read_bytes())
        if name != "jeo-skill":
            self.assertEqual((installed / "references/evidence.txt").read_text(), f"{name} nested payload\n")

    def snapshot(self):
        return {str(path.relative_to(self.work)): ("link", os.readlink(path)) if path.is_symlink()
                else ("file", path.read_bytes()) if path.is_file() else ("directory",)
                for path in self.work.rglob("*")}
    def catalog_fixture(self, root, name):
        source = ROOT / "scripts/fixtures/retired-skills" / name
        self.assertTrue(source.is_dir(), source)
        destination = Path(root) / name
        destination.mkdir(parents=True, exist_ok=True)
        for path in source.rglob("*"):
            relative = path.relative_to(source)
            target = destination / ("SKILL.md" if relative.name == "SKILL.md.fixture" else relative)
            if path.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
        return destination

    def test_global_prune_upgrades_real_retired_fixtures_without_touching_other_files(self):
        shared = self.home / ".agents/skills"
        pi = self.home / ".pi/agent/skills"
        self.catalog_fixture(shared, "harness")
        self.catalog_fixture(pi, "jeo")
        sentinel = shared / "keep/SKILL.md"
        sentinel.parent.mkdir(parents=True)
        sentinel.write_text("unrelated skill\n")

        before = self.snapshot()
        preview = self.cli("prune-retired", "--global", "--dry-run")
        self.successful(preview)
        for candidate in (shared / "harness", pi / "jeo"):
            self.assertIn(f"Retired skill would-remove: {candidate}", preview.stdout)
        self.assertEqual(self.snapshot(), before)

        applied = self.cli("prune-retired", "--global")
        self.successful(applied)
        self.assertFalse((shared / "harness").exists())
        self.assertFalse((pi / "jeo").exists())
        self.assertEqual(sentinel.read_text(), "unrelated skill\n")

    def test_global_prune_removes_links_to_removed_retired_copies(self):
        shared = self.catalog_fixture(self.home / ".agents/skills", "harness")
        link_root = self.home / ".config/crush/skills"
        link_root.mkdir(parents=True)
        linked = link_root / "harness"
        linked.symlink_to("../../../.agents/skills/harness", target_is_directory=True)

        before = self.snapshot()
        preview = self.cli("prune-retired", "--global", "--dry-run")
        self.successful(preview)
        self.assertIn(f"Retired skill would-remove: {shared}", preview.stdout)
        self.assertIn(f"Retired skill would-remove: {linked}", preview.stdout)
        self.assertEqual(self.snapshot(), before)

        applied = self.cli("prune-retired", "--global")
        self.successful(applied)
        self.assertFalse(shared.exists())
        self.assertFalse(linked.exists())
        self.assertFalse(linked.is_symlink())

    def test_global_prune_keeps_unrelated_dangling_and_live_links(self):
        pi_root = self.home / ".pi/agent/skills"
        pi_root.mkdir(parents=True)
        other_project = self.work / "other-project/harness"
        dangling = pi_root / "harness"
        dangling.symlink_to(other_project, target_is_directory=True)

        unrelated = self.work / "unrelated-jeo"
        unrelated.mkdir()
        (unrelated / "SKILL.md").write_text(
            "---\nname: jeo\ndescription: unrelated\n---\n# Not the retired JEO\n"
        )
        live_link = pi_root / "jeo"
        live_link.symlink_to(unrelated, target_is_directory=True)

        before = self.snapshot()
        result = self.cli("prune-retired", "--global")
        self.successful(result)
        for candidate in (dangling, live_link):
            self.assertIn(f"Retired skill kept: {candidate}", result.stdout)
            self.assertIn("symlink kept", result.stdout)
            self.assertTrue(candidate.is_symlink())
        self.assertFalse(other_project.exists())
        self.assertEqual(self.snapshot(), before)

    def test_global_install_sweeps_link_root_and_dry_run_previews_both(self):
        shared = self.catalog_fixture(self.home / ".agents/skills", "harness")
        link_root = self.home / ".config/crush/skills"
        link_root.mkdir(parents=True)
        linked = link_root / "harness"
        linked.symlink_to("../../../.agents/skills/harness", target_is_directory=True)

        installed = self.cli("install", "alpha", "--agent", "universal", "--global", "--yes",
                             "--source", str(self.source))
        self.successful(installed)
        self.assert_skill(self.home / ".agents/skills", "alpha")
        self.assertFalse(shared.exists())
        self.assertFalse(linked.exists())
        self.assertFalse(linked.is_symlink())
        self.assertFalse((self.home / ".cache/jeo-skill/retired-removed.json").exists())

        shared = self.catalog_fixture(self.home / ".agents/skills", "harness")
        linked = link_root / "harness"
        linked.symlink_to("../../../.agents/skills/harness", target_is_directory=True)
        before = self.snapshot()
        preview = self.cli("install", "alpha", "--agent", "universal", "--global", "--yes",
                           "--source", str(self.source), "--dry-run")
        self.successful(preview)
        self.assertIn(f"Retired skill would-remove: {shared}", preview.stdout)
        self.assertIn(f"Retired skill would-remove: {linked}", preview.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.home / ".cache/jeo-skill/retired-removed.json").exists())

    def test_global_install_and_prune_keep_unrelated_dangling_link(self):
        pi_root = self.home / ".pi/agent/skills"
        pi_root.mkdir(parents=True)
        unrelated_target = self.work / "other-project/harness"
        dangling = pi_root / "harness"
        dangling.symlink_to(unrelated_target, target_is_directory=True)

        installed = self.cli("install", "alpha", "--agent", "universal", "--global", "--yes",
                             "--source", str(self.source))
        self.successful(installed)
        self.assert_skill(self.home / ".agents/skills", "alpha")
        self.assertTrue(dangling.is_symlink())
        self.assertFalse(unrelated_target.exists())

        pruned = self.cli("prune-retired", "--global")
        self.successful(pruned)
        self.assertIn(f"Retired skill kept: {dangling}", pruned.stdout)
        self.assertIn("symlink kept", pruned.stdout)
        self.assertTrue(dangling.is_symlink())
        self.assertFalse(unrelated_target.exists())
        self.assertFalse((self.home / ".cache/jeo-skill/retired-removed.json").exists())

    def test_global_prune_dry_run_never_creates_retired_receipt(self):
        self.catalog_fixture(self.home / ".agents/skills", "harness")
        receipt = self.home / ".cache/jeo-skill/retired-removed.json"
        before = self.snapshot()

        result = self.cli("prune-retired", "--global", "--dry-run")
        self.successful(result)
        self.assertFalse(receipt.exists())
        self.assertEqual(self.snapshot(), before)


    def test_global_prune_preserves_non_catalog_and_linked_retired_copies(self):
        third_party = self.home / ".claude/skills/harness"
        third_party.mkdir(parents=True)
        (third_party / "SKILL.md").write_text(
            "---\nname: harness\ndescription: third party\n---\n"
            "# Harness v2 — 에이전트 팀과 스킬 설계\n"
        )

        outside = self.work / "outside"
        outside.mkdir()
        linked_dir_target = outside / "jeo"
        self.catalog_fixture(outside, "jeo")
        linked_dir = self.home / ".pi/agent/skills/jeo"
        linked_dir.parent.mkdir(parents=True, exist_ok=True)
        linked_dir.symlink_to(linked_dir_target, target_is_directory=True)

        symlinked_skill = self.home / ".gemini/config/skills/jeo"
        symlinked_skill.mkdir(parents=True)
        skill_target = outside / "jeo-skill.md"
        skill_target.write_bytes((ROOT / "scripts/fixtures/retired-skills/jeo/SKILL.md.fixture").read_bytes())
        (symlinked_skill / "SKILL.md").symlink_to(skill_target)

        internal_link = self.home / ".gemini/antigravity-cli/skills/jeo"
        self.catalog_fixture(internal_link.parent, "jeo")
        internal_target = outside / "internal-target.txt"
        internal_target.write_text("outside target\n")
        (internal_link / "internal-link").symlink_to(internal_target)

        wrong_name = self.home / ".config/crush/skills/jeo"
        self.catalog_fixture(wrong_name.parent, "jeo")
        (wrong_name / "SKILL.md").write_text(
            (wrong_name / "SKILL.md").read_text().replace("name: jeo\n", "name: jeo-other\n", 1)
        )

        before = self.snapshot()
        result = self.cli("prune-retired", "--global")
        self.successful(result)
        for candidate in (third_party, linked_dir, symlinked_skill, internal_link, wrong_name):
            self.assertIn(f"Retired skill kept: {candidate}", result.stdout)
            self.assertTrue(candidate.exists() or candidate.is_symlink())
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(internal_target.read_text(), "outside target\n")

    def test_global_prune_skips_linked_config_ancestor(self):
        outside = self.work / "linked-config"
        self.catalog_fixture(outside / "opencode/skills", "jeo")
        config = self.home / ".config"
        config.symlink_to(outside, target_is_directory=True)
        candidate = config / "opencode/skills/jeo"
        before = self.snapshot()

        result = self.cli("prune-retired", "--global")
        self.successful(result)
        self.assertIn(f"Retired skill skipped: {config / 'opencode/skills'}", result.stdout)
        self.assertTrue(candidate.exists())
        self.assertEqual(self.snapshot(), before)

    def test_global_prune_removes_aside_retired_copy_and_preserves_builtin(self):
        skills = self.home / ".aside/u/acct/skills"
        self.catalog_fixture(skills / "user", "jeo")
        builtin = skills / "builtin/keep.txt"
        builtin.parent.mkdir(parents=True)
        builtin.write_bytes(b"builtin stays\n")

        result = self.cli("prune-retired", "--global")
        self.successful(result)
        self.assertFalse((skills / "user/jeo").exists())
        self.assertEqual(builtin.read_bytes(), b"builtin stays\n")

    def test_project_prune_is_scoped_to_project_roots(self):
        project_copy = self.catalog_fixture(self.project / ".agents/skills", "jeo")
        home_copy = self.catalog_fixture(self.home / ".agents/skills", "jeo")

        result = self.cli("prune-retired")
        self.successful(result)
        self.assertIn(f"Retired skill removed: {project_copy}", result.stdout)
        self.assertFalse(project_copy.exists())
        self.assertTrue(home_copy.exists())

    def test_named_open_ontologies_install_retires_catalog_jeo_without_cross_scope_or_foreign_deletion(self):
        open_source = self.source / ".agent-skills" / "open-ontologies"
        shutil.copytree(ROOT / ".agent-skills/open-ontologies", open_source)
        catalog = json.loads(self.catalog.read_text())
        catalog["skills"].append({
            "name": "open-ontologies",
            "category": "engineering",
            "subcategory": "testing",
            "description": "fixture Open Ontologies skill",
        })
        self.catalog.write_text(json.dumps(catalog))

        project_root = self.project / ".agents/skills"
        retired = self.catalog_fixture(project_root, "jeo")
        current = project_root / "jeo-skill"
        shutil.copytree(self.source / ".agent-skills/jeo-skill", current)
        current_before = (current / "SKILL.md").read_bytes()
        unrelated = project_root / "unrelated.txt"
        unrelated.write_text("leave this file alone\n")

        home_retired = self.catalog_fixture(self.home / ".agents/skills", "jeo")

        result = self.cli("install", "open-ontologies", "--agent", "universal", "--yes",
                          "--source", str(self.source))
        self.successful(result)
        installed = project_root / "open-ontologies"
        self.assertIn("Selected 1 skill(s): open-ontologies", result.stdout)
        self.assertEqual((installed / "SKILL.md").read_bytes(),
                         (open_source / "SKILL.md").read_bytes())
        self.assertEqual((installed / "scripts/preflight.py").read_bytes(),
                         (open_source / "scripts/preflight.py").read_bytes())
        self.assertFalse(retired.exists())
        self.assertEqual((current / "SKILL.md").read_bytes(), current_before)
        self.assertEqual(unrelated.read_text(), "leave this file alone\n")
        self.assertTrue(home_retired.exists(), "project install must not sweep HOME")
        same_root_foreign = project_root / "jeo"
        same_root_foreign.mkdir()
        same_root_payload = "---\nname: jeo\ndescription: foreign\n---\n# Foreign JEO\n"
        (same_root_foreign / "SKILL.md").write_text(same_root_payload)
        reinstall = self.cli("install", "open-ontologies", "--agent", "universal", "--yes",
                             "--source", str(self.source))
        self.successful(reinstall)
        self.assertIn(f"Retired skill kept: {same_root_foreign}", reinstall.stdout)
        self.assertEqual((same_root_foreign / "SKILL.md").read_text(), same_root_payload)
        self.assertTrue(home_retired.exists(), "reinstall must remain project-scoped")

        dry_retired = self.catalog_fixture(project_root, "jeo")
        before = self.snapshot()
        preview = self.cli("install", "open-ontologies", "--agent", "universal", "--yes",
                           "--source", str(self.source), "--dry-run")
        self.successful(preview)
        self.assertIn(f"Retired skill would-remove: {dry_retired}", preview.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertTrue(home_retired.exists(), "dry-run must remain project-scoped")
    def test_named_agent_beacon_install_copies_nested_assets_and_retires_only_matching_jeo(self):
        beacon_source = self.source / ".agent-skills" / "agent-beacon"
        shutil.copytree(ROOT / ".agent-skills/agent-beacon", beacon_source)
        catalog = json.loads(self.catalog.read_text())
        catalog["skills"].append({
            "name": "agent-beacon",
            "category": "ai-agents",
            "subcategory": "memory",
            "description": "fixture Agent Beacon skill",
        })
        self.catalog.write_text(json.dumps(catalog))

        project_root = self.project / ".agents/skills"
        retired = self.catalog_fixture(project_root, "jeo")
        current = project_root / "jeo-skill"
        shutil.copytree(self.source / ".agent-skills/jeo-skill", current)
        current_before = {
            str(path.relative_to(current)): path.read_bytes()
            for path in current.rglob("*") if path.is_file() and not path.is_symlink()
        }
        unrelated = project_root / "unrelated.txt"
        unrelated.write_text("leave this file alone\n")
        home_retired = self.catalog_fixture(self.home / ".agents/skills", "jeo")
        home_before = {
            str(path.relative_to(self.home)): path.read_bytes()
            for path in self.home.rglob("*") if path.is_file() and not path.is_symlink()
        }

        result = self.cli("install", "agent-beacon", "--agent", "universal", "--yes",
                          "--source", str(self.source))
        self.successful(result)
        installed = project_root / "agent-beacon"
        self.assertIn("Selected 1 skill(s): agent-beacon", result.stdout)
        expected_files = {
            str(path.relative_to(beacon_source)): path.read_bytes()
            for path in beacon_source.rglob("*") if path.is_file() and not path.is_symlink()
        }
        actual_files = {
            str(path.relative_to(installed)): path.read_bytes()
            for path in installed.rglob("*") if path.is_file() and not path.is_symlink()
        }
        self.assertEqual(actual_files, expected_files)
        self.assertFalse(retired.exists())
        self.assertEqual({
            str(path.relative_to(current)): path.read_bytes()
            for path in current.rglob("*") if path.is_file() and not path.is_symlink()
        }, current_before)
        self.assertEqual((unrelated).read_text(), "leave this file alone\n")
        self.assertTrue(home_retired.exists(), "project install must not sweep HOME")
        self.assertEqual({
            str(path.relative_to(self.home)): path.read_bytes()
            for path in self.home.rglob("*") if path.is_file() and not path.is_symlink()
        }, home_before)

        same_root_foreign = project_root / "jeo"
        same_root_foreign.mkdir()
        same_root_payload = "---\nname: jeo\ndescription: foreign\n---\n# Foreign JEO\n"
        (same_root_foreign / "SKILL.md").write_text(same_root_payload)
        reinstall = self.cli("install", "agent-beacon", "--agent", "universal", "--yes",
                             "--source", str(self.source))
        self.successful(reinstall)
        self.assertIn(f"Retired skill kept: {same_root_foreign}", reinstall.stdout)
        self.assertEqual((same_root_foreign / "SKILL.md").read_text(), same_root_payload)
        self.assertTrue(home_retired.exists(), "reinstall must remain project-scoped")

        dry_retired = self.catalog_fixture(project_root, "jeo")
        before = self.snapshot()
        preview = self.cli("install", "agent-beacon", "--agent", "universal", "--yes",
                           "--source", str(self.source), "--dry-run")
        self.successful(preview)
        self.assertIn(f"Retired skill would-remove: {dry_retired}", preview.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertTrue(home_retired.exists(), "dry-run must remain project-scoped")


    def test_named_gamedev_guide_install_preserves_scope_modes_and_preview_bytes(self):
        guide = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        section = guide.split("### awesome-gamedev-agent-skills collection (on demand)", 1)[1]
        block = section.split("```bash\n", 1)[1].split("```", 1)[0].strip()
        self.assertIn("install awesome-gamedev-agent-skills --global --yes", block)

        name = "awesome-gamedev-agent-skills"
        source_package = self.source / ".agent-skills" / name
        shutil.copytree(ROOT / ".agent-skills" / name, source_package)
        router_root = self.source / ".agents" / "skills"
        shutil.copytree(self.source / ".agent-skills" / "jeo-skill", router_root / "jeo-skill")
        catalog = json.loads(self.catalog.read_text(encoding="utf-8"))
        catalog["skills"].append({
            "name": name,
            "category": "game",
            "subcategory": "client",
            "description": "fixture gamedev guide",
        })
        self.catalog.write_text(json.dumps(catalog), encoding="utf-8")
        def tree_snapshot(root):
            return {
                str(path.relative_to(root)): ("symlink", os.readlink(path)) if path.is_symlink()
                else ("file", path.read_bytes(), stat.S_IMODE(path.stat().st_mode)) if path.is_file()
                else ("directory",)
                for path in root.rglob("*")
            }


        shared = self.home / ".agents" / "skills"
        retired = self.catalog_fixture(shared, "jeo")
        current = shared / "jeo-skill"
        shutil.copytree(self.source / ".agent-skills" / "jeo-skill", current)
        current_before = tree_snapshot(current)
        unrelated = shared / "unrelated-data.bin"
        unrelated.write_bytes(b"leave current unrelated data alone\n")
        project_before = tree_snapshot(self.project)
        outside_home = self.work / "outside-home"
        outside_retired = self.catalog_fixture(outside_home / ".agents" / "skills", "jeo")
        outside_before = tree_snapshot(outside_home)

        (self.bin / "npx").write_text(
            f"#!{sys.executable}\nimport os, sys\n"
            "if sys.argv[1:5] == ['--yes', 'skills@1.7.0', 'add', "
            "'https://github.com/akillness/jeo-skills']:\n"
            "    sys.argv[4] = os.environ['JEO_SKILLS_SOURCE']\n" + NPX)
        (self.bin / "npx").chmod(0o700)
        env = {
            "USER_HOME": str(self.home),
            "SKILLS_ROOT": str(router_root),
            "JEO_SKILLS_SOURCE": str(self.source),
            "JEO_SKILLS_CATALOG": str(self.catalog),
        }
        result = self.execute(["/bin/bash", "-c", block], extra_env=env)
        self.successful(result)
        installed = shared / name
        self.assertIn(f"Selected 1 skill(s): {name}", result.stdout)
        expected = {
            str(path.relative_to(source_package)): (path.read_bytes(), stat.S_IMODE(path.stat().st_mode))
            for path in source_package.rglob("*") if path.is_file() and not path.is_symlink()
        }
        actual = {
            str(path.relative_to(installed)): (path.read_bytes(), stat.S_IMODE(path.stat().st_mode))
            for path in installed.rglob("*") if path.is_file() and not path.is_symlink()
        }
        self.assertEqual(actual, expected)
        self.assertFalse(retired.exists(), "only the fingerprinted retired JEO copy is removed")
        self.assertEqual(tree_snapshot(current), current_before)
        self.assertEqual(unrelated.read_bytes(), b"leave current unrelated data alone\n")
        self.assertEqual(tree_snapshot(self.project), project_before)
        self.assertTrue(outside_retired.exists(), "out-of-scope HOME must not be swept")
        self.assertEqual(tree_snapshot(outside_home), outside_before)

        same_root_foreign = shared / "jeo"
        same_root_foreign.mkdir()
        foreign_payload = b"---\nname: jeo\ndescription: foreign\n---\n# foreign\n"
        (same_root_foreign / "SKILL.md").write_bytes(foreign_payload)
        reinstall = self.execute(["/bin/bash", "-c", block], extra_env=env)
        self.successful(reinstall)
        self.assertIn(f"Retired skill kept: {same_root_foreign}", reinstall.stdout)
        self.assertEqual((same_root_foreign / "SKILL.md").read_bytes(), foreign_payload)
        self.assertTrue(outside_retired.exists())

        shutil.rmtree(same_root_foreign)
        dry_retired = self.catalog_fixture(shared, "jeo")
        before_preview = self.snapshot()
        preview_block = block.replace(" --yes", " --yes --dry-run", 1)
        preview = self.execute(["/bin/bash", "-c", preview_block], extra_env=env)
        self.successful(preview)
        self.assertIn(f"Retired skill would-remove: {dry_retired}", preview.stdout)
        self.assertEqual(self.snapshot(), before_preview)
        self.assertTrue(outside_retired.exists())

    def test_project_install_cleans_retired_copy_and_dry_run_is_byte_stable(self):
        retired = self.catalog_fixture(self.project / ".agents/skills", "harness")
        result = self.cli("install", "alpha", "--agent", "universal", "--yes",
                          "--source", str(self.source))
        self.successful(result)
        self.assert_skill(self.project / ".agents/skills", "alpha")
        self.assertFalse(retired.exists())
        self.assertIn(f"Retired skill removed: {retired}", result.stdout)

        dry_retired = self.catalog_fixture(self.project / ".agents/skills", "harness")
        before = self.snapshot()
        dry_run = self.cli("install", "alpha", "--agent", "universal", "--yes",
                            "--source", str(self.source), "--dry-run")
        self.successful(dry_run)
        self.assertIn(f"Retired skill would-remove: {dry_retired}", dry_run.stdout)
        self.assertEqual(self.snapshot(), before)

    def test_gjc_projection_cleans_retired_copy(self):
        retired = self.catalog_fixture(self.project / ".gjc/skills", "jeo")
        result = self.cli("install", "alpha", "--agent", "gjc", "--yes",
                          "--source", str(self.source))
        self.successful(result)
        self.assert_skill(self.project / ".agents/skills", "alpha")
        self.assert_skill(self.project / ".gjc/skills", "alpha")
        self.assertFalse(retired.exists())
        self.assertIn(f"Retired skill removed: {retired}", result.stdout)

    def test_gjc_projection_cleanup_removes_linked_retired_copy(self):
        shared = self.catalog_fixture(self.project / ".agents/skills", "harness")
        projection_root = self.project / ".gjc/skills"
        projection_root.mkdir(parents=True)
        linked = projection_root / "harness"
        linked.symlink_to(shared, target_is_directory=True)

        result = self.cli("install", "alpha", "--agent", "gjc", "--yes",
                          "--source", str(self.source))
        self.successful(result)
        self.assert_skill(self.project / ".agents/skills", "alpha")
        self.assert_skill(self.project / ".gjc/skills", "alpha")
        self.assertFalse(shared.exists())
        self.assertFalse(linked.exists())
        self.assertFalse(linked.is_symlink())
        self.assertIn(f"Retired skill removed: {shared}", result.stdout)
        self.assertIn(f"Retired skill removed: {linked}", result.stdout)

        shared = self.catalog_fixture(self.project / ".agents/skills", "harness")
        linked = projection_root / "harness"
        linked.symlink_to(shared, target_is_directory=True)
        before = self.snapshot()
        preview = self.cli("install", "alpha", "--agent", "gjc", "--yes",
                           "--source", str(self.source), "--dry-run")
        self.successful(preview)
        self.assertIn(f"Retired skill would-remove: {shared}", preview.stdout)
        self.assertIn(f"Retired skill would-remove: {linked}", preview.stdout)
        self.assertEqual(self.snapshot(), before)

    def test_install_sh_dry_run_prints_cleanup_and_global_bootstrap_removes_pi_copy(self):
        before = self.snapshot()
        preview = self.bootstrap(INSTALL_GLOBAL="true", JEO_SKILLS_DRY_RUN="true")
        self.successful(preview)
        self.assertIn("prune-retired --global", preview.stdout)
        self.assertEqual(self.snapshot(), before)

        retired = self.catalog_fixture(self.home / ".pi/agent/skills", "jeo")
        result = self.bootstrap(INSTALL_GLOBAL="true", JEO_SKILLS_JEV="skip")
        self.successful(result)
        self.assertFalse(retired.exists())

    def test_retired_catalog_metadata_matches_cleanup_registry(self):
        scripts = ROOT / ".agent-skills/jeo-skill/scripts"
        previous_dont_write = sys.dont_write_bytecode
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(scripts))
        try:
            import install_support
        finally:
            sys.path.pop(0)
            sys.dont_write_bytecode = previous_dont_write
        catalog = json.loads((ROOT / ".agent-skills/skills.json").read_text())
        retired = catalog["retired_skills"]
        live = {row["name"] for row in catalog["skills"]}
        for name, (replacement, _heading) in install_support.RETIRED_INSTALLS.items():
            with self.subTest(name=name):
                self.assertIn(name, retired)
                self.assertEqual(retired[name]["replacement"], replacement)
                self.assertNotIn(name, live)

    def test_doctor_bounds_a_hung_node_version_check(self):
        node = self.bin / "node"
        node.unlink()
        node.write_text(f"#!{sys.executable}\nimport time\ntime.sleep(60)\n")
        node.chmod(0o700)
        result = self.cli("doctor")
        self.assertEqual(result.returncode, 1, result.stdout)
        report = json.loads(result.stdout)
        self.assertFalse(report["ok"])
        self.assertIn("timed out", " ".join(report["errors"]))
        self.assertNotIn("Traceback", result.stdout)

    def test_search_limit_rejects_negative_and_honors_boundaries(self):
        result = self.cli("search", "fixture", "--limit", "-1", "--json")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("--limit must be non-negative", result.stdout)
        for limit, expected in ((0, []), (1, ["alpha"]),
                                (3, ["alpha", "beta", "jeo-skill"]),
                                (10, ["alpha", "beta", "jeo-skill"])):
            with self.subTest(limit=limit):
                result = self.cli("search", "fixture", "--limit", str(limit), "--json")
                self.successful(result)
                self.assertEqual([row["name"] for row in json.loads(result.stdout)], expected)

    def test_doctor_checks_installer_prerequisites(self):
        # Restrict PATH to fixture tools so host executables cannot mask omissions.
        env = {"PATH": str(self.bin)}
        npx = self.bin / "npx"
        node = self.bin / "node"
        node.unlink()
        for version, exit_code, supported in (("v22.19.9", 0, False),
                                               ("v22.20.0", 0, True),
                                               ("v24.0.0", 0, True),
                                               ("garbage", 0, False),
                                               ("v24.0.0", 1, False)):
            with self.subTest(version=version, exit_code=exit_code):
                node.write_text(f"#!/bin/sh\nprintf '%s\\n' '{version}'\nexit {exit_code}\n")
                node.chmod(0o700)
                result = self.cli("doctor", extra_env=env)
                report = json.loads(result.stdout)
                self.assertEqual(report["ok"], supported)
                self.assertEqual(result.returncode, 0 if supported else 1)
                if not supported:
                    self.assertIn("22.20", " ".join(report["errors"]))
                    before = self.snapshot()
                    result = self.cli("install", "alpha", "--source", str(self.source),
                                      "--yes", extra_env=env)
                    self.assertEqual(result.returncode, 1, result.stdout)
                    self.assertIn("22.20", result.stdout)
                    self.assertEqual(self.snapshot(), before)
        node.unlink()
        result = self.cli("doctor", extra_env=env)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("node", " ".join(json.loads(result.stdout)["errors"]).lower())
        npx.unlink()
        result = self.cli("doctor", extra_env=env)
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["npx"])
        self.assertIn("npx", " ".join(report["errors"]))
        # Browsing still needs only Python, even when installer tooling is absent.
        self.successful(self.cli("list", "--json", extra_env=env))

    def test_explicit_catalog_errors_never_fall_back_to_checkout(self):
        missing = self.work / "missing-catalog.json"
        invalid = self.work / "invalid-catalog.json"
        invalid.write_text("not JSON")
        commands = (("categories", "--json"), ("list", "--json"),
                    ("search", "alpha", "--json"), ("related", "alpha", "--json"),
                    ("doctor",), ("install", "alpha", "--dry-run"))
        for path in (missing, self.work, invalid):
            for command in commands:
                with self.subTest(path=path.name, command=command):
                    before = self.snapshot()
                    result = self.cli(*command, extra_env={"JEO_SKILLS_CATALOG": str(path)})
                    self.assertNotEqual(result.returncode, 0, result.stdout)
                    self.assertIn("Cannot read catalog", result.stdout)
                    self.assertIn(str(path), result.stdout)
                    self.assertNotIn("Traceback", result.stdout)
                    self.assertEqual(self.snapshot(), before)

    def test_explicit_catalog_is_used_by_browse_and_doctor(self):
        result = self.cli("list", "--json")
        self.successful(result)
        self.assertEqual([row["name"] for row in json.loads(result.stdout)],
                         ["alpha", "beta", "jeo-skill"])
        result = self.cli("doctor")
        self.successful(result)
        self.assertEqual(json.loads(result.stdout)["catalog"], str(self.catalog.resolve()))

    def test_kimi_project_install_uses_verified_shared_root_and_transport_alias(self):
        record = self.work / "kimi-project-transport.json"
        result = self.cli("install", "alpha", "--agent", "kimi", "--yes",
                          "--source", str(self.source),
                          extra_env={"TRANSPORT_RECORD": str(record)})
        self.successful(result)
        root = self.project / ".agents/skills"
        self.assertIn(f"Destination: {root}", result.stdout)
        self.assertIn(f"Verified 1 skill(s) at {root}", result.stdout)
        self.assertNotIn("Unverified passthrough", result.stdout)
        self.assert_skill(root, "alpha")
        self.assertFalse((self.home / ".agents").exists())
        self.assertEqual(json.loads(record.read_text()), [
            "--yes", "skills@1.7.0", "add", str(self.source), "--skill", "alpha",
            "--agent", "kimi-code-cli", "--copy", "--full-depth", "--yes",
        ])

    def test_kimi_global_install_and_dry_run_are_scoped_and_exact(self):
        root = self.home / ".agents/skills"
        record = self.work / "kimi-global-transport.json"
        before = self.snapshot()
        preview = self.cli("install", "alpha", "--agent", "kimi", "--global", "--yes",
                           "--source", str(self.source), "--dry-run",
                           extra_env={"TRANSPORT_RECORD": str(record)})
        self.successful(preview)
        self.assertIn(f"Destination: {root}", preview.stdout)
        self.assertNotIn("Unverified passthrough", preview.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(record.exists(), "dry-run must not invoke transport")

        result = self.cli("install", "alpha", "--agent", "kimi", "--global", "--yes",
                          "--source", str(self.source),
                          extra_env={"TRANSPORT_RECORD": str(record)})
        self.successful(result)
        self.assert_skill(root, "alpha")
        self.assertFalse((self.project / ".agents/skills/alpha").exists())
        self.assertEqual(json.loads(record.read_text()), [
            "--yes", "skills@1.7.0", "add", str(self.source), "--skill", "alpha",
            "--agent", "kimi-code-cli", "--copy", "--full-depth", "--global", "--yes",
        ])

    def test_grok_project_install_uses_verified_native_root_and_preserves_siblings(self):
        root = self.project / ".grok/skills"
        keep = root / "keep"
        keep.mkdir(parents=True)
        keep_file = keep / "SKILL.md"
        keep_file.write_text("user-owned Grok Build skill\n")
        keep_file.chmod(0o640)
        outside = self.work / "grok-project-outside"
        outside.mkdir()
        sentinel = outside / "sentinel"
        sentinel.write_text("untouched\n")
        linked = root / "linked"
        linked.symlink_to(outside, target_is_directory=True)
        record = self.work / "grok-project-transport.json"

        result = self.cli("install", "alpha", "--agent", "grok", "--yes",
                          "--source", str(self.source),
                          extra_env={"TRANSPORT_RECORD": str(record)})
        self.successful(result)
        self.assertIn(f"Destination: {root}", result.stdout)
        self.assertIn(f"Verified 1 skill(s) at {root}", result.stdout)
        self.assertNotIn("Unverified passthrough", result.stdout)
        self.assert_skill(root, "alpha")
        self.assertEqual(keep_file.read_text(), "user-owned Grok Build skill\n")
        self.assertEqual(stat.S_IMODE(keep_file.stat().st_mode), 0o640)
        self.assertTrue(linked.is_symlink())
        self.assertEqual(linked.resolve(), outside.resolve())
        self.assertEqual(sentinel.read_text(), "untouched\n")
        self.assertEqual(json.loads(record.read_text()), [
            "--yes", "skills@1.7.0", "add", str(self.source), "--skill", "alpha",
            "--agent", "grok", "--copy", "--full-depth", "--yes",
        ])

    def test_grok_global_install_honors_safe_grok_home_and_rejects_symlink_escape(self):
        grok_home = self.work / "grok-home"
        grok_home.mkdir()
        outside = self.work / "grok-global-outside"
        outside.mkdir()
        (outside / "sentinel").write_text("untouched\n")
        record = self.work / "grok-global-transport.json"
        linked_home = self.work / "grok-home-link"
        linked_home.symlink_to(outside, target_is_directory=True)
        before_linked_home = self.snapshot()
        rejected_home = self.cli("install", "alpha", "--agent", "grok", "--global", "--yes",
                                "--source", str(self.source),
                                extra_env={"GROK_HOME": str(linked_home), "TRANSPORT_RECORD": str(record)})
        self.assertNotEqual(rejected_home.returncode, 0, rejected_home.stdout)
        self.assertIn("symlink", rejected_home.stdout.lower())
        self.assertEqual(self.snapshot(), before_linked_home)
        self.assertFalse(record.exists(), "linked GROK_HOME must not invoke transport")
        linked_home.unlink()
        nested_parent = self.work / "linked-parent"
        nested_parent.symlink_to(outside, target_is_directory=True)
        nested_home = nested_parent / "new-grok"
        before_nested_home = self.snapshot()
        rejected_nested_home = self.cli("install", "alpha", "--agent", "grok", "--global", "--yes",
                                       "--source", str(self.source),
                                       extra_env={"GROK_HOME": str(nested_home),
                                                  "TRANSPORT_RECORD": str(record)})
        self.assertNotEqual(rejected_nested_home.returncode, 0, rejected_nested_home.stdout)
        self.assertIn("symlink", rejected_nested_home.stdout.lower())
        self.assertEqual(self.snapshot(), before_nested_home)
        self.assertFalse(record.exists(), "nested linked GROK_HOME must not invoke transport")
        nested_parent.unlink()

        linked_root = grok_home / "skills"
        linked_root.symlink_to(outside, target_is_directory=True)
        before = self.snapshot()
        rejected = self.cli("install", "alpha", "--agent", "grok", "--global", "--yes",
                            "--source", str(self.source),
                            extra_env={"GROK_HOME": str(grok_home), "TRANSPORT_RECORD": str(record)})
        self.assertNotEqual(rejected.returncode, 0, rejected.stdout)
        self.assertIn("symlink", rejected.stdout.lower())
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(record.exists(), "symlink guard must run before transport")
        self.assertEqual((outside / "sentinel").read_text(), "untouched\n")

        linked_root.unlink()
        root = grok_home / "skills"
        root.mkdir()
        keep_file = root / "keep/SKILL.md"
        keep_file.parent.mkdir()
        keep_file.write_text("preserve me\n")
        keep_file.chmod(0o640)
        result = self.cli("install", "alpha", "--agent", "grok", "--global", "--yes",
                          "--source", str(self.source),
                          extra_env={"GROK_HOME": str(grok_home), "TRANSPORT_RECORD": str(record)})
        self.successful(result)
        self.assertIn(f"Destination: {root}", result.stdout)
        self.assert_skill(root, "alpha")
        self.assertEqual(keep_file.read_text(), "preserve me\n")
        self.assertEqual(stat.S_IMODE(keep_file.stat().st_mode), 0o640)
        self.assertEqual(json.loads(record.read_text()), [
            "--yes", "skills@1.7.0", "add", str(self.source), "--skill", "alpha",
            "--agent", "grok", "--copy", "--full-depth", "--global", "--yes",
        ])

    def test_grok_global_dry_run_is_no_write_and_preserves_permissions(self):
        grok_home = self.work / "grok-preview-home"
        root = grok_home / "skills"
        keep_file = root / "keep/SKILL.md"
        keep_file.parent.mkdir(parents=True)
        keep_file.write_text("preview-owned\n")
        keep_file.chmod(0o640)
        record = self.work / "grok-preview-transport.json"
        before = self.snapshot()
        preview = self.cli("install", "alpha", "--agent", "grok", "--global", "--yes",
                           "--source", str(self.source), "--dry-run",
                           extra_env={"GROK_HOME": str(grok_home), "TRANSPORT_RECORD": str(record)})
        self.successful(preview)
        self.assertIn(f"Destination: {root}", preview.stdout)
        self.assertNotIn("Unverified passthrough", preview.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(keep_file.read_text(), "preview-owned\n")
        self.assertEqual(stat.S_IMODE(keep_file.stat().st_mode), 0o640)
        self.assertFalse(record.exists(), "dry-run must not invoke transport")

    def test_shared_aliases_materialize_copied_skills_in_requested_scope(self):
        for alias in ("jeopi", "jeo", "omp"):
            for global_install in (False, True):
                with self.subTest(alias=alias, global_install=global_install):
                    args = ["install", "alpha", "--agent", alias, "--yes", "--source", str(self.source)]
                    if global_install:
                        args.append("--global")
                    self.successful(self.cli(*args))
                    base = self.home if global_install else self.project
                    self.assert_skill(base / ".agents/skills", "alpha")
                    shutil.rmtree(base / ".agents/skills/alpha")
                    other = self.project if global_install else self.home
                    self.assertFalse((other / ".agents/skills/alpha").exists())

    def test_selected_nested_assets_are_independent_copies(self):
        result = self.cli("install", "alpha", "--agent", "universal", "--yes", "--source", str(self.source))
        self.successful(result)
        self.assert_skill(self.project / ".agents/skills", "alpha")

    def test_project_bootstrap_never_executes_stale_global_router(self):
        stale = self.home / ".agents/skills/jeo-skill/scripts/jeo-skill.py"
        stale.parent.mkdir(parents=True)
        stale.write_text("raise SystemExit('STALE GLOBAL ROUTER EXECUTED')\n")
        result = self.bootstrap(INSTALL_GLOBAL="false", JEO_SKILLS_AGENT="universal",
                                JEO_SKILLS_SELECTION="bundle", JEO_SKILLS_BUNDLE="pair")
        self.successful(result)
        for name in ("alpha", "beta"):
            self.assert_skill(self.project / ".agents/skills", name)
        self.assertEqual(stale.read_text(), "raise SystemExit('STALE GLOBAL ROUTER EXECUTED')\n")

    def test_global_bootstrap_upgrades_legacy_shared_router_and_keeps_cli_usable(self):
        shared = self.home / ".agents/skills"
        native = self.home / ".gjc/agent/skills"
        router = shared / "jeo-skill/scripts/jeo-skill.py"
        router.parent.mkdir(parents=True)
        (router.parent.parent / "SKILL.md").write_text(
            "---\nname: jeo-skill\ndescription: legacy standalone router\n---\nLegacy router\n")
        router.write_text(
            "#!/usr/bin/env python3\n"
            "import argparse\n"
            "parser = argparse.ArgumentParser(description='Legacy standalone router')\n"
            "parser.add_argument('--version', action='version', version='legacy')\n"
            "parser.parse_args()\n")
        router.chmod(0o700)
        link = self.home / ".local/bin/jeo-skill"
        link.parent.mkdir(parents=True)
        link.symlink_to(router)
        for root in (shared, native):
            old = root / "alpha"
            old.mkdir(parents=True)
            (old / "SKILL.md").write_text(
                "---\nname: alpha\ndescription: legacy skill\n---\nOld alpha payload\n")
        preserved = ((shared / "shared-private", "shared private skill\n"),
                     (native / "native-private", "native private skill\n"))
        for directory, content in preserved:
            directory.mkdir()
            (directory / "SKILL.md").write_text(content)

        self.successful(self.bootstrap(INSTALL_GLOBAL="true", JEO_SKILLS_AGENT="gjc",
                                       JEO_SKILLS_SELECTION="bundle", JEO_SKILLS_BUNDLE="pair"))

        for root in (shared, native):
            for name in ("jeo-skill", "alpha", "beta"):
                self.assert_skill(root, name)
            for script in ("jeo-skill.py", "install_support.py"):
                self.assertEqual((root / "jeo-skill/scripts" / script).read_bytes(),
                                 (self.source / ".agent-skills/jeo-skill/scripts" / script).read_bytes())
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), router.resolve())

        # Exercise the installed executable, not the checkout CLI: aliases and its
        # newly introduced helper must work through the original shared symlink.
        self.successful(self.execute([str(link), "install", "alpha", "--agent", "agy",
                                      "--global", "--yes", "--source", str(self.source)]))
        cli_native = self.home / ".gemini/antigravity-cli/skills"
        self.assert_skill(cli_native, "alpha")
        self.assertFalse((cli_native / "beta").exists())
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), router.resolve())
        for directory, content in preserved:
            self.assertEqual((directory / "SKILL.md").read_text(), content)
        self.assertFalse((native / "shared-private").exists())
        self.assertFalse((shared / "native-private").exists())

    def test_successful_transport_without_output_is_not_success(self):
        result = self.cli("install", "alpha", "--agent", "universal", "--yes", "--source", str(self.source),
                          extra_env={"TRANSPORT_NO_OUTPUT": "1"})
        self.assertNotEqual(result.returncode, 0, result.stdout)

    def test_transport_failure_is_surfaced_without_materialization(self):
        result = self.cli("install", "alpha", "--agent", "universal", "--yes", "--source", str(self.source),
                          extra_env={"TRANSPORT_FAILURE": "1"})
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("23", result.stdout)
        self.assertFalse((self.project / ".agents").exists())

    def test_dry_run_changes_no_files(self):
        before = self.snapshot()
        self.successful(self.cli("install", "alpha", "--agent", "universal", "--yes", "--source", str(self.source), "--dry-run"))
        self.assertEqual(self.snapshot(), before)

    def context7_fixture(self):
        source = self.source / ".agent-skills/context7"
        shutil.copytree(ROOT / ".agent-skills/context7", source)
        catalog = json.loads(self.catalog.read_text())
        catalog["skills"].append({"name": "context7", "category": "engineering",
                                  "subcategory": "testing", "description": "fixture"})
        self.catalog.write_text(json.dumps(catalog))
        npm = self.bin / "npm"
        npm.write_text(f"#!{sys.executable}\n" + r'''import json, os, sys
from pathlib import Path
args = sys.argv[1:]
Path(os.environ["NPM_RECORD"]).write_text(json.dumps(args))
if os.environ.get("NPM_FAIL"):
    raise SystemExit(17)
if not os.environ.get("NPM_NO_BINARY"):
    binary = Path(args[args.index("--prefix") + 1]) / "node_modules/.bin/ctx7"
    binary.parent.mkdir(parents=True, exist_ok=True)
    binary.write_text("#!/bin/sh\nprintf '0.11.1\\n'\n")
    binary.chmod(0o755)
''')
        npm.chmod(0o700)
        self.env["NPM_RECORD"] = str(self.work / "npm-record.json")

    def context7_install(self, *extra, installed_router=False, extra_env=None):
        command = ([str(self.home / ".local/bin/jeo-skill")] if installed_router
                   else [sys.executable, str(ROUTER)])
        return self.execute([*command, "install", "context7", "--agent", "universal",
                             "--yes", "--source", str(self.source), *extra], extra_env)

    def test_context7_installed_router_provisions_cli_without_optional_setup(self):
        self.context7_fixture()
        self.successful(self.bootstrap(INSTALL_GLOBAL="true", JEO_SKILLS_AGENT="universal",
                                       JEO_SKILLS_SELECTION="router", JEO_SKILLS_JEV="skip"))
        settings = self.home / ".claude/settings.json"
        settings.parent.mkdir(parents=True, exist_ok=True)
        settings.write_text('{"custom":"preserve"}\n')
        result = self.context7_install("--global", installed_router=True)
        self.successful(result)
        self.assertEqual((self.home / ".agents/skills/context7/SKILL.md").read_bytes(),
                         (self.source / ".agent-skills/context7/SKILL.md").read_bytes())
        binary = self.home / ".local/share/jeo-skill/context7/node_modules/.bin/ctx7"
        executed = self.execute([str(binary), "--version"])
        self.successful(executed)
        self.assertEqual(executed.stdout.strip(), "0.11.1")
        preflight = self.execute([sys.executable, str(self.home / ".agents/skills/context7/scripts/preflight.py")])
        self.successful(preflight)
        self.assertEqual(json.loads(preflight.stdout)["ctx7"], str(binary))
        self.assertFalse(json.loads(preflight.stdout)["network_used"])
        self.assertEqual(settings.read_text(), '{"custom":"preserve"}\n')

    def test_context7_dry_run_previews_without_writes_or_external_installs(self):
        self.context7_fixture()
        self.env["TRANSPORT_RECORD"] = str(self.work / "transport-record.json")
        before = self.snapshot()
        result = self.context7_install("--global", "--dry-run")
        self.successful(result)
        self.assertIn("ctx7@0.11.1", result.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(Path(self.env["NPM_RECORD"]).exists())
        self.assertFalse(Path(self.env["TRANSPORT_RECORD"]).exists())

    def test_context7_preview_does_not_execute_existing_binary(self):
        self.context7_fixture()
        existing = self.bin / "ctx7"
        existing.write_text("#!/bin/sh\ntouch \"$HOME/executed\"\nexit 1\n")
        existing.chmod(0o755)
        before = self.snapshot()
        result = self.context7_install("--global", "--dry-run")
        self.successful(result)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.home / "executed").exists())
        self.assertFalse(Path(self.env["NPM_RECORD"]).exists())

    def test_unrelated_skill_does_not_provision_context7(self):
        self.context7_fixture()
        self.successful(self.cli("install", "alpha", "--agent", "universal", "--global", "--yes",
                                 "--source", str(self.source)))
        self.assert_skill(self.home / ".agents/skills", "alpha")
        self.assertFalse(Path(self.env["NPM_RECORD"]).exists())
        self.assertFalse((self.home / ".local/share/jeo-skill/context7").exists())

    def test_context7_reuses_existing_executable_without_modifying_user_files(self):
        self.context7_fixture()
        existing = self.bin / "ctx7"
        existing.write_text("#!/bin/sh\nprintf '0.11.1\\n'\n")
        existing.chmod(0o755)
        before = existing.read_bytes()
        result = self.context7_install("--global")
        self.successful(result)
        self.assertEqual(existing.read_bytes(), before)
        self.assertFalse(Path(self.env["NPM_RECORD"]).exists())
        self.assertFalse((self.home / ".local/share/jeo-skill/context7").exists())

    def test_context7_project_install_stays_in_project(self):
        self.context7_fixture()
        result = self.context7_install()
        self.successful(result)
        binary = self.project / ".agents/context7/node_modules/.bin/ctx7"
        executed = self.execute([str(binary), "--version"])
        self.successful(executed)
        self.assertEqual(executed.stdout.strip(), "0.11.1")
        preflight = self.execute([sys.executable, str(self.project / ".agents/skills/context7/scripts/preflight.py")])
        self.successful(preflight)
        self.assertEqual(json.loads(preflight.stdout)["ctx7"], str(binary))
        self.assertFalse(json.loads(preflight.stdout)["network_used"])
        self.assertFalse((self.home / ".local/share/jeo-skill/context7").exists())

    def test_context7_invalid_existing_executable_is_not_replaced(self):
        self.context7_fixture()
        existing = self.bin / "ctx7"
        existing.write_text("#!/bin/sh\nprintf '0.1.0\\n'\n")
        existing.chmod(0o755)
        before = existing.read_bytes()
        result = self.context7_install("--global")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("context7", result.stdout.lower())
        self.assertEqual(existing.read_bytes(), before)
        self.assertFalse(Path(self.env["NPM_RECORD"]).exists())

    def test_context7_refuses_symlinked_install_prefix(self):
        self.context7_fixture()
        outside = self.work / "outside"
        binary = outside / "node_modules/.bin/ctx7"
        binary.parent.mkdir(parents=True)
        binary.write_text("#!/bin/sh\ntouch \"$HOME/executed\"\nprintf '0.11.1\\n'\n")
        binary.chmod(0o755)
        prefix = self.project / ".agents/context7"
        prefix.parent.mkdir(parents=True)
        prefix.symlink_to(outside, target_is_directory=True)
        result = self.context7_install()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse((self.home / "executed").exists())
        self.assertFalse(Path(self.env["NPM_RECORD"]).exists())
        self.assertTrue(prefix.is_symlink())

    def test_context7_failures_report_error_and_preserve_existing_state(self):
        self.context7_fixture()
        for failure in ("occupied", "npm", "missing-binary"):
            with self.subTest(failure=failure):
                prefix = self.home / ".local/share/jeo-skill/context7"
                if failure == "occupied":
                    prefix.mkdir(parents=True)
                    (prefix / "user-data").write_text("keep me\n")
                env = {"NPM_FAIL": "1"} if failure == "npm" else (
                    {"NPM_NO_BINARY": "1"} if failure == "missing-binary" else {})
                result = self.context7_install("--global", extra_env=env)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn("context7", result.stdout.lower())
                self.assertEqual((self.home / ".agents/skills/context7/SKILL.md").read_bytes(),
                                 (self.source / ".agent-skills/context7/SKILL.md").read_bytes())
                if failure == "occupied":
                    self.assertEqual((prefix / "user-data").read_text(), "keep me\n")
                    self.assertFalse(Path(self.env["NPM_RECORD"]).exists())
                if prefix.exists():
                    shutil.rmtree(prefix)
                Path(self.env["NPM_RECORD"]).unlink(missing_ok=True)

    def aside_account(self, home, account):
        skills = home / "u" / account / "skills"
        skills.mkdir(parents=True)
        return skills

    def aside_install(self, aside_home, *args):
        return self.cli("install", "alpha", "--agent", "aside", "--global", "--yes",
                        "--source", str(self.source), "--aside-home", str(aside_home), *args)

    def test_bootstrap_selection_preserves_custom_source_and_scope(self):
        helper = self.source / "scripts/install-full-tools.sh"
        helper.parent.mkdir()
        helper.write_text('#!/bin/sh\nprintf "%s\\n" "$#" "$@" > "$HELPER_RECORD"\n')
        record = self.work / "helper-record"
        user_file = self.project / "user-owned.txt"
        user_file.write_text("preserve user data\n")
        catalog = json.loads(self.catalog.read_text())
        for name, category in (("gamma", "engineering"), ("delta", "creative")):
            skill = self.source / ".agent-skills" / name
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_text(f"---\nname: {name}\ndescription: fixture\n---\n{name} payload\n")
            (skill / "references/evidence.txt").write_text(f"{name} nested payload\n")
            catalog["skills"].append({"name": name, "category": category, "subcategory": "testing", "description": "fixture"})
        catalog["categories"]["creative"] = {}
        self.catalog.write_text(json.dumps(catalog))
        sentinels = []
        for base in (self.project, self.home):
            sentinel = base / ".agents/skills/foreign/SKILL.md"
            sentinel.parent.mkdir(parents=True)
            sentinel.write_bytes(b"foreign user skill\x00\n")
            sentinels.append(sentinel)
        config = self.home / ".config/jeo-skill/user-settings.json"
        config.parent.mkdir(parents=True)
        config.write_bytes(b'{"user": "keep"}\n')
        cases = (("bundle", {"JEO_SKILLS_BUNDLE": "pair"}),
                 ("category", {"JEO_SKILLS_CATEGORY": "engineering"}),
                 ("all", {}))
        for selection, options in cases:
            for global_install in (False, True):
                with self.subTest(selection=selection, global_install=global_install):
                    result = self.bootstrap(
                        JEO_SKILLS_AGENT="jeopi", INSTALL_GLOBAL=str(global_install).lower(),
                        JEO_SKILLS_SELECTION=selection, HELPER_RECORD=str(record), **options)
                    if selection == "all" and not global_install:
                        self.assertEqual(result.returncode, 1, result.stdout)
                        self.assertIn("Partial success: project-scoped skills installed", result.stdout)
                        self.assertIn("user-global tools were not installed", result.stdout)
                    else:
                        self.successful(result)
                    if selection == "all" and global_install:
                        self.assertEqual(record.read_text(), f"1\n{self.project}\n")
                        record.unlink()
                    else:
                        self.assertFalse(record.exists(), result.stdout)
                    self.assertEqual(user_file.read_text(), "preserve user data\n")
                    base = self.home if global_install else self.project
                    expected = {"jeo-skill", "alpha", "beta"}
                    if selection in ("category", "all"):
                        expected.add("gamma")
                    if selection == "all":
                        expected.add("delta")
                    for name in expected:
                        self.assert_skill(base / ".agents/skills", name)
                    for name in {"jeo-skill", "alpha", "beta", "gamma", "delta"} - expected:
                        self.assertFalse((base / ".agents/skills" / name).exists())
                    opposite = self.project if global_install else self.home
                    for name in {"jeo-skill", "alpha", "beta", "gamma", "delta"}:
                        self.assertFalse((opposite / ".agents/skills" / name).exists(), result.stdout)
                    for sentinel in sentinels:
                        self.assertEqual(sentinel.read_bytes(), b"foreign user skill\x00\n")
                    self.assertEqual(config.read_bytes(), b'{"user": "keep"}\n')
                    for name in expected:
                        shutil.rmtree(base / ".agents/skills" / name)
                    link = self.home / ".local/bin/jeo-skill"
                    if link.is_symlink():
                        link.unlink()

    def test_direct_all_materializes_every_catalog_skill(self):
        self.successful(self.cli("install", "--all", "--agent", "universal", "--yes", "--source", str(self.source)))
        for name in ("jeo-skill", "alpha", "beta"):
            self.assert_skill(self.project / ".agents/skills", name)

    def test_bootstrap_dry_run_changes_no_files(self):
        before = self.snapshot()
        self.successful(self.bootstrap(JEO_SKILLS_AGENT="jeopi", INSTALL_GLOBAL="true",
                                       JEO_SKILLS_SELECTION="bundle", JEO_SKILLS_BUNDLE="pair",
                                       JEO_SKILLS_DRY_RUN="true"))
        self.assertEqual(self.snapshot(), before)

    def test_documented_upgrade_previews_never_install_or_invoke_transport(self):
        self.project = self.source
        shutil.copy2(ROOT / "install.sh", self.project / "install.sh")
        (self.bin / "npx").write_text(
            f"#!{sys.executable}\n"
            "import os\n"
            "with open(os.path.join(os.environ['HOME'], 'npx-calls'), 'a') as calls:\n"
            "    calls.write('invoked\\n')\n" + NPX)
        cases = ((".agent-skills/jeo-skill/SKILL.md", "### Upgrade from Old PATH-Based Router"),
                 ("setup-all-skills-prompt.md", "**Upgrade note:**"))
        for document, heading in cases:
            with self.subTest(document=document):
                section = (ROOT / document).read_text().split(heading, 1)[1]
                block = section.split("```bash\n", 1)[1].split("```", 1)[0]
                # The first installer command is the preview; navigation is
                # supplied by the isolated checkout used as the working directory.
                preview = next(line for line in block.splitlines()
                               if "./install.sh" in line and not line.lstrip().startswith("#"))
                before = self.snapshot()
                result = self.execute(["/bin/bash", "-c", preview])
                self.successful(result)
                self.assertEqual(self.snapshot(), before)
                self.assertIn("Dry run:", result.stdout)

    def test_documented_runtime_projections_preview_and_apply_exact_mode_selection(self):
        guide = (ROOT / "setup-all-skills-prompt.md").read_text()
        headings = ("### Step 4B — Materialize skills for GJC",
                    "#### Antigravity CLI (agy)", "#### Antigravity IDE (desktop editor)")
        blocks = [guide.split(heading, 1)[1].split("```bash\n", 1)[1].split("```", 1)[0]
                  for heading in headings]
        # The docs fetch the public catalog source; serve that one URL from the
        # fixture at the transport boundary without rewriting the shell examples.
        (self.bin / "npx").write_text(
            f"#!{sys.executable}\nimport os, sys\n"
            "if sys.argv[1:5] == ['--yes', 'skills@1.7.0', 'add', "
            "'https://github.com/akillness/jeo-skills']:\n"
            "    sys.argv[4] = os.environ['JEO_SKILLS_SOURCE']\n" + NPX)
        for runtime in ("gjc", "agy", "antigravity"):
            executable = self.bin / runtime
            executable.write_text("#!/bin/sh\nexit 0\n")
            executable.chmod(0o700)
        catalog = json.loads(self.catalog.read_text())
        catalog["bundles"]["starter"] = ["jeo-skill", "alpha"]
        self.catalog.write_text(json.dumps(catalog))
        cases = (("minimal", ["jeo-skill"]),
                 ("core", ["jeo-skill", "alpha"]),
                 ("full", ["jeo-skill", "alpha", "beta"]))
        for mode, selected in cases:
            with self.subTest(mode=mode):
                home = self.home / mode
                shared = home / ".agents/skills"
                shutil.copytree(self.source / ".agent-skills/jeo-skill", shared / "jeo-skill")
                result = self.execute(["/bin/bash", "-c", "\n".join(blocks)], extra_env={
                    "HOME": str(home), "USER_HOME": str(home), "SKILLS_ROOT": str(shared),
                    "ASIDE_MODE": mode,
                })
                self.successful(result)
                # Each runtime must preview and apply the same resolved selection,
                # not skip a branch or silently continue after selection failure.
                announcements = [line for line in result.stdout.splitlines() if line.startswith("Selected ")]
                self.assertEqual(announcements,
                                 [f"Selected {len(selected)} skill(s): {', '.join(selected)}"] * 6)
                for destination in (home / ".gjc/agent/skills",
                                    home / ".gemini/antigravity-cli/skills",
                                    home / ".gemini/config/skills"):
                    self.assertEqual({path.name for path in destination.iterdir()}, set(selected))
                    for name in selected:
                        self.assert_skill(destination, name)

    def test_bootstrap_missing_router_does_not_fall_back_to_global(self):
        stale = self.home / ".agents/skills/jeo-skill/scripts/jeo-skill.py"
        stale.parent.mkdir(parents=True)
        stale.write_text("raise SystemExit(0)\n")
        before = self.snapshot()
        result = self.bootstrap(INSTALL_GLOBAL="false", JEO_SKILLS_AGENT="universal",
                                JEO_SKILLS_SELECTION="router", TRANSPORT_NO_OUTPUT="1")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.snapshot(), before)

    def test_agy_cli_global_install_preserves_existing_ide_symlink(self):
        ide = self.home / ".gemini/config/skills"
        ide.mkdir(parents=True)
        (ide / "keep.txt").write_text("IDE-owned skill\n")
        legacy = self.home / ".gemini/antigravity/skills"
        legacy.parent.mkdir()
        legacy.symlink_to(ide, target_is_directory=True)
        self.successful(self.cli("install", "alpha", "--agent", "agy", "--global", "--yes", "--source", str(self.source)))
        self.assert_skill(self.home / ".gemini/antigravity-cli/skills", "alpha")
        self.assertTrue(legacy.is_symlink())
        self.assertEqual((ide / "keep.txt").read_text(), "IDE-owned skill\n")
        self.assertFalse((ide / "alpha").exists())

    def test_agy_project_install_is_project_local(self):
        self.successful(self.cli("install", "alpha", "--agent", "agy", "--yes", "--source", str(self.source)))
        self.assert_skill(self.project / ".agents/skills", "alpha")
        self.assertFalse((self.home / ".gemini").exists())

    def test_explicit_antigravity_remains_distinct_from_cli(self):
        self.successful(self.cli("install", "alpha", "--agent", "antigravity", "--global", "--yes", "--source", str(self.source)))
        self.assert_skill(self.home / ".gemini/config/skills", "alpha")
        self.assertFalse((self.home / ".gemini/antigravity-cli").exists())

    def test_aside_single_account_initializes_user_skills_and_preserves_builtin(self):
        aside = self.work / "aside home"
        skills = self.aside_account(aside, "only")
        (skills / "builtin").mkdir()
        (skills / "builtin/keep.txt").write_text("builtin stays\n")
        # Account metadata is not needed to discover the already-existing account.
        (aside / "accounts.json").write_text("not JSON; installer must not read credentials")
        self.successful(self.aside_install(aside))
        self.assert_skill(skills / "user", "alpha")
        self.assert_skill(self.home / ".agents/skills", "alpha")
        self.assertEqual((skills / "builtin/keep.txt").read_text(), "builtin stays\n")
        self.assertEqual((aside / "accounts.json").read_text(), "not JSON; installer must not read credentials")

    def test_aside_account_selection_preserves_unrelated_skills_and_is_repeatable(self):
        aside = self.work / "aside"
        chosen = self.aside_account(aside, "chosen")
        other = self.aside_account(aside, "other")
        (chosen / "user/private").mkdir(parents=True)
        (chosen / "user/private/SKILL.md").write_text("user-authored private skill\n")
        # A host skill outside this selection must never leak into the account.
        host = self.home / ".agents/skills/unselected"
        host.mkdir(parents=True)
        (host / "SKILL.md").write_text("unselected host skill\n")
        self.successful(self.aside_install(aside, "--aside-account", "chosen"))
        self.assert_skill(chosen / "user", "alpha")
        self.assertEqual((chosen / "user/private/SKILL.md").read_text(), "user-authored private skill\n")
        self.assertFalse((chosen / "user/unselected").exists())
        self.assertFalse((other / "user").exists())
        before = self.snapshot()
        self.successful(self.aside_install(aside, "--aside-account", "chosen"))
        self.assertEqual(self.snapshot(), before)

    def test_aside_ambiguous_and_missing_accounts_fail_before_writes(self):
        for mode in ("missing", "ambiguous", "unknown", "traversal"):
            with self.subTest(mode=mode):
                aside = self.work / ("aside-" + mode)
                args = []
                if mode != "missing":
                    self.aside_account(aside, "first")
                if mode == "ambiguous":
                    self.aside_account(aside, "second")
                elif mode == "unknown":
                    args = ["--aside-account", "absent"]
                elif mode == "traversal":
                    args = ["--aside-account", "../first"]
                before = self.snapshot()
                result = self.aside_install(aside, *args)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertEqual(self.snapshot(), before)

    def test_aside_project_scope_is_rejected_without_writes(self):
        aside = self.work / "aside"
        self.aside_account(aside, "only")
        before = self.snapshot()
        result = self.cli("install", "alpha", "--agent", "aside", "--yes", "--source", str(self.source), "--aside-home", str(aside))
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.snapshot(), before)

    def test_aside_dry_run_never_initializes_user_directory(self):
        aside = self.work / "aside"
        self.aside_account(aside, "only")
        before = self.snapshot()
        self.successful(self.aside_install(aside, "--dry-run"))
        self.assertEqual(self.snapshot(), before)

    def test_aside_symlink_boundaries_are_rejected_without_mutation(self):
        for boundary in ("home", "account", "user", "skill", "resource", "dangling-skill"):
            with self.subTest(boundary=boundary):
                aside = self.work / ("aside-" + boundary)
                outside = self.work / ("outside-" + boundary)
                outside.mkdir()
                (outside / "sentinel").write_text("untouched\n")
                if boundary == "home":
                    self.aside_account(outside, "only")
                    aside.symlink_to(outside, target_is_directory=True)
                else:
                    skills = self.aside_account(aside, "only")
                    if boundary == "account":
                        shutil.rmtree(aside / "u/only")
                        (outside / "skills").mkdir()
                        (aside / "u/only").symlink_to(outside, target_is_directory=True)
                    elif boundary == "user":
                        (skills / "user").symlink_to(outside, target_is_directory=True)
                    else:
                        (skills / "user").mkdir()
                        target = skills / "user/alpha"
                        if boundary == "resource":
                            target.mkdir()
                            target = target / "references"
                        destination = outside / "missing" if boundary == "dangling-skill" else outside
                        target.symlink_to(destination, target_is_directory=True)
                before = self.snapshot()
                result = self.aside_install(aside, "--aside-account", "only")
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertEqual(self.snapshot(), before)

    def test_bootstrap_aside_options_reach_selected_account(self):
        aside = self.work / "aside"
        chosen = self.aside_account(aside, "chosen")
        other = self.aside_account(aside, "other")
        self.successful(self.bootstrap(JEO_SKILLS_AGENT="aside", INSTALL_GLOBAL="true",
                                       JEO_SKILLS_SELECTION="bundle", JEO_SKILLS_BUNDLE="pair",
                                       JEO_SKILLS_ASIDE_HOME=str(aside), JEO_SKILLS_ASIDE_ACCOUNT="chosen"))
        for name in ("jeo-skill", "alpha", "beta"):
            self.assert_skill(chosen / "user", name)
        self.assertFalse((other / "user").exists())

    def test_gjc_materializes_native_skills_in_both_scopes(self):
        for global_install in (False, True):
            with self.subTest(global_install=global_install):
                native = self.home / ".gjc/agent/skills" if global_install else self.project / ".gjc/skills"
                args = ["install", "alpha", "--agent", "gjc", "--yes", "--source", str(self.source)]
                if global_install:
                    args.append("--global")
                self.successful(self.cli(*args))
                self.assert_skill(native, "alpha")
                shutil.rmtree(native / "alpha")

    def test_gjc_preserves_unselected_native_skills(self):
        native = self.project / ".gjc/skills"
        private = native / "private"
        private.mkdir(parents=True)
        (private / "SKILL.md").write_text("native private skill\n")
        self.successful(self.cli("install", "alpha", "--agent", "gjc", "--yes", "--source", str(self.source)))
        self.assert_skill(native, "alpha")
        self.assertEqual((private / "SKILL.md").read_text(), "native private skill\n")

    def test_aside_failed_transport_never_mirrors_stale_host_skill(self):
        aside = self.work / "aside"
        skills = self.aside_account(aside, "only")
        host = self.home / ".agents/skills/alpha"
        host.mkdir(parents=True)
        (host / "SKILL.md").write_text("stale host skill\n")
        before = self.snapshot()
        result = self.cli("install", "alpha", "--agent", "aside", "--global", "--yes",
                          "--source", str(self.source), "--aside-home", str(aside),
                          extra_env={"TRANSPORT_FAILURE": "1"})
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse((skills / "user").exists())
        self.assertEqual(self.snapshot(), before)

    def test_gjc_global_config_name_override_and_precedence(self):
        cases = (({"PI_CONFIG_DIR": ".pi-fixture"}, ".pi-fixture"),
                 ({"GJC_CONFIG_DIR": ".gjc-fixture", "PI_CONFIG_DIR": ".pi-ignored"}, ".gjc-fixture"))
        for environment, config in cases:
            with self.subTest(environment=environment):
                self.successful(self.cli("install", "alpha", "--agent", "gjc", "--global", "--yes",
                                         "--source", str(self.source), extra_env=environment))
                native = self.home / config / "agent/skills"
                self.assert_skill(native, "alpha")
                self.assertFalse((self.home / ".gjc/agent/skills/alpha").exists())
                self.assertFalse((self.home / ".pi-ignored").exists())
                shutil.rmtree(native / "alpha")
    def test_gjc_absolute_config_dir_stays_external_and_project_scope_remains_local(self):
        external = self.work / "external-gjc-config"
        external_skills = external / "agent/skills"
        foreign = external_skills / "foreign/SKILL.md"
        foreign.parent.mkdir(parents=True)
        foreign.write_text("foreign GJC skill\n")
        outside = self.work / "gjc-symlink-outside"
        outside.mkdir()
        (outside / "sentinel").write_text("untouched\n")
        linked_parent = self.work / "gjc-linked-parent"
        linked_parent.symlink_to(outside, target_is_directory=True)
        linked_config = linked_parent / "new-config"
        before = self.snapshot()
        rejected = self.cli("install", "alpha", "--agent", "gjc", "--global", "--yes",
                            "--source", str(self.source),
                            extra_env={"GJC_CONFIG_DIR": str(linked_config)})
        self.assertNotEqual(rejected.returncode, 0, rejected.stdout)
        self.assertIn("symlink", rejected.stdout.lower())
        self.assertEqual(self.snapshot(), before)
        linked_parent.unlink()

        project_result = self.cli("install", "alpha", "--agent", "gjc", "--yes",
                                 "--source", str(self.source),
                                 extra_env={"GJC_CONFIG_DIR": str(external)})
        self.successful(project_result)
        project_shared = self.project / ".agents/skills"
        project_native = self.project / ".gjc/skills"
        self.assertIn(f"Copy selected skills: {project_shared} -> {project_native}",
                      project_result.stdout)
        self.assert_skill(project_shared, "alpha")
        self.assert_skill(project_native, "alpha")
        self.assertFalse((external_skills / "alpha").exists())
        self.assertEqual(foreign.read_text(), "foreign GJC skill\n")
        self.assertFalse((self.home / ".gjc/agent/skills/alpha").exists())

        global_result = self.cli("install", "alpha", "--agent", "gjc", "--global", "--yes",
                                "--source", str(self.source),
                                extra_env={"GJC_CONFIG_DIR": str(external)})
        self.successful(global_result)
        global_shared = self.home / ".agents/skills"
        global_native = external / "agent/skills"
        self.assertIn(f"Copy selected skills: {global_shared} -> {global_native}",
                      global_result.stdout)
        self.assert_skill(global_shared, "alpha")
        self.assert_skill(global_native, "alpha")
        self.assertEqual(foreign.read_text(), "foreign GJC skill\n")
        self.assertFalse((self.home / ".gjc/agent/skills/alpha").exists())


    def sync_entrypoint(self):
        destination = self.source / "scripts/sync-aside-skills.py"
        destination.parent.mkdir(exist_ok=True)
        shutil.copy2(ROOT / "scripts/sync-aside-skills.py", destination)
        return [sys.executable, str(destination)]

    def test_aside_sync_check_detects_drift_without_writes(self):
        aside = self.work / "aside"
        skills = self.aside_account(aside, "chosen")
        project_skills = self.source / ".agents/skills"
        project_skills.mkdir(parents=True)
        command = self.sync_entrypoint() + ["alpha", "--aside-home", str(aside), "--aside-account", "chosen"]
        before = self.snapshot()
        missing = self.execute(command + ["--check"])
        self.assertNotEqual(missing.returncode, 0, missing.stdout)
        self.assertEqual(self.snapshot(), before)
        self.successful(self.execute(command))
        for root in (self.home / ".agents/skills", skills / "user", project_skills):
            self.assert_skill(root, "alpha")
        before = self.snapshot()
        self.successful(self.execute(command + ["--check"]))
        self.assertEqual(self.snapshot(), before)
        (skills / "user/alpha/references/evidence.txt").write_text("drifted nested resource\n")
        before = self.snapshot()
        drifted = self.execute(command + ["--check"])
        self.assertNotEqual(drifted.returncode, 0, drifted.stdout)
        self.assertEqual(self.snapshot(), before)

    def test_aside_sync_preflights_every_selected_source(self):
        aside = self.work / "aside"
        self.aside_account(aside, "chosen")
        command = self.sync_entrypoint() + ["alpha", "beta", "--aside-home", str(aside)]
        external = self.work / "external-source"
        external.mkdir()
        (external / "sentinel").write_text("unchanged\n")
        (self.source / ".agent-skills/beta/references/escape").symlink_to(external, target_is_directory=True)
        before = self.snapshot()
        result = self.execute(command)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.snapshot(), before)

    def test_aside_sync_explicit_home_does_not_write_process_home(self):
        aside = self.work / "aside"
        skills = self.aside_account(aside, "chosen")
        explicit_home = self.work / "explicit-home"
        explicit_home.mkdir()
        command = self.sync_entrypoint() + ["alpha", "--home", str(explicit_home), "--aside-home", str(aside)]
        self.successful(self.execute(command))
        self.assert_skill(explicit_home / ".agents/skills", "alpha")
        self.assert_skill(skills / "user", "alpha")
        self.assertFalse((self.home / ".agents").exists())

    def test_switching_global_runtime_keeps_shared_cli_usable(self):
        for agent in ("gjc", "agy"):
            self.successful(self.bootstrap(JEO_SKILLS_AGENT=agent, INSTALL_GLOBAL="true",
                                           JEO_SKILLS_SELECTION="router"))
        # Removing native router projections must not strand the shared command.
        for root in (self.home / ".gjc/agent/skills", self.home / ".gemini/antigravity-cli/skills"):
            shutil.rmtree(root / "jeo-skill")
        command = self.home / ".local/bin/jeo-skill"
        self.successful(self.execute([str(command), "install", "beta", "--agent", "jeopi",
                                      "--global", "--yes", "--source", str(self.source)]))
        self.assert_skill(self.home / ".agents/skills", "beta")

    def test_local_source_catalog_controls_bundle_membership(self):
        catalog = json.loads(self.catalog.read_text())
        catalog["bundles"]["source-pair"] = ["beta"]
        (self.source / ".agent-skills/skills.json").write_text(json.dumps(catalog))
        self.successful(self.cli("install", "--bundle", "source-pair", "--agent", "universal", "--yes",
                                 "--source", str(self.source), extra_env={"JEO_SKILLS_CATALOG": ""}))
        self.assert_skill(self.project / ".agents/skills", "beta")
        self.assertFalse((self.project / ".agents/skills/alpha").exists())
        self.assertFalse((self.project / ".agents/skills/jeo-skill").exists())

    def test_explicit_invalid_catalog_never_falls_back(self):
        for case, content in (("missing", None), ("malformed", "{"), ("invalid-schema", "{}")):
            with self.subTest(case=case):
                catalog = self.work / (case + ".json")
                if content is not None:
                    catalog.write_text(content)
                before = self.snapshot()
                result = self.cli("install", "jeo-skill", "--agent", "universal", "--yes",
                                  "--source", str(self.source), extra_env={"JEO_SKILLS_CATALOG": str(catalog)})
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertEqual(self.snapshot(), before)

    def test_remote_all_without_source_catalog_fails_even_in_dry_run(self):
        before = self.snapshot()
        result = self.cli("install", "--all", "--agent", "universal", "--yes", "--dry-run",
                          "--source", "https://example.invalid/other-skills",
                          extra_env={"JEO_SKILLS_CATALOG": ""})
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("JEO_SKILLS_CATALOG", result.stdout)
        self.assertEqual(self.snapshot(), before)


    def test_optional_setup_does_not_fetch_or_install_without_opt_in(self):
        installer = self.work / "install.sh"
        shutil.copyfile(ROOT / "install.sh", installer)
        curl_log = self.work / "curl.log"
        curl = self.bin / "curl"
        curl.write_text(f"#!/bin/sh\nprintf '%s\\n' \"$*\" >> '{curl_log}'\nexit 91\n")
        curl.chmod(0o700)
        for mode in (None, "skip"):
            with self.subTest(mode=mode):
                curl_log.unlink(missing_ok=True)
                options = {} if mode is None else {"JEO_SKILLS_JEV": mode}
                result = self.execute(["/bin/bash", str(installer)], options)
                self.successful(result)
                self.assert_skill(self.home / ".agents/skills", "jeo-skill")
                self.assertFalse(curl_log.exists(), result.stdout)
                self.assertFalse((self.home / ".agents/jev").exists())
                self.assertFalse((self.home / ".agents/rules/jev-control-plane.md").exists())

    def test_project_scope_explicit_jev_warns_after_installing_selected_skill(self):
        for mode in ("api", "local", "ollama", "lmstudio", "systemone"):
            with self.subTest(mode=mode):
                result = self.bootstrap(INSTALL_GLOBAL="false", JEO_SKILLS_JEV=mode,
                                        JEV_API_KEY="fixture-secret")
                self.successful(result)
                self.assert_skill(self.project / ".agents/skills", "jeo-skill")
                self.assertIn("Jev", result.stdout)
                self.assertRegex(result.stdout.lower(), r"skip|scope|home")
                self.assertFalse((self.home / ".agents/jev").exists())
                self.assertFalse((self.home / ".agents/rules/jev-control-plane.md").exists())
                self.assertNotIn("fixture-secret", result.stdout)

    def test_invalid_jev_mode_warns_after_installing_selected_skill(self):
        before = self.home / ".agents/rules/jev-control-plane.md"
        for global_install in ("true", "false"):
            with self.subTest(global_install=global_install):
                result = self.bootstrap(INSTALL_GLOBAL=global_install,
                                        JEO_SKILLS_JEV="invalid-mode",
                                        JEV_API_KEY="fixture-secret")
                self.successful(result)
                root = self.home if global_install == "true" else self.project
                self.assert_skill(root / ".agents/skills", "jeo-skill")
                self.assertIn("Jev", result.stdout)
                self.assertRegex(result.stdout.lower(), r"invalid|skip|unsupported")
                self.assertFalse(before.exists())
                self.assertNotIn("fixture-secret", result.stdout)

    def test_optional_jev_failures_never_rollback_verified_skill_install(self):
        cases = (
            ("script", "printf 'fixture Jev script failed\\n' >&2; exit 17"),
            ("missing-dependency", "command -v fixture-jev-missing >/dev/null 2>&1 || { printf 'missing Jev dependency\\n' >&2; exit 127; }") ,
            ("model-server", "printf 'fixture model server unavailable\\n' >&2; exit 31"),
        )
        for name, body in cases:
            with self.subTest(case=name):
                installer = self.work / f"{name}-install.sh"
                shutil.copyfile(ROOT / "install.sh", installer)
                jev = self.work / "jev"
                jev.mkdir(exist_ok=True)
                setup = jev / "jev-setup.sh"
                setup.write_text("#!/bin/bash\nset -u\n" + body + "\n")
                setup.chmod(0o700)
                result = self.execute(["/bin/bash", str(installer)],
                                      {"JEO_SKILLS_JEV": "api", "JEV_API_KEY": "fixture-secret"})
                self.successful(result)
                self.assert_skill(self.home / ".agents/skills", "jeo-skill")
                self.assertIn("Jev", result.stdout)
                self.assertRegex(result.stdout.lower(), r"did not complete|failed|unavailable|later")
                self.assertFalse((self.home / ".agents/rules/jev-control-plane.md").exists())
                self.assertNotIn("fixture-secret", result.stdout)

    def test_remote_jev_download_failure_still_installs_selected_skill(self):
        installer = self.work / "download-failure-install.sh"
        shutil.copyfile(ROOT / "install.sh", installer)
        curl = self.bin / "curl"
        curl.write_text("#!/bin/sh\nprintf 'fixture download failed\n' >&2\nexit 91\n")
        curl.chmod(0o700)
        result = self.execute(["/bin/bash", str(installer)],
                              {"JEO_SKILLS_JEV": "api", "JEV_API_KEY": "fixture-secret"})
        self.successful(result)
        self.assert_skill(self.home / ".agents/skills", "jeo-skill")
        self.assertIn("Jev", result.stdout)
        self.assertRegex(result.stdout.lower(), r"unavailable|later|download")
        self.assertFalse((self.home / ".agents/rules/jev-control-plane.md").exists())
        self.assertNotIn("fixture-secret", result.stdout)

    def test_remote_jev_temp_allocation_failure_still_installs_selected_skill(self):
        installer = self.work / "temp-failure-install.sh"
        shutil.copyfile(ROOT / "install.sh", installer)
        mktemp = self.bin / "mktemp"
        mktemp.write_text("#!/bin/sh\nprintf 'fixture temp allocation failed\n' >&2\nexit 91\n")
        mktemp.chmod(0o700)
        result = self.execute(["/bin/bash", str(installer)],
                              {"JEO_SKILLS_JEV": "api", "JEV_API_KEY": "fixture-secret"})
        self.successful(result)
        self.assert_skill(self.home / ".agents/skills", "jeo-skill")
        self.assertIn("Jev", result.stdout)
        self.assertRegex(result.stdout.lower(), r"unavailable|later|temp")
        self.assertFalse((self.home / ".agents/rules/jev-control-plane.md").exists())
        self.assertNotIn("fixture-secret", result.stdout)

    def test_core_skill_cli_failure_remains_nonzero_and_does_not_fake_success(self):
        before = self.snapshot()
        result = self.bootstrap(TRANSPORT_FAILURE="1", JEO_SKILLS_JEV="skip")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.snapshot(), before)
    def test_project_scope_unset_and_skip_remain_catalog_only(self):
        for mode in (None, "skip"):
            with self.subTest(mode=mode):
                options = {} if mode is None else {"JEO_SKILLS_JEV": mode}
                self.successful(self.bootstrap(INSTALL_GLOBAL="false", **options))
                self.assert_skill(self.project / ".agents/skills", "jeo-skill")
                self.assertFalse((self.home / ".agents/jev").exists())
                self.assertFalse((self.home / ".agents/rules/jev-control-plane.md").exists())




    def test_remote_jev_setup_is_downloaded_privately_executed_and_cleaned(self):
        installer = self.work / "install.sh"
        shutil.copyfile(ROOT / "install.sh", installer)
        record = self.work / "download.json"
        curl = self.bin / "curl"
        curl.write_text(f"#!{sys.executable}\n" +
                        "import json, os, pathlib, sys\n"
                        "args = sys.argv[1:]\n"
                        "destination = pathlib.Path(args[args.index('-o') + 1])\n"
                        "parent = destination.parent.stat()\n"
                        "private_dir = parent.st_uid == os.getuid() and parent.st_mode & 0o077 == 0\n"
                        "private_file = (destination.is_file() and not destination.is_symlink()\n"
                        "                and destination.stat().st_uid == os.getuid()\n"
                        "                and destination.stat().st_mode & 0o077 == 0)\n"
                        f"pathlib.Path({str(record)!r}).write_text(json.dumps({{'path': str(destination), 'private': private_dir or private_file}}))\n"
                        "if not (private_dir or private_file): raise SystemExit(91)\n"
                        "destination.write_text('#!/bin/bash\\nprintf remote-setup-executed > \"$HOME/remote-setup.fixture\"\\n')\n")
        curl.chmod(0o700)
        result = self.execute(["/bin/bash", str(installer)],
                              {"JEO_SKILLS_JEV": "api", "JEV_API_KEY": "fixture-secret"})
        self.successful(result)
        download = json.loads(record.read_text())
        self.assertTrue(download["private"], result.stdout)
        self.assertEqual((self.home / "remote-setup.fixture").read_text(), "remote-setup-executed")
        self.assertFalse(Path(download["path"]).exists())
        if Path(download["path"]).parent != self.work:
            self.assertFalse(Path(download["path"]).parent.exists())


    def test_second_brain_docs_install_is_inert_and_with_hooks_is_not_model_consent(self):
        source = self.source / ".agent-skills/obsidian-second-brain"
        shutil.copytree(ROOT / ".agent-skills/obsidian-second-brain", source)
        catalog = json.loads(self.catalog.read_text())
        catalog["skills"].append({"name": "obsidian-second-brain", "category": "engineering",
                                  "subcategory": "testing", "description": "fixture"})
        self.catalog.write_text(json.dumps(catalog))
        settings = self.home / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text('{"hooks":{"Stop":[{"hooks":[{"type":"command","command":"existing"}]}]}}\n')
        existing_vault = self.home / "existing-vault"
        existing_vault.mkdir()
        note = existing_vault / "authored.md"
        note.write_text("existing vault is not an install target\n")
        before = settings.read_bytes()
        result = self.cli("install", "obsidian-second-brain", "--agent", "universal", "--global", "--yes", "--source", str(self.source))
        self.successful(result)
        installed = self.home / ".agents/skills/obsidian-second-brain"
        self.assertEqual((installed / "SKILL.md").read_bytes(), (source / "SKILL.md").read_bytes())
        self.assertEqual((installed / "scripts/setup.py").read_bytes(), (source / "scripts/setup.py").read_bytes())
        self.assertEqual(settings.read_bytes(), before)
        self.assertEqual(note.read_text(), "existing vault is not an install target\n")
        self.assertFalse((self.home / ".second-brain").exists())
        self.assertFalse((self.home / ".jeo/second-brain-config.json").exists())
        for veto_env in ({"JEO_SKILLS_SECOND_BRAIN": "skip"}, {"JEO_SKILLS_APPROVE_KNOWLEDGE_HOOKS": "false"}):
            with self.subTest(veto_env=veto_env):
                skipped = self.cli("install", "obsidian-second-brain", "--agent", "universal", "--global", "--yes", "--source", str(self.source), "--with-hooks", extra_env=veto_env)
                self.successful(skipped)
                self.assertIn("Setup skipped (obsidian-second-brain)", skipped.stdout)
                self.assertFalse((self.home / ".jeo/second-brain-config.json").exists())
        result = self.cli("install", "obsidian-second-brain", "--agent", "universal", "--global", "--yes", "--source", str(self.source), "--with-hooks")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        default_cfg = self.home / ".jeo/second-brain-config.json"
        self.assertTrue(default_cfg.is_file(), result.stdout)
        self.assertEqual(default_cfg.stat().st_mode & 0o777, 0o600)
        self.assertEqual(json.loads(default_cfg.read_text())["vault"], str(self.home / "vaults/jeo-second-brain"))
        self.assertEqual(settings.read_bytes(), before)
        self.assertEqual(note.read_text(), "existing vault is not an install target\n")

    def test_broad_setup_never_activates_legacy_wiki_alongside_second_brain(self):
        brain = self.source / ".agent-skills/obsidian-second-brain"
        shutil.copytree(ROOT / ".agent-skills/obsidian-second-brain", brain)
        legacy = self.source / ".agent-skills/llm-wiki"
        legacy.mkdir()
        (legacy / "SKILL.md").write_text("---\nname: llm-wiki\ndescription: fixture\n---\n")
        bootstrap = legacy / "scripts/bootstrap-vault.sh"
        bootstrap.parent.mkdir()
        bootstrap.write_text('#!/bin/sh\nprintf unsafe > "$HOME/legacy-bootstrap-ran"\n')
        bootstrap.chmod(0o700)
        catalog = json.loads(self.catalog.read_text())
        for name in ("obsidian-second-brain", "llm-wiki"):
            catalog["skills"].append({"name": name, "category": "engineering", "subcategory": "testing", "description": "fixture"})
        self.catalog.write_text(json.dumps(catalog))
        config = self.work / "unapproved.json"
        config.write_text('{"version":1,"consent":{"model":false}}')
        args = ("install", "--all", "--setup", "--agent", "universal", "--global", "--yes", "--source", str(self.source))
        for approvals in ({}, {"JEO_SECOND_BRAIN_CONFIG": str(config)}):
            with self.subTest(approvals=approvals):
                result = self.cli(*args, extra_env=approvals)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertFalse((self.home / "legacy-bootstrap-ran").exists(), result.stdout)
                self.assertIn("llm-wiki", result.stdout)
        before = self.snapshot()
        record = self.work / "transport-not-called.json"
        result = self.cli(*args, "--dry-run", extra_env={"JEO_SECOND_BRAIN_CONFIG": str(config), "TRANSPORT_RECORD": str(record)})
        self.successful(result)
        self.assertFalse(record.exists(), result.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.home / "legacy-bootstrap-ran").exists())

    FIVE_PROGRAMS = ("fabric", "moneyprinter-v2", "agent-s", "google-maps-scraper", "gitingest")

    def add_five_programs(self):
        """Put the five real program operators and their bundle into the fixture source and catalog."""
        for name in self.FIVE_PROGRAMS:
            shutil.copytree(ROOT / ".agent-skills" / name, self.source / ".agent-skills" / name,
                            ignore=shutil.ignore_patterns("__pycache__"))
        catalog = json.loads(self.catalog.read_text())
        for name in self.FIVE_PROGRAMS:
            catalog["skills"].append({"name": name, "category": "engineering", "subcategory": "testing", "description": "fixture"})
        catalog["bundles"]["github-five-programs"] = list(self.FIVE_PROGRAMS)
        self.catalog.write_text(json.dumps(catalog))

    def five_program_bootstrap(self, **options):
        return self.bootstrap(INSTALL_GLOBAL="true", JEO_SKILLS_AGENT="universal", JEO_SKILLS_SELECTION="bundle",
                              JEO_SKILLS_JEV="skip", **{"JEO_SKILLS_BUNDLE": "github-five-programs", **options})

    def test_five_program_bundle_install_prints_one_readiness_report_and_never_fails_on_blocked(self):
        self.add_five_programs()
        result = self.five_program_bootstrap()
        self.successful(result)
        self.assertEqual(result.stdout.count("Program readiness"), 1, result.stdout)
        for name in self.FIVE_PROGRAMS:
            self.assertIn(f"- {name}:", result.stdout)
            self.assertTrue((self.home / ".agents/skills" / name / "scripts/preflight.py").is_file(), name)
        self.assertRegex(result.stdout, r"\d/5 ready\.")
        self.assertNotIn("WARNING: readiness report could not run", result.stdout)

    def test_readiness_report_is_skippable_and_absent_for_other_selections(self):
        self.add_five_programs()
        skipped = self.five_program_bootstrap(JEO_SKILLS_READINESS="skip")
        self.successful(skipped)
        self.assertNotIn("Program readiness", skipped.stdout)
        other = self.five_program_bootstrap(JEO_SKILLS_BUNDLE="pair")
        self.successful(other)
        self.assertNotIn("Program readiness", other.stdout)

    def test_dry_run_previews_the_readiness_command_without_running_it(self):
        self.add_five_programs()
        preview = self.five_program_bootstrap(JEO_SKILLS_DRY_RUN="true")
        self.successful(preview)
        self.assertIn("jeo-skill.py readiness --agent universal --global", preview.stdout)
        self.assertNotIn("Program readiness", preview.stdout)
        plain = self.five_program_bootstrap(JEO_SKILLS_DRY_RUN="true", JEO_SKILLS_BUNDLE="pair")
        self.assertNotIn("readiness", plain.stdout)

    def test_install_setup_for_the_bundle_reports_without_running_any_installer(self):
        self.add_five_programs()
        self.successful(self.five_program_bootstrap(JEO_SKILLS_READINESS="skip"))
        preview = self.cli("install", "--bundle", "github-five-programs", "--setup", "--global", "--yes",
                           "--dry-run", "--source", str(self.source))
        self.successful(preview)
        self.assertEqual(preview.stdout.count("Readiness plan ("), 5, preview.stdout)
        self.assertNotIn("Setup skipped", preview.stdout)
        self.assertNotIn("Setup plan (", preview.stdout)
        applied = self.cli("install", "--bundle", "github-five-programs", "--setup", "--global", "--yes",
                           "--source", str(self.source))
        self.successful(applied)
        self.assertEqual(applied.stdout.count("Program readiness"), 1, applied.stdout)
        self.assertNotIn("Setup skipped", applied.stdout)

    def test_standalone_readiness_command_is_offline_and_validates_names(self):
        self.add_five_programs()
        self.successful(self.five_program_bootstrap(JEO_SKILLS_READINESS="skip"))
        report = self.cli("readiness", "--global", "gitingest", "--json")
        self.assertIn(report.returncode, (0, 1), report.stdout)
        payload = json.loads(report.stdout)
        self.assertEqual((payload["scope"], payload["total"], payload["results"][0]["skill"]), ("readiness", 1, "gitingest"))
        self.assertEqual(payload["results"][0]["state"], "ready")
        unknown = self.cli("readiness", "--global", "alpha")
        self.assertEqual(unknown.returncode, 1, unknown.stdout)
        self.assertIn("No readiness helper for: alpha", unknown.stdout)
        absent = self.cli("readiness", "--global", "fabric", "--json")
        self.assertEqual(json.loads(absent.stdout)["results"][0]["state"], "ready" if absent.returncode == 0 else "blocked")

    def test_full_tools_programs_tier_reports_without_changing_the_tool_total(self):
        self.add_five_programs()
        self.successful(self.five_program_bootstrap(JEO_SKILLS_READINESS="skip"))
        fixture = self.work / "fixture-helper"
        (fixture / "scripts").mkdir(parents=True)
        shutil.copy(ROOT / "scripts/install-full-tools.sh", fixture / "scripts/install-full-tools.sh")
        empty = self.work / "empty-bin"
        empty.mkdir()
        for tool in ("python3", "dirname", "mktemp", "uname"):
            found = shutil.which(tool) if tool != "python3" else sys.executable
            if found:
                (empty / tool).symlink_to(found)
        env = {**self.env, "PATH": str(empty), "JEO_FULL_TOOLS_EXTENDED": "0"}
        run = lambda *flags: subprocess.run(
            ["/bin/bash", str(fixture / "scripts/install-full-tools.sh"), *flags, str(self.project)],
            cwd=self.project, env=env, stdin=subprocess.DEVNULL, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        plain = run()
        with_programs = run("--programs")
        self.assertNotIn("Program readiness", plain.stdout)
        self.assertEqual(with_programs.stdout.count("nothing was installed, started or contacted"), 1, with_programs.stdout)
        for result in (plain, with_programs):
            self.assertIn("Full-tool result: 0/7 succeeded.", result.stdout)
        self.assertEqual(plain.returncode, with_programs.returncode)
        self.assertLess(with_programs.stdout.index("Program readiness"), with_programs.stdout.index("Full-tool result"))

    def test_piped_install_sh_does_not_let_npx_or_gh_consume_script_stdin(self):
        real_npx = self.bin / "npx"
        wrapped_npx = self.work / "real-npx"
        shutil.move(str(real_npx), str(wrapped_npx))
        real_npx.write_text(
            f"#!{sys.executable}\n"
            "import os, subprocess, sys\n"
            "leaked = sys.stdin.read()\n"
            "if leaked:\n"
            "    raise SystemExit('npx consumed piped script stdin')\n"
            f"raise SystemExit(subprocess.run([{str(wrapped_npx)!r}, *sys.argv[1:]]).returncode)\n",
            encoding="utf-8",
        )
        real_npx.chmod(0o700)
        gh = self.bin / "gh"
        gh.write_text(
            f"#!{sys.executable}\n"
            "import sys\n"
            "if sys.stdin.read():\n"
            "    raise SystemExit('gh consumed piped script stdin')\n"
            "raise SystemExit(1)\n",
            encoding="utf-8",
        )
        gh.chmod(0o700)
        env = {
            **self.env,
            "JEO_SKILLS_SOURCE": str(self.source),
            "JEO_SKILLS_AGENT": "universal",
            "JEO_SKILLS_SELECTION": "bundle",
            "JEO_SKILLS_BUNDLE": "pair",
            "JEO_SKILLS_JEV": "skip",
        }
        result = subprocess.run(
            ["/bin/bash"],
            cwd=self.project,
            env=env,
            input=(ROOT / "install.sh").read_text(encoding="utf-8"),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=60,
        )
        self.successful(result)
        self.assertTrue((self.home / ".local/bin/jeo-skill").is_symlink(), result.stdout)
        self.assert_skill(self.home / ".agents/skills", "alpha")
        self.assert_skill(self.home / ".agents/skills", "beta")
        self.assertIn("Selected installation completed", result.stdout)


class SkillsUpgradeRuleRefreshTests(unittest.TestCase):
    """skills-upgrade.sh must re-copy installed rule files so template changes reach existing installs."""

    STALE = "stale rule from an older release\n"
    # An install written by an older release: the managed block holds the old template.
    STALE_WORKFLOW = f"<!-- JEO-WORKFLOWS:START -->\n{STALE}<!-- JEO-WORKFLOWS:END -->\n"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="jeo-upgrade-rules-")
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.home = base / "home"
        (self.home / ".agents/skills").mkdir(parents=True)
        self.rules = self.home / ".agents/rules"
        self.rules.mkdir(parents=True)
        self.fake_cli = base / "bin/jeo-skill"
        self.fake_cli.parent.mkdir()
        self.fake_cli.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        self.fake_cli.chmod(0o755)
        self.workflow = self.rules / "jeo-workflows.md"
        self.jev = self.rules / "jev-control-plane.md"

    def upgrade(self, *args, env_extra=None):
        env = {"PATH": os.environ["PATH"], "HOME": str(self.home), "JEO_SKILL_CMD": str(self.fake_cli)}
        env.update(env_extra or {})
        return subprocess.run(
            ["bash", str(ROOT / "scripts/skills-upgrade.sh"), "--skip-pull", "--hosts", "", *args],
            env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120,
        )

    def test_refreshes_installed_workflow_and_jev_rules(self):
        self.workflow.write_text(self.STALE_WORKFLOW + "\n## My own rule\nkeep me\n", encoding="utf-8")
        self.jev.write_text(self.STALE, encoding="utf-8")
        result = self.upgrade()
        self.assertEqual(result.returncode, 0, result.stdout)
        workflow = self.workflow.read_text(encoding="utf-8")
        self.assertNotIn(self.STALE, workflow)
        self.assertIn("## My own rule\nkeep me\n", workflow, "text outside the managed block must survive")
        self.assertIn("## Context budget", workflow)
        self.assertIn("--top-k 2", workflow)
        self.assertEqual(self.jev.read_text(encoding="utf-8"),
                         (ROOT / "jev/jev-control-plane.rule.md").read_text(encoding="utf-8"))

    def test_never_creates_rules_without_a_prior_install(self):
        result = self.upgrade()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertFalse(self.workflow.exists())
        self.assertFalse(self.jev.exists())
        self.assertFalse((self.home / ".claude/CLAUDE.md").exists(), "host pointer blocks must not appear on upgrade")

    def test_dry_run_leaves_installed_rules_untouched(self):
        self.workflow.write_text(self.STALE_WORKFLOW, encoding="utf-8")
        self.jev.write_text(self.STALE, encoding="utf-8")
        result = self.upgrade("--dry-run")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.workflow.read_text(encoding="utf-8"), self.STALE_WORKFLOW)
        self.assertEqual(self.jev.read_text(encoding="utf-8"), self.STALE)
        self.assertIn(f"would refresh: {self.jev}", result.stdout)

    def test_workspace_skip_opt_out_keeps_the_workflow_rule(self):
        self.workflow.write_text(self.STALE_WORKFLOW, encoding="utf-8")
        result = self.upgrade(env_extra={"JEO_SKILLS_WORKSPACE": "skip"})
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.workflow.read_text(encoding="utf-8"), self.STALE_WORKFLOW)

    def test_symlinked_rules_are_left_alone(self):
        shared = self.home / "shared"
        shared.mkdir()
        (shared / "workflow.md").write_text(self.STALE, encoding="utf-8")
        (shared / "jev.md").write_text(self.STALE, encoding="utf-8")
        self.workflow.symlink_to(shared / "workflow.md")
        self.jev.symlink_to(shared / "jev.md")
        result = self.upgrade()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual((shared / "workflow.md").read_text(encoding="utf-8"), self.STALE)
        self.assertEqual((shared / "jev.md").read_text(encoding="utf-8"), self.STALE)


if __name__ == "__main__":
    unittest.main()