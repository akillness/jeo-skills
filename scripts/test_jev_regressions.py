#!/usr/bin/env python3
"""Public CLI Jev regressions using isolated homes and genuine loopback HTTP.

Run: python3 scripts/test_jev_regressions.py -v
Only external installer/service CLIs are faked; Jev setup and invocation are real.
"""

from contextlib import contextmanager
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import signal
import socket
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "jev/jev-harness.mjs"
SETUP = ROOT / "jev/jev-setup.sh"
TASK = "Repair React performance"
PROPOSAL = {"patch": "fix render", "evidence": "focused test passed"}
FAVORABLE = {"addresses_task": .96, "evidence_supports": .94,
             "unrelated_changes": .03, "needs_clarification": .04}


class JevRegressions(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="jev-regression-")
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)
        self.home = self.work / "home with spaces"
        self.bin = self.work / "bin"
        self.home.mkdir()
        self.bin.mkdir()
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
        (self.bin / "python3").symlink_to(sys.executable)
        self.env = {"HOME": str(self.home), "PATH": str(self.bin) + os.pathsep + os.defpath,
                    "TMPDIR": str(self.work), "PYTHONDONTWRITEBYTECODE": "1"}
        self.catalog = self.work / "catalog.json"
        skills = []
        catalog_groups = {
            "web": ["react-performance", "nextjs-performance", "browser-accessibility",
                    "css-layout", "frontend-testing", "api-design", "web-security", "ui-state"],
            "infrastructure": ["database-performance", "deploy-automation", "docker-hardening",
                                "kubernetes-operations", "observability", "network-security",
                                "ci-pipelines", "release-engineering"],
            "research": ["research-methods", "paper-writing", "benchmarking", "data-analysis",
                         "ml-evaluation", "experiment-tracking", "literature-review", "statistics"],
        }
        for category, names in catalog_groups.items():
            for name in names:
                skills.append({"name": name, "category": category,
                               "description": f"Use {name.replace('-', ' ')} to solve {category} tasks."})
        self.catalog.write_text(json.dumps({
            "categories": {name: {} for name in catalog_groups},
            "skills": skills,
            "model_policies": {"default": {
                "candidates": [{"provider": "openai", "model": "gpt-6.1-sol"},
                               {"provider": "ollama", "model": "qwen2.5:7b"}],
                "fallback": "next", "constraints": {"context": "bounded"}}},
        }))
        self.env["JEV_CATALOG_PATH"] = str(self.catalog)
        self.external_log = self.work / "external.log"
        self.stub("curl", "exit 91")
        self.stub("pip", "exit 91")

    def stub(self, name, body):
        path = self.bin / name
        path.write_text(f"#!/bin/sh\nprintf '%s\\n' '{name}' \"$*\" >> '{self.external_log}'\n{body}\n")
        path.chmod(0o700)

    def run_cli(self, *args, env=None, input=None, harness=None):
        return self.execute([self.node, str(harness or HARNESS), *args], env, input)

    def execute(self, command, env=None, input=None, cwd=None, timeout=20):
        return subprocess.run(command, env={**self.env, **(env or {})},
                              cwd=cwd or self.work, input=input or "", text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)

    def successful(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def config(self, **values):
        path = self.home / ".agents/jev/.env"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(f"{key}={value}\n" for key, value in values.items()))
        path.chmod(0o600)
        return path

    def write_profile(self, profile="fixture", base=None, kinds=None):
        directory = self.home / ".agents/jev/profiles"
        directory.mkdir(parents=True, exist_ok=True)
        values = {"JEV_ENABLED": "true", "JEV_MODE": "api", **(base or {})}
        path = directory / f"{profile}.env"
        path.write_text("".join(f"{key}={value}\n" for key, value in values.items()))
        path.chmod(0o600)
        for kind, settings in (kinds or {}).items():
            child = directory / f"{profile}.{kind}.env"
            child.write_text("".join(f"{key}={value}\n" for key, value in settings.items()))
            child.chmod(0o600)
        return profile

    @contextmanager
    def backend(self, response=None, code=200, raw=None, models=None, stall_path=None,
                decide_model="fixture-JEV-9B", completions_scores=None, discovery_raw=None):
        """A documented loopback backend for all five Jev transport shapes."""
        requests = []
        release_body = threading.Event()

        def probability_for(text, identifier="", state=None):
            text = str(text).lower()
            identifier = identifier.removeprefix("gate::")
            if identifier.startswith("essential::"):
                # Batched pruning keys questions by position; judge only that block.
                index = identifier.split("::", 1)[1]
                if isinstance(state, dict) and isinstance(state.get("blocks"), list) and index.isdigit() and int(index) < len(state["blocks"]):
                    text = str(state["blocks"][int(index)].get("text", "")).lower()
                match = re.search(r"(?:^|[^0-9])(0?\.\d+|1(?:\.0+)?)(?:$|[^0-9])", text)
                if match:
                    return float(match.group(1))
                if any(word in text for word in ("drop", "noise", "debug", "confident-no")):
                    return .08
                return .94
            if identifier in FAVORABLE:
                return FAVORABLE[identifier]
            if identifier.startswith("fits::"):
                name = identifier.split("::", 1)[1].lower()
                task_match = re.search(r'"(?:task|request)"\s*:\s*"([^"]*)"', text)
                task_text = task_match.group(1).lower() if task_match else text
                terms = [term for term in re.findall(r"[a-z0-9]+", task_text) if len(term) > 2]
                return .94 if any(term in name for term in terms) else .05
            if identifier == "acts_on_user_system":
                return .1 if "plain prose" in text else .94
            if identifier == "would_follow_documented_procedure":
                return .1 if "plain prose" in text else .94
            if identifier == "prose_suffices":
                return .88 if "plain prose" in text else .12
            return .94 if any(word in text for word in ("task", "repair", "performance", "evidence", "change")) else .5

        def choose(options, body_text):
            source = str(body_text).lower()
            scores = {}
            category_terms = {
                "web": ("react", "next", "frontend", "browser", "css", "web", "ui"),
                "infrastructure": ("database", "deploy", "docker", "server", "infra", "pipeline", "network"),
                "research": ("research", "paper", "benchmark", "experiment", "data", "statistics"),
            }
            for option in options:
                option_text = str(option).lower()
                score = 1.0
                for term in re.findall(r"[a-z0-9]+", source):
                    if len(term) > 2 and term in option_text:
                        score += 12.0
                for category, terms in category_terms.items():
                    if category in option_text and any(term in source for term in terms):
                        score += 20.0
                scores[option] = score
            total = sum(scores.values()) or 1.0
            probabilities = {option: score / total for option, score in scores.items()}
            best = max(probabilities, key=probabilities.get) if probabilities else None
            return best, probabilities

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def stalled_body(self):
                if self.path != stall_path:
                    return False
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{')
                self.wfile.flush()
                release_body.wait()
                return True

            def send_json(self, payload, status=None):
                self.send_response(code if status is None else status)
                self.send_header("Content-Type", "application/json")
                encoded = json.dumps(payload).encode()
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

            def do_GET(self):
                requests.append(("GET", self.path, dict(self.headers), None))
                if self.stalled_body():
                    return
                if discovery_raw is not None and self.path.rstrip("/") != "/healthz":
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(discovery_raw)))
                    self.end_headers()
                    self.wfile.write(discovery_raw)
                    return
                if self.path.rstrip("/") == "/healthz":
                    self.send_json({"ok": True})
                    return
                if self.path.rstrip("/") == "/v1/decide/info":
                    self.send_json({"protocol": "fixture", "model": decide_model, "max_options": 256,
                                    "native_choice_options": 16, "temperatures": {"noul": 1.0, "choice": 1.0}})
                    return
                payload = {"data": models if models is not None else [{"id": "fixture-JEV-9B"}]}
                self.send_json(payload)

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length) or b"{}")
                requests.append(("POST", self.path, dict(self.headers), body))
                if self.stalled_body():
                    return
                if self.path == "/v1/systemone":
                    if not body.get("model"):
                        self.send_json({"error": "model is required"}, 422)
                        return
                    for question in body.get("questions", {}).values():
                        if question.get("type") == "choice" and not isinstance(question.get("criteria"), dict):
                            if not isinstance(question.get("options"), list):
                                self.send_json({"error": "choice criteria is required"}, 422)
                                return
                    if response is not None:
                        payload = response(body) if callable(response) else response
                    else:
                        answers = {}
                        legacy = any(isinstance(q.get("options"), list) and "criteria" not in q
                                     for q in body.get("questions", {}).values())
                        state_text = json.dumps(body.get("state", {}), sort_keys=True)
                        for identifier, question in body.get("questions", {}).items():
                            instructions = question.get("instructions", "")
                            instructions = instructions if isinstance(instructions, str) else json.dumps(instructions, sort_keys=True)
                            if question.get("type") == "choice":
                                options = list((question.get("criteria") or {}).keys() or question.get("options", []))
                                best, probabilities = choose(options, state_text + " " + instructions)
                                if legacy:
                                    answers[identifier] = {"choice": [best] if best else [],
                                                          "probabilities": probabilities}
                                else:
                                    answers[identifier] = {"type": "choice", "choice": best,
                                                          "probabilities": probabilities,
                                                          "confidence": max(probabilities.values(), default=0.0)}
                            else:
                                probability = probability_for(state_text + " " + instructions, identifier, body.get("state"))
                                answers[identifier] = ({"probability": probability} if legacy
                                                       else {"type": "noul", "noul": probability})
                        payload = {"model": body["model"], "answers": answers}
                        if not legacy:
                            payload["usage"] = {"input_tokens": 1, "output_tokens": 1}
                    self.send_response(code)
                    self.send_header("Content-Type", "application/json")
                    encoded = raw if raw is not None else json.dumps(payload).encode()
                    self.send_header("Content-Length", str(len(encoded)))
                    self.end_headers()
                    self.wfile.write(encoded)
                    return
                if self.path == "/v1/decide":
                    question = body.get("question", {})
                    kind = body.get("kind")
                    options = list(body.get("options") or (["false", "true"] if kind == "noul" else []))
                    state_json = json.dumps(body.get("state", {}), sort_keys=True)
                    if kind == "noul":
                        p_true = probability_for(state_json + " " + str(question), "", body.get("state"))
                        probabilities = [1 - p_true, p_true]
                    else:
                        _, mapped = choose(options, state_json + " " + str(question))
                        probabilities = [mapped[option] for option in options]
                    best = max(range(len(options)), key=probabilities.__getitem__)
                    payload = {"kind": kind, "options": options, "probabilities": probabilities, "choice_index": best,
                               "choice": options[best], "model": decide_model, "protocol": "fixture",
                               "usage": {"prompt_tokens": 1, "completion_tokens": 0}}
                    if body.get("thinking") in ("auto", "on"):
                        payload["thinking"] = {"used": True}
                    self.send_json(payload)
                    return
                if self.path == "/v1/completions":
                    allowed = body.get("allowed_token_ids") or []
                    if completions_scores is not None:
                        scores = completions_scores(allowed)
                    else:
                        scores = {f"token_id:{token_id}": (0.0 if i == 0 else -1.0)
                                  for i, token_id in enumerate(allowed)}
                    payload = {"model": body.get("model"), "choices": [{"logprobs": {"top_logprobs": [scores]}}]}
                    self.send_json(payload)
                    return
                if response is not None:
                    payload = response(body) if callable(response) else response
                else:
                    user = body.get("messages", [{}])[-1].get("content", "")
                    options_match = re.search(r"Options:\s*(\[.*?\])", user, re.S)
                    if options_match:
                        listed = json.loads(options_match.group(1))
                        _, mapped = choose(listed, user)
                        decision = {"probabilities": mapped}
                    else:
                        decision = {"probability": probability_for(user)}
                    content = json.dumps(decision)
                    payload = ({"message": {"content": content}} if self.path == "/api/chat"
                               else {"choices": [{"message": {"content": content}}]})
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                encoded = raw if raw is not None else json.dumps(payload).encode()
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": .01}, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", requests
        finally:
            release_body.set()
            server.shutdown()
            server.server_close()
            thread.join()

    def fixture_systemone(self, base, payload):
        request = urllib.request.Request(base + "/v1/systemone", data=json.dumps(payload).encode(),
                                          headers={"Content-Type": "application/json"}, method="POST")
        try:
            urllib.request.urlopen(request, timeout=2)
        except urllib.error.HTTPError as error:
            code = error.code
            error.close()
            return code
        return 200

    def test_standalone_skip_and_unset_without_tty_leave_home_untouched(self):
        for mode in (None, "skip"):
            with self.subTest(mode=mode):
                env = {} if mode is None else {"JEO_SKILLS_JEV": mode}
                result = self.execute(["/bin/bash", str(SETUP)], env)
                self.successful(result)
                self.assertEqual(list(self.home.iterdir()), [])
                self.assertFalse(self.external_log.exists())

    def test_setup_guide_optional_block_is_noop_with_and_without_checkout(self):
        text = (ROOT / "setup-all-skills-prompt.md").read_text()
        section = text.split("### Jev control-plane harness (System One)", 1)[1].split("\n### ", 1)[0]
        block = re.search(r"```(?:bash|sh)\n(.*?)\n```", section, re.S).group(1)
        for cwd in (ROOT, self.work):
            for mode in (None, "skip"):
                with self.subTest(checkout=cwd == ROOT, mode=mode):
                    home = self.work / f"guide-home-{cwd == ROOT}-{mode}"
                    home.mkdir()
                    self.external_log.unlink(missing_ok=True)
                    env = {"USER_HOME": str(home), "HOME": str(home)}
                    if mode is not None:
                        env["JEO_SKILLS_JEV"] = mode
                    self.successful(self.execute(["/bin/bash"], env, block, cwd))
                    self.assertEqual(list(home.iterdir()), [])
                    self.assertFalse(self.external_log.exists())

    def test_setup_modes_preserve_endpoint_and_write_private_usable_configuration(self):
        self.stub("pgrep", "exit 0")
        self.stub("ollama", "exit 0")
        self.stub("lms", "exit 0")
        venv = self.home / ".agents/jev/venv/bin"
        venv.mkdir(parents=True)
        (venv / "python").symlink_to(sys.executable)
        dependencies = self.work / "dependencies"
        dependencies.mkdir()
        for name in ("torch", "transformers", "accelerate", "huggingface_hub"):
            (dependencies / f"{name}.py").write_text("")
        with self.backend() as (base, requests):
            for mode in ("api", "local", "ollama", "lmstudio"):
                with self.subTest(mode=mode):
                    endpoint = base + "/v1/systemone" if mode in ("api", "local") else base
                    env = {"JEO_SKILLS_JEV": mode, "JEV_ENDPOINT": endpoint,
                           "JEV_API_KEY": "fixture-secret-$-equals=", "JEV_LOCAL_MODEL": "fixture-JEV-9B",
                           "JEV_SKIP_MODEL_DOWNLOAD": "true", "PYTHONPATH": str(dependencies)}
                    result = self.execute(["/bin/bash", str(SETUP)], env, cwd=ROOT)
                    self.successful(result)
                    path = self.home / ".agents/jev/.env"
                    self.assertEqual(path.stat().st_mode & 0o777, 0o600)
                    self.assertNotIn(env["JEV_API_KEY"], result.stdout + result.stderr)
                    routed = self.run_cli("route-skills", "--top-k", "1", TASK,
                                          harness=path.parent / "jev-harness.mjs")
                    self.successful(routed)
                    report = json.loads(routed.stdout)
                    self.assertTrue(report["topK"])
                    self.assertIn("selection", report)
                    posts = [row for row in requests if row[0] == "POST"]
                    self.assertGreater(len(posts), 0)
                    if mode == "api":
                        self.assertEqual(posts[-1][2].get("Authorization"), "Bearer fixture-secret-$-equals=")
                    requests.clear()

    def test_missing_api_key_fails_before_installing_files(self):
        result = self.execute(["/bin/bash", str(SETUP)], {"JEO_SKILLS_JEV": "api"})
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(list(self.home.iterdir()), [])
        self.assertFalse(self.external_log.exists())

    def test_multiline_config_values_cannot_inject_persistent_configuration(self):
        for key, value in (("JEV_API_KEY", "token\nJEV_MODE=local"),
                           ("JEV_ENDPOINT", "http://127.0.0.1\nJEV_API_KEY=leaked")):
            with self.subTest(key=key):
                env = {"JEO_SKILLS_JEV": "api", "JEV_API_KEY": "fixture-secret", key: value}
                result = self.execute(["/bin/bash", str(SETUP)], env)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(list(self.home.iterdir()), [])

    def test_local_rerun_repairs_dependencies_and_resumes_partial_model(self):
        dependencies = self.work / "dependencies"
        dependencies.mkdir()
        (dependencies / "torch.py").write_text("raise ImportError('interrupted dependency install')\n")
        for name in ("transformers", "accelerate"):
            (dependencies / f"{name}.py").write_text("")
        (dependencies / "huggingface_hub.py").write_text(
            "from pathlib import Path\n"
            "def snapshot_download(repo_id, local_dir):\n"
            "    import torch\n"
            "    Path(local_dir, 'weights.fixture').write_bytes(b'completed download')\n")
        venv = self.home / ".agents/jev/venv/bin"
        venv.mkdir(parents=True)
        (venv / "python").symlink_to(sys.executable)
        pip = dependencies / "pip.py"
        pip.write_text("import os, pathlib, sys\n"
                       "if 'torch' in sys.argv:\n"
                       "    assert sys.prefix != sys.base_prefix, 'dependency install escaped the virtualenv'\n"
                       "    pathlib.Path(os.environ['PYTHONPATH'], 'torch.py').write_text('')\n")
        model = self.home / ".agents/jev/models/JEV-9B"
        model.mkdir(parents=True)
        (model / "partial.fixture").write_bytes(b'partial prior download')
        with self.backend() as (base, requests):
            env = {"JEO_SKILLS_JEV": "local", "JEV_LOCAL_MODEL": "jev-9b-local",
                   "JEV_SKIP_MODEL_DOWNLOAD": "false",
                   "JEV_ENDPOINT": base + "/v1/systemone", "PYTHONPATH": str(dependencies)}
            self.successful(self.execute(["/bin/bash", str(SETUP)], env))
            self.assertEqual((model / "weights.fixture").read_bytes(), b'completed download')
            pip.write_text("import sys\nif '--version' not in sys.argv: raise SystemExit(91)\n")
            self.successful(self.execute(["/bin/bash", str(SETUP)], env))
            routed = self.run_cli("route-skills", "--top-k", "1", TASK)
            self.successful(routed)
            self.assertEqual(json.loads(routed.stdout)["families"], ["web"])

    def test_local_only_route_degrades_to_offline_picks_when_loopback_backend_is_down(self):
        # The prompt hook routes --local-only. With the loopback services stopped (a resource guard
        # disables them) it must keep the offline lexical shortlist, marked degraded, instead of
        # failing silently on every prompt; it must never reach the configured api fallback.
        import socket
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
        probe.close()
        down = f"http://127.0.0.1:{port}"
        task = "Repair React performance regressions"
        with self.backend() as (hosted, requests):
            env = {"JEV_MODE": "local", "JEV_ENDPOINT": down + "/v1/systemone",
                   "JEV_EMBED_ENDPOINT": down + "/v1/embeddings", "JEV_RERANK_ENDPOINT": down + "/v1/rerank",
                   "JEV_ROUTE_SKILLS_FALLBACK": "api", "JEV_API_KEY": "fixture-key",
                   "JEV_API_ENDPOINT": hosted + "/v1/systemone"}
            routed = self.run_cli("route-skills", "--local-only", "--prefilter", "hybrid", "--top-k", "2", task, env=env)
            self.successful(routed)
            data = json.loads(routed.stdout)
            self.assertEqual(requests, [], "local-only routing reached the api fallback")
            self.assertEqual(data["attempted"], ["local"])
            self.assertIn("stage2 unavailable", data["selection"].get("degraded", ""))
            names = [item["name"] for item in data["topK"]]
            # Degraded picks must be named by the prompt: react-performance, not a stray lexical match.
            self.assertEqual(names, ["react-performance"])
            # A floor above every offline score leaves an empty (not abstained) degraded result.
            floor = self.run_cli("route-skills", "--local-only", "--prefilter", "hybrid", task,
                                 env={**env, "JEV_DEGRADED_MIN_SCORE": "0.99"})
            self.successful(floor)
            self.assertEqual(json.loads(floor.stdout)["topK"], [])
            # An empty floor value keeps the default instead of disabling it.
            empty = self.run_cli("route-skills", "--local-only", "--prefilter", "hybrid", task,
                                 env={**env, "JEV_DEGRADED_MIN_SCORE": ""})
            self.assertEqual([i["name"] for i in json.loads(empty.stdout)["topK"]], ["react-performance"])
            self.assertEqual(requests, [])
            # Without --local-only the configured hosted fallback answers (the CLI's documented chain).
            chained = self.run_cli("route-skills", "--prefilter", "hybrid", task, env=env)
            self.successful(chained)
            self.assertNotEqual(requests, [])
            self.assertNotIn("degraded", json.loads(chained.stdout)["selection"])

    def test_existing_unreadable_configuration_is_invalid_not_optional_bypass(self):
        path = self.home / ".agents/jev/.env"
        path.mkdir(parents=True)
        status = self.run_cli("status")
        self.assertEqual(status.returncode, 3, status.stdout + status.stderr)
        reviewed = self.run_cli("review", TASK, json.dumps(PROPOSAL))
        self.successful(reviewed)
        self.assertEqual(json.loads(reviewed.stdout)["verdict"], "unavailable")
        routed = self.run_cli("route-skills", TASK)
        self.assertNotEqual(routed.returncode, 0, routed.stdout + routed.stderr)
        self.assertEqual(routed.stdout, "")
        with self.backend() as (base, requests):
            env = {"JEV_MODE": "api", "JEV_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "explicit-secret"}
            reviewed = self.run_cli("review", TASK, json.dumps(PROPOSAL), env=env)
            self.successful(reviewed)
            self.assertEqual(json.loads(reviewed.stdout)["verdict"], "proposal_only")
            self.assertEqual(requests[0][2]["Authorization"], "Bearer explicit-secret")

    def test_empty_and_partial_saved_configuration_cannot_become_inactive_bypass(self):
        path = self.config(JEV_MODE="api")
        with self.backend() as (base, requests):
            for name, content in (("empty", ""), ("missing-key", "JEV_MODE=api\n"),
                                  ("missing-mode", "JEV_ENDPOINT=http://127.0.0.1\n"),
                                  ("invalid-mode", "JEV_MODE=invalid\n")):
                with self.subTest(case=name):
                    path.write_text(content)
                    status = self.run_cli("status")
                    self.assertEqual(status.returncode, 3, status.stdout + status.stderr)
                    reviewed = self.run_cli("review", TASK, json.dumps(PROPOSAL))
                    self.successful(reviewed)
                    self.assertEqual(json.loads(reviewed.stdout)["verdict"], "unavailable")
                    env = {"JEV_MODE": "api", "JEV_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "explicit-secret"}
                    overridden = self.run_cli("review", TASK, json.dumps(PROPOSAL), env=env)
                    self.successful(overridden)
                    self.assertEqual(json.loads(overridden.stdout)["verdict"], "proposal_only")

    def test_status_distinguishes_no_opt_in_from_unreachable_configured_backend(self):
        inactive = self.run_cli("status")
        self.assertEqual(inactive.returncode, 2, inactive.stderr)
        self.assertFalse(json.loads(inactive.stdout)["active"])
        with socket.socket() as reserved:
            reserved.bind(("127.0.0.1", 0))
            endpoint = f"http://127.0.0.1:{reserved.getsockname()[1]}/v1/systemone"
            self.config(JEV_MODE="local", JEV_ENDPOINT=endpoint)
            configured = self.run_cli("status")
            report = json.loads(configured.stdout)
            self.assertEqual(configured.returncode, 3, configured.stderr)
            self.assertTrue(report["active"])
            self.assertFalse(report["ready"])
            self.assertIn("backends", report)
            operation = self.run_cli("review", TASK, json.dumps(PROPOSAL))
            self.successful(operation)
            self.assertEqual(json.loads(operation.stdout)["verdict"], "unavailable")

    def test_all_adapters_use_real_backend_decisions_not_task_keyword_mock(self):
        with self.backend(models=[{"id": "unrelated-model"}, {"id": "fixture-JEV-9B"}]) as (base, requests):
            for mode, path in (("api", "/v1/systemone"), ("local", "/v1/systemone"),
                               ("ollama", "/api/chat"), ("lmstudio", "/v1/chat/completions")):
                with self.subTest(mode=mode):
                    self.config(JEV_MODE=mode, JEV_ENDPOINT=base + path if mode in ("api", "local") else base,
                                JEV_API_KEY="routing-secret", **({"JEV_LOCAL_MODEL": "fixture-JEV-9B"} if mode in ("ollama", "lmstudio") else {}))
                    result = self.run_cli("route-skills", "--top-k", "1", TASK)
                    self.successful(result)
                    report = json.loads(result.stdout)
                    self.assertTrue(report["topK"])
                    self.assertIn("backend", report)
                    self.assertEqual(report["backend"]["kind"], mode)
                    posts = [row for row in requests if row[0] == "POST"]
                    self.assertEqual(posts[-1][1], path)
                    if mode in ("api", "local"):
                        self.assertEqual(posts[-1][3].get("state", {}).get("task"), TASK)
                    else:
                        self.assertEqual(posts[-1][3]["model"], "fixture-JEV-9B")
                        self.assertIn(TASK, posts[-1][3]["messages"][-1]["content"])
                    requests.clear()
                    reviewed = self.run_cli("review", TASK, json.dumps(PROPOSAL))
                    self.successful(reviewed)
                    self.assertEqual(json.loads(reviewed.stdout)["verdict"], "proposal_only")
                    requests.clear()

    def test_process_env_overrides_dotenv_routing_and_credentials(self):
        with self.backend(response={"model": "fixture-JEV-9B", "usage": {"input_tokens": 1, "output_tokens": 1}, "answers": {"family": {"type": "choice", "choice": "web", "probabilities": {"web": .97, "infrastructure": .03}, "confidence": .94}}}) as (stored, stored_requests):
            with self.backend() as (explicit, explicit_requests):
                self.config(JEV_MODE="api", JEV_ENDPOINT=stored + "/v1/systemone", JEV_API_KEY="stored-secret")
                result = self.run_cli("route-skills", "--top-k", "1", TASK,
                                      env={"JEV_ENDPOINT": explicit + "/v1/systemone", "JEV_API_KEY": "explicit-secret"})
                self.successful(result)
                self.assertEqual(json.loads(result.stdout)["families"], ["web"])
                self.assertEqual(stored_requests, [])
                self.assertEqual(explicit_requests[0][2]["Authorization"], "Bearer explicit-secret")

    def test_malformed_and_error_backends_never_authorize_or_route_via_fallback(self):
        failures = (("bad-json", 200, b"not json", None),
                    ("missing-answers", 200, None, {"model": "fixture-JEV-9B"}),
                    ("server-error", 503, None, {"error": "fixture unavailable"}),
                    ("invalid-probability", 200, None, {"model": "fixture-JEV-9B", "answers": {"addresses_task": "yes"}}))
        failures += (("empty-choice", 200, None, {"model": "fixture-JEV-9B", "answers": {"family": {"choice": []}}}),
                     ("empty-probabilities", 200, None, {"model": "fixture-JEV-9B", "answers": {"family": {"probabilities": {}}}}),
                     ("unknown-choice", 200, None, {"model": "fixture-JEV-9B", "answers": {"family": {"choice": "unknown"}}}))
        for mode in ("api", "local"):
            for name, code, raw, response in failures:
                with self.subTest(mode=mode, case=name):
                    with self.backend(response=response, code=code, raw=raw) as (base, requests):
                        self.config(JEV_MODE=mode, JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="fixture-secret")
                        reviewed = self.run_cli("review", TASK, json.dumps(PROPOSAL))
                        self.successful(reviewed)
                        self.assertEqual(json.loads(reviewed.stdout)["verdict"], "unavailable")
                        routed = self.run_cli("route-skills", TASK)
                        self.assertNotEqual(routed.returncode, 0, routed.stdout)
                        self.assertEqual(routed.stdout, "")
                        self.assertGreaterEqual(len(requests), 1)

    def test_explicit_empty_api_key_suppresses_saved_secret_without_network(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="saved-secret")
            result = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_API_KEY": ""})
            self.successful(result)
            self.assertEqual(json.loads(result.stdout)["verdict"], "unavailable")
            self.assertEqual(requests, [])
            status = self.run_cli("status", env={"JEV_API_KEY": ""})
            self.assertEqual(status.returncode, 2, status.stdout + status.stderr)
            self.assertFalse(json.loads(status.stdout)["active"])

    def test_incomplete_api_mode_override_cannot_disable_saved_local_opt_in(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="local", JEV_ENDPOINT=base + "/v1/systemone")
            env = {"JEV_MODE": "api"}
            status = self.run_cli("status", env=env)
            self.assertEqual(status.returncode, 3, status.stdout + status.stderr)
            result = self.run_cli("review", TASK, json.dumps(PROPOSAL), env=env)
            self.successful(result)
            self.assertEqual(json.loads(result.stdout)["verdict"], "unavailable")
            self.assertEqual(requests, [])

    def test_selected_profile_owns_ambient_mode_endpoint_model_attestation_and_fallback(self):
        with self.backend() as (stored, stored_requests):
            with self.backend() as (ambient, ambient_requests):
                offline = "http://127.0.0.1:1/v1/systemone"
                self.write_profile(
                    base={"JEV_MODE": "local", "JEV_REVIEW_BACKEND": "local", "JEV_REVIEW_FALLBACK": "api"},
                    kinds={
                        "local": {"JEV_LOCAL_ENDPOINT": offline},
                        "api": {"JEV_API_ENDPOINT": stored + "/v1/systemone", "JEV_API_KEY": "stored-key",
                                "JEV_API_MODEL": "stored-model", "JEV_API_VALIDATED_MODEL": "stored-model"},
                    },
                )
                result = self.run_cli(
                    "review", TASK, json.dumps(PROPOSAL),
                    env={"JEV_PROFILE": "fixture", "JEV_MODE": "api",
                         "JEV_ENDPOINT": ambient + "/v1/systemone", "JEV_API_ENDPOINT": ambient + "/v1/systemone",
                         "JEV_API_KEY": "ambient-key", "JEV_API_MODEL": "ambient-model",
                         "JEV_API_VALIDATED_MODEL": "ambient-model", "JEV_REVIEW_BACKEND": "api",
                         "JEV_REVIEW_FALLBACK": "local"},
                )
                self.successful(result)
                report = json.loads(result.stdout)
                self.assertEqual(report["attempted"], ["local", "api"])
                self.assertEqual(report["backend"]["kind"], "api")
                self.assertEqual(report["backend"]["configuredModel"], "stored-model")
                self.assertEqual(report["backend"]["attestation"]["model"], "stored-model")
                self.assertEqual([row[1] for row in stored_requests if row[0] == "POST"], ["/v1/systemone"])
                self.assertEqual(stored_requests[-1][2].get("Authorization"), "Bearer stored-key")
                self.assertEqual(stored_requests[-1][3]["model"], "stored-model")
                self.assertEqual(ambient_requests, [])

    def test_selected_profile_keeps_explicit_backend_and_model_override(self):
        with self.backend() as (stored, stored_requests):
            with self.backend() as (ambient, ambient_requests):
                self.write_profile(
                    base={"JEV_MODE": "local"},
                    kinds={
                        "local": {"JEV_LOCAL_ENDPOINT": stored + "/v1/systemone"},
                        "api": {"JEV_API_ENDPOINT": stored + "/v1/systemone", "JEV_API_KEY": "stored-key"},
                    },
                )
                result = self.run_cli(
                    "route-skills", "--backend", "api", "--model", "cli-model", "--top-k", "1", TASK,
                    env={"JEV_PROFILE": "fixture", "JEV_MODE": "lmstudio", "JEV_API_ENDPOINT": ambient + "/v1/systemone",
                         "JEV_API_KEY": "ambient-key", "JEV_API_MODEL": "ambient-model"},
                )
                self.successful(result)
                report = json.loads(result.stdout)
                self.assertEqual(report["backend"]["kind"], "api")
                self.assertEqual(report["backend"]["configuredModel"], "cli-model")
                posts = [row for row in stored_requests if row[0] == "POST"]
                self.assertGreaterEqual(len(posts), 1)
                self.assertTrue(all(row[2].get("Authorization") == "Bearer stored-key" for row in posts))
                self.assertTrue(all(row[3]["model"] == "cli-model" for row in posts))
                self.assertEqual(ambient_requests, [])


    def test_profileless_legacy_environment_still_overrides_saved_configuration(self):
        with self.backend() as (stored, stored_requests):
            with self.backend() as (ambient, ambient_requests):
                self.config(JEV_MODE="local", JEV_ENDPOINT=stored + "/v1/systemone")
                result = self.run_cli(
                    "review", TASK, json.dumps(PROPOSAL),
                    env={"JEV_MODE": "api", "JEV_ENDPOINT": ambient + "/v1/systemone", "JEV_API_KEY": "ambient-key"},
                )
                self.successful(result)
                report = json.loads(result.stdout)
                self.assertEqual(report["backend"]["kind"], "api")
                self.assertEqual([row[1] for row in ambient_requests if row[0] == "POST"], ["/v1/systemone"])
                self.assertEqual(ambient_requests[-1][2].get("Authorization"), "Bearer ambient-key")
                self.assertEqual(stored_requests, [])


    def test_disabled_or_missing_selected_profile_stops_before_catalog_and_backend_even_in_mock_mode(self):
        invalid_catalog = self.work / "unreadable-catalog"
        invalid_catalog.mkdir()
        with self.backend() as (base, requests):
            self.write_profile(
                base={"JEV_ENABLED": "false", "JEV_MODE": "api"},
                kinds={"api": {"JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "stored-key"}},
            )
            cases = (("fixture", False), ("fixture", True), ("missing", False), ("missing", True))
            for profile, mock in cases:
                with self.subTest(profile=profile, mock=mock):
                    args = ["route-skills"] + (["--mock"] if mock else []) + [TASK]
                    result = self.run_cli(args[0], *args[1:], env={
                        "JEV_PROFILE": profile, "JEV_ENABLED": "true", "JEV_MODE": "api",
                        "JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "ambient-key",
                        "JEV_CATALOG_PATH": str(invalid_catalog),
                    })
                    self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(f"Jev profile '{profile}' is disabled", result.stderr)
                    self.assertEqual(requests, [])

    def test_disabled_or_missing_selected_profile_blocks_review_and_prune_mock_and_live(self):
        with self.backend() as (base, requests):
            self.write_profile(
                base={"JEV_ENABLED": "false", "JEV_MODE": "api"},
                kinds={"api": {"JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "stored-key"}},
            )
            for profile in ("fixture", "missing"):
                for mock in (False, True):
                    with self.subTest(operation="review", profile=profile, mock=mock):
                        args = ["review"] + (["--mock"] if mock else []) + [TASK, json.dumps(PROPOSAL)]
                        result = self.run_cli(args[0], *args[1:], env={
                            "JEV_PROFILE": profile, "JEV_ENABLED": "true", "JEV_MODE": "api",
                            "JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "ambient-key",
                        })
                        self.successful(result)
                        report = json.loads(result.stdout)
                        self.assertIn(f"Jev profile '{profile}' is disabled", report["review"]["error"])
                        self.assertEqual(report["attempted"], [])
                        self.assertEqual(requests, [])
                    with self.subTest(operation="prune-context", profile=profile, mock=mock):
                        args = ["prune-context"] + (["--mock"] if mock else [])
                        result = self.run_cli(args[0], *args[1:], env={
                            "JEV_PROFILE": profile, "JEV_ENABLED": "true", "JEV_MODE": "api",
                            "JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "ambient-key",
                        }, input=json.dumps({"id": "keep", "text": "Decision: keep this"}))
                        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(f"Jev profile '{profile}' is disabled", result.stderr)
                        self.assertEqual(requests, [])

    def test_local_server_selected_profile_owns_mode_host_port_and_model_dir(self):
        model_dir = self.work / "profile-model"
        self.write_profile(
            base={"JEV_ENABLED": "true", "JEV_MODE": "local"},
            kinds={"local": {"JEV_LOCAL_HOST": "127.0.0.1", "JEV_LOCAL_PORT": "18888",
                              "JEV_LOCAL_MODEL_DIR": str(model_dir)}},
        )
        result = self.execute(
            [sys.executable, str(ROOT / "jev/jev_local_server.py"), "--profile", "fixture", "--check"],
            env={"JEV_PROFILE": "fixture", "JEV_MODE": "api", "JEV_LOCAL_HOST": "0.0.0.0",
                 "JEV_LOCAL_PORT": "1", "JEV_LOCAL_MODEL_DIR": str(self.work / "ambient-model")},
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["host"], "127.0.0.1")
        self.assertEqual(report["port"], 18888)
        self.assertEqual(report["modelDir"], str(model_dir))
        self.assertFalse(report["modelPresent"])
    def test_local_server_selected_profile_loads_local_fallback_from_api_mode(self):
        model_dir = self.work / "fallback-profile-model"
        self.write_profile(
            base={"JEV_MODE": "api", "JEV_REVIEW_BACKEND": "api", "JEV_REVIEW_FALLBACK": "local"},
            kinds={"local": {"JEV_LOCAL_HOST": "127.0.0.1", "JEV_LOCAL_PORT": "18889",
                              "JEV_LOCAL_MODEL_DIR": str(model_dir)}},
        )
        result = self.execute(
            [sys.executable, str(ROOT / "jev/jev_local_server.py"), "--profile", "fixture", "--check"],
            env={"JEV_PROFILE": "fixture", "JEV_MODE": "api", "JEV_REVIEW_FALLBACK": "api",
                 "JEV_LOCAL_HOST": "0.0.0.0", "JEV_LOCAL_PORT": "1",
                 "JEV_LOCAL_MODEL_DIR": str(self.work / "ambient-fallback-model")},
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["host"], "127.0.0.1")
        self.assertEqual(report["port"], 18889)
        self.assertEqual(report["modelDir"], str(model_dir))
        self.assertFalse(report["modelPresent"])

        self.write_profile(
            base={"JEV_MODE": "api", "JEV_REVIEW_BACKEND": "api", "JEV_REVIEW_FALLBACK": "api"},
            kinds={"local": {"JEV_LOCAL_HOST": "127.0.0.1", "JEV_LOCAL_PORT": "18890",
                              "JEV_LOCAL_MODEL_DIR": str(self.work / "unreferenced-model")}},
        )
        unreferenced = self.execute(
            [sys.executable, str(ROOT / "jev/jev_local_server.py"), "--profile", "fixture", "--check"],
            env={"JEV_PROFILE": "fixture", "JEV_MODE": "api", "JEV_REVIEW_FALLBACK": "local",
                 "JEV_LOCAL_HOST": "127.0.0.1", "JEV_LOCAL_PORT": "18890",
                 "JEV_LOCAL_MODEL_DIR": str(self.work / "ambient-unreferenced-model")},
        )
        self.assertNotEqual(unreferenced.returncode, 0, unreferenced.stdout + unreferenced.stderr)
        self.assertIn("not configured for local mode", unreferenced.stderr)
    def test_local_server_selected_profile_preserves_default_local_config_without_child_file(self):
        self.write_profile(base={"JEV_MODE": "local"})
        result = self.execute(
            [sys.executable, str(ROOT / "jev/jev_local_server.py"), "--profile", "fixture", "--check"],
            env={"JEV_PROFILE": "fixture", "JEV_MODE": "api", "JEV_LOCAL_HOST": "0.0.0.0",
                 "JEV_LOCAL_PORT": "1", "JEV_LOCAL_MODEL_DIR": str(self.work / "ambient-model")},
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["host"], "127.0.0.1")
        self.assertEqual(report["port"], 8763)
        self.assertEqual(report["modelDir"], str(self.home / ".agents/jev/models/JEV-9B"))
        self.assertFalse(report["modelPresent"])
    def test_setup_rejects_symlink_destinations_before_any_writes(self):
        (self.bin / "python3").unlink()
        self.stub("python3", "exit 91")
        destinations = ((".agents", True), (".agents/jev", True), (".agents/rules", True),
                        (".agents/jev/.env", False), (".agents/jev/jev-harness.mjs", False),
                        (".agents/jev/jev-setup.sh", False), (".agents/jev/jev_local_server.py", False),
                        (".agents/jev/README.md", False), (".agents/jev/jev-control-plane.rule.md", False),
                        (".agents/rules/jev-control-plane.md", False), (".agents/jev/skills.json", False))
        api_cases = len(destinations)
        destinations += ((".agents/jev/venv", True), (".agents/jev/venv/bin", True),
                         (".agents/jev/models", True), (".agents/jev/models/JEV-9B", True),
                         ("custom-model-root", True), ("custom-model-root/JEV-9B", True))
        for i, (destination, directory) in enumerate(destinations):
            with self.subTest(destination=destination):
                home = self.work / f"symlink-home-{i}"
                home.mkdir()
                outside = self.work / f"outside-{i}"
                if directory:
                    outside.mkdir()
                    (outside / "sentinel").write_bytes(b"preserve user files")
                else:
                    outside.write_bytes(b"preserve user files")
                target = home / destination
                target.parent.mkdir(parents=True, exist_ok=True)
                target.symlink_to(outside, target_is_directory=directory)
                snapshot = lambda: {str(path.relative_to(self.work)):
                                    ("link", os.readlink(path)) if path.is_symlink()
                                    else ("file", path.read_bytes()) if path.is_file() else ("directory",)
                                    for path in self.work.rglob("*")}
                env = {"HOME": str(home), "JEO_SKILLS_JEV": "api" if i < api_cases else "local",
                       "JEV_API_KEY": "fixture-secret", "JEV_SKIP_MODEL_DOWNLOAD": "true"}
                if destination.startswith("custom-model-root"):
                    env["JEV_LOCAL_MODEL_DIR"] = str(home / "custom-model-root/JEV-9B")
                before = snapshot()
                result = self.execute(["/bin/bash", str(SETUP)], env)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(snapshot(), before)

    def test_setup_installs_catalog_snapshot_and_harness_resolves_catalogs_in_order(self):
        setup_env = {"JEO_SKILLS_JEV": "api", "JEV_API_KEY": "fixture-secret"}
        self.successful(self.execute(["/bin/bash", str(SETUP)], setup_env, cwd=ROOT))
        snapshot = self.home / ".agents/jev/skills.json"
        source = ROOT / ".agent-skills/skills.json"
        self.assertEqual(snapshot.read_bytes(), source.read_bytes())
        self.assertFalse(self.external_log.exists())
        del self.env["JEV_CATALOG_PATH"]  # setUp rebuilds it for every test
        standalone = self.work / "standalone"
        standalone.mkdir()
        harness = self.home / ".agents/jev/jev-harness.mjs"

        def catalog_size(**env):
            result = self.execute([self.node, str(harness), "route-skills", "--mock", "--top-k", "1",
                                   "Fix a React frontend performance bug"], env, cwd=standalone)
            self.successful(result)
            return json.loads(result.stdout)["fullCatalogSkills"]

        def tiny(path, count):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"categories": {"web": {}}, "skills": [
                {"name": f"tiny-{i}", "category": "web", "description": "Tiny fixture skill."} for i in range(count)]}))

        full = len(json.loads(source.read_text())["skills"])
        self.assertEqual(catalog_size(), full)  # standalone: the installed snapshot
        clone = self.home / ".agents/jeo-skills-repo/.agent-skills/skills.json"
        tiny(clone, 1)
        self.assertEqual(catalog_size(), full)  # a stale side clone never shadows the snapshot
        tiny(standalone / ".agent-skills/skills.json", 2)
        self.assertEqual(catalog_size(), 2)  # the checkout the host works in wins
        self.assertEqual(catalog_size(JEV_CATALOG_PATH=str(self.catalog)), 24)  # explicit path wins
        (standalone / ".agent-skills/skills.json").unlink()
        snapshot.unlink()
        self.assertEqual(catalog_size(), 1)  # the side clone is only the last resort
        clone.unlink()
        missing = self.execute([self.node, str(harness), "route-skills", "--mock", "task"], cwd=standalone)
        self.assertEqual(missing.returncode, 1)
        self.assertIn("Cannot load a valid skills catalog", missing.stderr)

    def test_unavailable_catalog_never_fails_setup_or_replaces_a_valid_snapshot(self):
        snapshot = self.home / ".agents/jev/skills.json"
        junk = self.work / "captive-portal.html"
        junk.write_text("<html>not a catalog</html>")
        base = {"JEO_SKILLS_JEV": "api", "JEV_API_KEY": "fixture-secret"}
        first = self.execute(["/bin/bash", str(SETUP)], {**base, "JEO_SKILLS_CATALOG": str(junk)}, cwd=ROOT)
        self.successful(first)
        self.assertFalse(snapshot.exists())
        self.assertIn("No skills catalog snapshot", first.stdout + first.stderr)
        self.successful(self.execute(["/bin/bash", str(SETUP)], base, cwd=ROOT))
        installed = snapshot.read_bytes()
        for source in (junk, self.work / "missing.json"):
            with self.subTest(source=source.name):
                rerun = self.execute(["/bin/bash", str(SETUP)], {**base, "JEO_SKILLS_CATALOG": str(source)}, cwd=ROOT)
                self.successful(rerun)
                self.assertEqual(snapshot.read_bytes(), installed)
                self.assertIn("keeping the existing one", rerun.stdout + rerun.stderr)
        # A missing source falls back to the catalog published beside the harness.
        self.assertIn("https://raw.githubusercontent.com/akillness/jeo-skills/main/.agent-skills/skills.json",
                      self.external_log.read_text())

    def test_excerpts_never_leave_the_catalog_root(self):
        root = self.work / "excerpt"
        outside = root / "outside"
        (outside / "secret-dir").mkdir(parents=True)
        (outside / "SKILL.md").write_text("OUTSIDE-SECRET-MARKER file\n")
        (outside / "secret-dir/SKILL.md").write_text("OUTSIDE-SECRET-MARKER directory\n")
        skills_root = root / "project/.agent-skills"
        (skills_root / "react-performance").mkdir(parents=True)
        (skills_root / "react-performance/SKILL.md").write_text(
            "---\nname: react-performance\n---\nINSIDE-EXCERPT-MARKER react render guidance\n")
        (skills_root / "react-dir-link").symlink_to(outside / "secret-dir", target_is_directory=True)
        (skills_root / "react-file-link").mkdir()
        (skills_root / "react-file-link/SKILL.md").symlink_to(outside / "SKILL.md")
        entries = [("react-performance", "react-performance/SKILL.md"), ("react-dir-link", "react-dir-link/SKILL.md"),
                   ("react-file-link", "react-file-link/SKILL.md"), ("react-traversal", "../../outside/SKILL.md")]
        skills = [{"name": name, "category": "web", "path": path, "description": "React performance fixture."}
                  for name, path in entries]
        skills += [{"name": f"filler-{i}", "category": "research", "path": f"filler-{i}/SKILL.md",
                    "description": "Unrelated filler."} for i in range(61)]
        catalog = skills_root / "skills.json"
        catalog.write_text(json.dumps({"categories": {"web": {}, "research": {}}, "skills": skills}))
        with self.backend() as (base, requests):
            self.config(JEV_MODE="local", JEV_ENDPOINT=base + "/v1/systemone")
            result = self.run_cli("route-skills", "--top-k", "1", TASK, env={"JEV_CATALOG_PATH": str(catalog)})
            self.successful(result)
            self.assertEqual(json.loads(result.stdout)["selection"]["strategy"], "shortlist")
            sent = json.dumps([row[3] for row in requests if row[0] == "POST"])
            self.assertIn("INSIDE-EXCERPT-MARKER", sent)  # positive control: in-root excerpts are sent
            self.assertNotIn("OUTSIDE-SECRET-MARKER", sent)

    def test_registry_fallback_shell_command_keeps_task_substitutions_literal(self):
        npx = self.bin / "npx"
        npx.write_text(f"#!{sys.executable}\nimport json, sys\nprint(json.dumps(sys.argv[1:]))\n")
        npx.chmod(0o700)
        payloads = ("unknown $(touch compromised-dollar)", "unknown `touch compromised-backtick`",
                    "unknown '; touch compromised-quote; '", "unknown \"; touch compromised-double; #")
        with self.backend() as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="fixture-secret")
            for i, task in enumerate(payloads):
                with self.subTest(task=task):
                    shell_cwd = self.work / f"shell-case-{i}"
                    shell_cwd.mkdir()
                    result = self.run_cli("route-skills", "--top-k", "1", task)
                    self.successful(result)
                    command = json.loads(result.stdout)["publicRegistryFallback"]["command"]
                    searched = self.execute(["/bin/bash", "-c", command], cwd=shell_cwd)
                    self.successful(searched)
                    self.assertEqual(list(shell_cwd.iterdir()), [])
                    self.assertEqual(json.loads(searched.stdout), ["skills", "find", task])

    def test_pruning_preserves_uncertain_blocks_and_drops_only_confident_no(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="fixture-secret")
            blocks = [{"id": name, "text": str(prob)} for name, prob in
                      (("confident-no", .19), ("uncertain-no", .21), ("near-even", .49),
                       ("uncertain-yes", .6), ("confident-yes", .95))]
            result = self.run_cli("prune-context", input="\n".join(map(json.dumps, blocks)))
            self.successful(result)
            self.assertEqual([json.loads(line)["verdict"] for line in result.stdout.splitlines()],
                             ["drop", "keep", "keep", "keep", "keep"])

    def test_setup_guide_explicit_project_opt_in_warns_without_jev_side_effects_and_continues(self):
        text = (ROOT / "setup-all-skills-prompt.md").read_text()
        section = text.split("### Jev control-plane harness (System One)", 1)[1].split("\n### ", 1)[0]
        block = re.search(r"```(?:bash|sh)\n(.*?)\n```", section, re.S).group(1)
        continuation = "set -e\n" + block + "\nprintf '%s\\n' guide-after-jev\n"

        def assert_optional_skip(mode, warning):
            env = {"USER_HOME": str(self.home), "INSTALL_GLOBAL": "false", "JEO_SKILLS_JEV": mode,
                   "JEV_API_KEY": "fixture-secret"}
            standalone = self.execute(["/bin/bash"], env, block, ROOT)
            self.assertEqual(standalone.returncode, 0, standalone.stdout + standalone.stderr)
            self.assertIn(warning, standalone.stderr)
            self.assertEqual(list(self.home.iterdir()), [])
            self.assertFalse(self.external_log.exists())

            continued = self.execute(["/bin/bash"], env, continuation, ROOT)
            self.assertEqual(continued.returncode, 0, continued.stdout + continued.stderr)
            self.assertIn(warning, continued.stderr)
            self.assertIn("guide-after-jev", continued.stdout)
            self.assertEqual(list(self.home.iterdir()), [])
            self.assertFalse(self.external_log.exists())

        for mode in ("api", "local", "ollama", "lmstudio", "systemone"):
            with self.subTest(mode=mode):
                assert_optional_skip(mode, "Jev is home-scoped")
        with self.subTest(mode="invalid"):
            assert_optional_skip("invalid", "JEO_SKILLS_JEV must be skip, api, local, ollama, lmstudio, or systemone")

    def test_config_only_lmstudio_preserves_autodetect_and_model_precedence(self):
        cases = (
            ("empty", "agy", {"JEV_LMSTUDIO_MODEL": ""}, None, ""),
            ("saved", "kimi", {"JEV_LMSTUDIO_MODEL": "saved-model"}, None, "saved-model"),
            ("explicit", "opencode", {"JEV_LMSTUDIO_MODEL": "saved-model"}, "explicit-model", "explicit-model"),
        )
        for name, agent, saved, override, expected in cases:
            with self.subTest(name=name):
                profile = f"lmstudio-{name}"
                profiles = self.home / ".agents/jev/profiles"
                profiles.mkdir(parents=True, exist_ok=True)
                (profiles / f"{profile}.env").write_text("JEV_ENABLED=false\nJEV_MODE=lmstudio\n")
                (profiles / f"{profile}.lmstudio.env").write_text(
                    "JEV_LMSTUDIO_ENDPOINT=http://127.0.0.1:1234\n"
                    + "".join(f"{key}={value}\n" for key, value in saved.items())
                )
                command = [self.node, str(ROOT / "jev/jev-plugin.mjs"), "configure",
                           "--agent", agent, "--profile", profile, "--backend", "lmstudio", "--apply"]
                if override is not None:
                    command.extend(("--model", override))
                result = self.execute(command)
                self.successful(result)
                if name == "empty":
                    enabled = self.execute([
                        self.node, str(ROOT / "jev/jev-plugin.mjs"), "enable",
                        "--agent", agent, "--profile", profile, "--apply",
                    ])
                    self.successful(enabled)
                    self.assertIn("JEV_ENABLED=true", (profiles / f"{profile}.env").read_text())

                backend = (profiles / f"{profile}.lmstudio.env").read_text()
                self.assertIn(f"JEV_LMSTUDIO_MODEL={expected}\n", backend)
                self.assertNotIn("JEV_LMSTUDIO_MODEL=mradermacher/JEV-9B-GGUF", backend)
                self.assertNotIn("JEV_LOCAL_MODEL=", backend)
                mapping = json.loads((self.home / ".agents/jev/agents.json").read_text())
                self.assertEqual(mapping[agent]["profile"], profile)
                self.assertEqual(mapping[agent]["native"], "adapter")
                self.assertEqual(mapping[agent]["scope"], "user")

    def test_setup_guide_block_configures_systemone_from_a_checkout(self):
        text = (ROOT / "setup-all-skills-prompt.md").read_text()
        section = text.split("### Jev control-plane harness (System One)", 1)[1].split("\n### ", 1)[0]
        block = re.search(r"```(?:bash|sh)\n(.*?)\n```", section, re.S).group(1)
        npx = self.bin / "npx"
        npx.write_text("#!/bin/sh\nmkdir -p \"$HOME/.agents/skills/jev-control-plane\"\nprintf 'fixture\\n' > \"$HOME/.agents/skills/jev-control-plane/SKILL.md\"\nexit 0\n")
        npx.chmod(0o700)
        result = self.execute(
            ["/bin/bash"],
            {
                "USER_HOME": str(self.home),
                "JEO_SKILLS_JEV": "systemone",
                "JEV_AGENT": "agy",
                "JEO_SKILLS_JEV_PROFILE": "guide-systemone",
                "JEV_SYSTEMONE_ENDPOINT": "http://127.0.0.1:1/v1/systemone",
                "JEV_SYSTEMONE_MODEL": "fixture-JEV-9B",
            },
            block,
            ROOT,
        )
        self.successful(result)
        profiles = self.home / ".agents/jev/profiles"
        saved = profiles / "guide-systemone.env"
        backend = profiles / "guide-systemone.systemone.env"
        self.assertEqual(saved.stat().st_mode & 0o777, 0o600)
        self.assertEqual(backend.stat().st_mode & 0o777, 0o600)
        self.assertIn("JEV_ENABLED=true", saved.read_text())
        self.assertIn("JEV_MODE=systemone", saved.read_text())
        self.assertIn("JEV_SYSTEMONE_ENDPOINT=http://127.0.0.1:1/v1/systemone", backend.read_text())
        self.assertIn("JEV_SYSTEMONE_MODEL=fixture-JEV-9B", backend.read_text())
        mapping_path = self.home / ".agents/jev/agents.json"
        self.assertTrue(mapping_path.is_file(), result.stdout + result.stderr)
        mapping = json.loads(mapping_path.read_text())
        self.assertEqual(mapping["agy"]["profile"], "guide-systemone")
        self.assertEqual(mapping["agy"]["native"], "adapter")
        self.assertEqual(mapping["agy"]["scope"], "user")
        self.assertTrue((self.home / ".agents/jev/skills.json").is_file())
        self.assertFalse(self.external_log.exists())  # no downloads, fetches, or server starts

    def test_deadlines_cover_stalled_response_bodies_not_just_headers(self):
        scenarios = [(mode, "request") for mode in ("api", "local", "ollama", "lmstudio")]
        scenarios += [(mode, "status") for mode in ("local", "ollama", "lmstudio")]
        for mode, operation in scenarios:
            with self.subTest(mode=mode, operation=operation):
                stall_path = ({"ollama": "/api/chat", "lmstudio": "/v1/chat/completions"}.get(mode, "/v1/systemone")
                              if operation == "request" else "/healthz" if mode == "local" else "/v1/models")
                with self.backend(stall_path=stall_path) as (base, requests):
                    self.config(JEV_MODE=mode, JEV_API_KEY="fixture-secret", JEV_LOCAL_MODEL="fixture-JEV-9B",
                                JEV_ENDPOINT=base + "/v1/systemone" if mode in ("api", "local") else base)
                    script = self.work / "deadline.mjs"
                    expression = ("requestJev({}, {essential: {type: 'noul', instructions: 'Keep?'}}, {timeoutMs: 100})"
                                  if operation == "request" else "jevStatus({timeoutMs: 100})")
                    script.write_text(f"import {{requestJev, jevStatus}} from {json.dumps(HARNESS.as_uri())};\n"
                                      f"console.log(JSON.stringify(await {expression}));\n")
                    result = self.execute([self.node, str(script)])
                    self.successful(result)
                    report = json.loads(result.stdout)
                    if operation == "request":
                        self.assertIn("Timeout after 100ms", report["error"])
                        self.assertIsNone(report["answers"])
                    else:
                        self.assertTrue(report["active"])
                        self.assertFalse(report["ready"])
                    self.assertTrue(any(row[1] == stall_path for row in requests))

    def test_generative_missing_choice_probabilities_fail_closed(self):
        for mode in ("ollama", "lmstudio"):
            for name, probabilities in (("missing", {}), ("no-relevant-category", {"probabilities": {"web": 0, "infrastructure": 0}})):
                with self.subTest(mode=mode, case=name):
                    content = json.dumps(probabilities)
                    response = ({"message": {"content": content}} if mode == "ollama"
                                else {"choices": [{"message": {"content": content}}]})
                    with self.backend(response=response) as (base, requests):
                        self.config(JEV_MODE=mode, JEV_ENDPOINT=base, JEV_LOCAL_MODEL="fixture-JEV-9B")
                        result = self.run_cli("route-skills", TASK)
                        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                        self.assertEqual(result.stdout, "")

    def test_lmstudio_unrelated_model_cannot_become_an_active_jev_backend(self):
        with self.backend(models=[{"id": "unrelated-model"}]) as (base, requests):
            self.config(JEV_MODE="lmstudio", JEV_ENDPOINT=base)
            status = self.run_cli("status")
            self.assertEqual(status.returncode, 3, status.stdout + status.stderr)
            self.assertTrue(json.loads(status.stdout)["active"])
            self.assertFalse(json.loads(status.stdout)["ready"])
            route = self.run_cli("route-skills", TASK)
            self.assertNotEqual(route.returncode, 0, route.stdout)
            self.assertFalse(any(row[0] == "POST" for row in requests))

    def test_mock_review_cannot_authorize_or_persist_activation(self):
        result = self.run_cli("review", "Apply a tested patch", json.dumps(PROPOSAL), "--mock")
        self.successful(result)
        self.assertEqual(json.loads(result.stdout)["verdict"], "proposal_only")
        status = self.run_cli("status")
        self.assertEqual(status.returncode, 2, status.stderr)
        self.assertFalse(json.loads(status.stdout)["active"])
        live = self.run_cli("review", TASK, json.dumps(PROPOSAL))
        self.successful(live)
        self.assertEqual(json.loads(live.stdout)["verdict"], "unavailable")
        self.assertEqual(list(self.home.iterdir()), [])

    def test_api_request_sends_model_and_criteria_and_reads_noul(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="fixture-secret")
            script = self.work / "request.mjs"
            script.write_text(f"import {{requestJev}} from {json.dumps(HARNESS.as_uri())};\n"
                              "console.log(JSON.stringify(await requestJev({task:'React'}, {"
                              "check:{type:'noul',instructions:'Does this work?'}, "
                              "family:{type:'choice',instructions:'Pick one',criteria:{web:'web'}}})));\n")
            result = self.execute([self.node, str(script)])
            self.successful(result)
            envelope = json.loads(result.stdout)
            self.assertIsNone(envelope["error"])
            self.assertIn("check", envelope["answers"])
            self.assertIn("backend", envelope)
            posted = requests[-1][3]
            self.assertEqual(posted["model"], "jev-latest")
            self.assertEqual(posted["questions"]["family"]["criteria"], {"web": "web"})
            self.assertNotIn("options", posted["questions"]["family"])

    def test_typesafe_api_accepts_official_typed_answers_and_binds_questions(self):
        response = {
            "model": "fixture-JEV-9B",
            "answers": {
                "check": {"type": "noul", "noul": .81},
                "family": {"type": "choice", "choice": "web",
                            "probabilities": {"web": .7000001, "infrastructure": .2999999},
                            "confidence": .87},
            },
            "usage": {"input_tokens": 2, "output_tokens": 3},
        }
        with self.backend(response=response) as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="fixture-secret")
            script = self.work / "typed-response.mjs"
            script.write_text(f"import {{requestJev}} from {json.dumps(HARNESS.as_uri())};\n"
                              "console.log(JSON.stringify(await requestJev({task:'React'}, {"
                              "check:{type:'noul',instructions:'Does this work?'}, "
                              "family:{type:'choice',instructions:'Pick one',criteria:{web:'web',infrastructure:'infra'}}})));\n")
            result = self.execute([self.node, str(script)])
            self.successful(result)
            envelope = json.loads(result.stdout)
            self.assertIsNone(envelope["error"])
            self.assertEqual(envelope["source"], "api")
            self.assertEqual(envelope["backend"]["kind"], "api")
            self.assertEqual(envelope["model"], "fixture-JEV-9B")
            self.assertEqual(envelope["answers"]["check"]["probability"], .81)
            self.assertEqual(envelope["answers"]["check"]["answer"], "yes")
            self.assertEqual(envelope["answers"]["family"]["choice"], "web")
            self.assertAlmostEqual(sum(envelope["answers"]["family"]["probabilities"].values()), 1.0, places=6)
            self.assertEqual(envelope["answers"]["family"]["confidence"], .87)
            self.assertEqual(envelope["usage"], {"input_tokens": 2, "output_tokens": 3})
            posted = requests[-1][3]
            self.assertEqual(posted["model"], "jev-latest")
            self.assertEqual(posted["questions"]["family"]["criteria"], {"web": "web", "infrastructure": "infra"})
            self.assertNotIn("options", posted["questions"]["family"])

    def test_typesafe_api_rejects_noncanonical_answer_shapes(self):
        valid = {
            "model": "fixture-JEV-9B",
            "answers": {
                "check": {"type": "noul", "noul": .81},
                "family": {"type": "choice", "choice": "web",
                            "probabilities": {"web": .7, "infrastructure": .3}, "confidence": .8},
            },
            "usage": {"input_tokens": 2, "output_tokens": 3},
        }

        def altered(change):
            payload = json.loads(json.dumps(valid))
            change(payload)
            return payload

        cases = (
            ("missing-model", altered(lambda p: p.pop("model")), None),
            ("wrong-model-type", altered(lambda p: p.__setitem__("model", 7)), None),
            ("missing-answers", altered(lambda p: p.pop("answers")), None),
            ("wrong-answers-type", altered(lambda p: p.__setitem__("answers", [])), None),
            ("missing-usage", altered(lambda p: p.pop("usage")), None),
            ("wrong-usage-type", altered(lambda p: p.__setitem__("usage", [])), None),
            ("noul-wrong-type", altered(lambda p: p["answers"]["check"].__setitem__("type", "choice")), None),
            ("noul-raw-numeric", altered(lambda p: p["answers"].__setitem__("check", .81)), None),
            ("noul-legacy-alias", altered(lambda p: p["answers"].__setitem__("check", {"probability": .81})), None),
            ("choice-array", altered(lambda p: p["answers"]["family"].__setitem__("choice", ["web"])), None),
            ("answers-unrequested-id", altered(lambda p: p["answers"].__setitem__("rogue", {"type": "noul", "noul": .5})), None),
            ("choice-unknown-probability-key", altered(lambda p: p["answers"]["family"]["probabilities"].__setitem__("other", 0.0)), None),
            ("choice-probabilities-not-one", altered(lambda p: p["answers"]["family"].__setitem__("probabilities", {"web": .6, "infrastructure": .3})), None),
            ("choice-confidence-negative", altered(lambda p: p["answers"]["family"].__setitem__("confidence", -.1)), None),
            ("choice-confidence-too-large", altered(lambda p: p["answers"]["family"].__setitem__("confidence", 1.1)), None),
            ("nan-probability", None, b'{"model":"fixture-JEV-9B","answers":{"check":{"type":"noul","noul":NaN},"family":{"type":"choice","choice":"web","probabilities":{"web":0.7,"infrastructure":0.3},"confidence":0.8}},"usage":{"input_tokens":2,"output_tokens":3}}'),
        )
        for name, response, raw in cases:
            with self.subTest(case=name):
                with self.backend(response=response, raw=raw) as (base, requests):
                    self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="fixture-secret")
                    script = self.work / f"malformed-{name}.mjs"
                    script.write_text(f"import {{requestJev}} from {json.dumps(HARNESS.as_uri())};\n"
                                      "console.log(JSON.stringify(await requestJev({task:'React'}, {"
                                      "check:{type:'noul',instructions:'Does this work?'}, "
                                      "family:{type:'choice',instructions:'Pick one',criteria:{web:'web',infrastructure:'infra'}}})));\n")
                    result = self.execute([self.node, str(script)])
                    self.successful(result)
                    envelope = json.loads(result.stdout)
                    self.assertIsNone(envelope["answers"])
                    self.assertEqual(envelope["source"], "api")
                    self.assertIn("api:", envelope["error"])
                    self.assertGreaterEqual(len(requests), 1)

    def test_malformed_typesafe_response_cannot_authorize_or_rank(self):
        response = {"model": "fixture-JEV-9B", "answers": {"addresses_task": {"type": "noul", "noul": .99}},
                    "usage": {"input_tokens": 1, "output_tokens": 1}}
        with self.backend(response=response) as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="fixture-secret")
            review = self.run_cli("review", TASK, json.dumps(PROPOSAL))
            self.successful(review)
            review_report = json.loads(review.stdout)
            self.assertEqual(review_report["verdict"], "unavailable")
            self.assertEqual(review_report["backend"]["kind"], "api")
            self.assertNotEqual(review_report["verdict"], "permit")
            route = self.run_cli("route-skills", TASK)
            self.assertNotEqual(route.returncode, 0, route.stdout)
            self.assertEqual(route.stdout, "")
            self.assertGreaterEqual(len(requests), 2)

    def test_driver_local_keeps_explicit_legacy_answer_aliases(self):
        response = {"model": "fixture-JEV-9B", "answers": {
            "check": {"probability": .81},
            "family": {"choice": ["web"], "probabilities": {"web": .7, "infrastructure": .3}},
        }}
        with self.backend(response=response) as (base, requests):
            self.config(JEV_MODE="local", JEV_ENDPOINT=base + "/v1/systemone", JEV_LOCAL_MODEL="fixture-JEV-9B")
            script = self.work / "legacy-local-response.mjs"
            script.write_text(f"import {{requestJev}} from {json.dumps(HARNESS.as_uri())};\n"
                              "console.log(JSON.stringify(await requestJev({task:'React'}, {"
                              "check:{type:'noul',instructions:'Does this work?'}, "
                              "family:{type:'choice',instructions:'Pick one',criteria:{web:'web',infrastructure:'infra'}}})));\n")
            result = self.execute([self.node, str(script)])
            self.successful(result)
            envelope = json.loads(result.stdout)
            self.assertIsNone(envelope["error"])
            self.assertEqual(envelope["answers"]["check"]["probability"], .81)
            self.assertEqual(envelope["answers"]["family"]["choice"], ["web"])
            self.assertEqual(envelope["source"], "local")
            self.assertGreaterEqual(len(requests), 1)

        with self.backend() as (base, requests):
            self.config(JEV_MODE="local", JEV_ENDPOINT=base + "/v1/systemone", JEV_LOCAL_MODEL="fixture-JEV-9B")
            script = self.work / "legacy-local-producer.mjs"
            script.write_text(f"import {{requestJev}} from {json.dumps(HARNESS.as_uri())};\n"
                              "console.log(JSON.stringify(await requestJev({task:'React'}, {"
                              "check:{type:'noul',instructions:'Does this work?'}, "
                              "family:{type:'choice',instructions:'Pick one',criteria:{web:'web',infrastructure:'infra'}}})));\n")
            result = self.execute([self.node, str(script)])
            self.successful(result)
            envelope = json.loads(result.stdout)
            self.assertIsNone(envelope["error"])
            self.assertEqual(envelope["answers"]["family"]["choice"], ["web"])
            self.assertEqual(envelope["answers"]["check"]["probability"], .94)
            posted = requests[-1][3]
            self.assertEqual(posted["questions"]["family"]["options"], ["web", "infrastructure"])
            self.assertNotIn("criteria", posted["questions"]["family"])

    def test_per_operation_backend_keys_resolve_independently(self):
        with self.backend() as (base, requests):
            self.write_profile(base={"JEV_MODE": "api", "JEV_ROUTE_SKILLS_BACKEND": "local",
                                     "JEV_PRUNE_CONTEXT_BACKEND": "api", "JEV_REVIEW_BACKEND": "ollama"},
                              kinds={"api": {"JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "key"},
                                     "local": {"JEV_LOCAL_ENDPOINT": base + "/v1/systemone"},
                                     "ollama": {"JEV_OLLAMA_ENDPOINT": base, "JEV_OLLAMA_MODEL": "fixture-JEV-9B"}})
            env = {"JEV_PROFILE": "fixture"}
            route = self.run_cli("route-skills", TASK, env=env)
            self.successful(route)
            prune = self.run_cli("prune-context", env=env, input=json.dumps({"id": "a", "text": "keep"}))
            self.successful(prune)
            review = self.run_cli("review", TASK, json.dumps(PROPOSAL), env=env)
            self.successful(review)
            kinds = [row[3] and row[3].get("model") for row in requests if row[0] == "POST"]
            self.assertGreaterEqual(len(kinds), 3)
            self.assertEqual(json.loads(route.stdout)["backend"]["kind"], "local")
            self.assertEqual(json.loads(review.stdout)["backend"]["kind"], "ollama")

    def test_route_uses_operation_backend_when_unreferenced_default_is_unconfigured(self):
        with self.backend() as (local, local_requests):
            with self.backend() as (foreign, foreign_requests):
                self.write_profile("host-local", base={"JEV_MODE": "api", "JEV_ROUTE_SKILLS_BACKEND": "local"},
                                   kinds={"local": {"JEV_LOCAL_ENDPOINT": local + "/v1/systemone"}})
                self.write_profile("host-api", kinds={"api": {"JEV_API_ENDPOINT": foreign + "/v1/systemone",
                                                                 "JEV_API_KEY": "foreign-key"}})
                routed = self.run_cli("--profile", "host-local", "route-skills", "--top-k", "1", TASK,
                                      env={"JEV_PROFILE": "host-api", "JEV_API_ENDPOINT": foreign + "/v1/systemone",
                                           "JEV_API_KEY": "foreign-key"})
                self.successful(routed)
                self.assertEqual(json.loads(routed.stdout)["backend"]["kind"], "local")
                self.assertTrue(any(row[0] == "POST" for row in local_requests))
                self.assertFalse(any(row[0] == "POST" for row in foreign_requests))

    def test_base_profile_read_error_is_not_disabled_or_missing(self):
        with self.backend() as (base, requests):
            self.write_profile("disabled", base={"JEV_ENABLED": "false"})
            self.write_profile("unreadable", kinds={"api": {
                "JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "fixture-key"}})
            profile = self.home / ".agents/jev/profiles/unreadable.env"
            profile.unlink()
            profile.mkdir()  # Reading a directory fails even when tests run as root.
            for name, expected in (("unreadable", 3), ("missing", 2), ("disabled", 2)):
                with self.subTest(profile=name):
                    status = self.run_cli("--profile", name, "status", "--operation", "route-skills")
                    self.assertEqual(status.returncode, expected, status.stdout + status.stderr)
                    if name == "unreadable":
                        self.assertIn("Cannot read Jev configuration", status.stdout + status.stderr)
                    self.assertEqual(requests, [])

    def test_unreadable_backend_profile_aborts_before_network(self):
        with self.backend() as (local, requests):
            self.write_profile(base={"JEV_MODE": "local"},
                               kinds={"local": {"JEV_LOCAL_ENDPOINT": local + "/v1/systemone"}})
            (self.home / ".agents/jev/profiles/fixture.api.env").mkdir()
            status = self.run_cli("--profile", "fixture", "status", "--operation", "route-skills")
            self.assertEqual(status.returncode, 3, status.stdout + status.stderr)
            routed = self.run_cli("--profile", "fixture", "route-skills", TASK)
            self.assertEqual(routed.returncode, 1, routed.stdout + routed.stderr)
            self.assertIn("Cannot read Jev configuration", routed.stderr)
            self.assertEqual(routed.stdout, "")
            self.assertEqual(requests, [])

    def test_route_fallback_never_contacts_another_backend_without_allowlist(self):
        with self.backend() as (hosted, requests):
            kinds = {"local": {"JEV_LOCAL_ENDPOINT": "http://127.0.0.1:1/v1/systemone"},
                     "api": {"JEV_API_ENDPOINT": hosted + "/v1/systemone", "JEV_API_KEY": "fixture-key"}}
            self.write_profile(base={"JEV_MODE": "local"}, kinds=kinds)
            denied = self.run_cli("--profile", "fixture", "route-skills", TASK)
            self.assertNotEqual(denied.returncode, 0, denied.stdout)
            self.assertEqual(denied.stdout, "")
            self.assertFalse(any(row[0] == "POST" for row in requests))
            self.write_profile(base={"JEV_MODE": "local", "JEV_ROUTE_SKILLS_FALLBACK": "api"}, kinds=kinds)
            allowed = self.run_cli("--profile", "fixture", "route-skills", "--top-k", "1", TASK)
            self.successful(allowed)
            self.assertEqual(json.loads(allowed.stdout)["backend"]["kind"], "api")
            self.assertTrue(any(row[0] == "POST" for row in requests))

    def test_fallback_follows_allow_list_order_and_reports_attempted(self):
        with self.backend() as (base, requests):
            offline = "http://127.0.0.1:1/v1/systemone"
            self.write_profile(base={"JEV_MODE": "local", "JEV_REVIEW_BACKEND": "local",
                                     "JEV_REVIEW_FALLBACK": "ollama,api"},
                              kinds={"local": {"JEV_LOCAL_ENDPOINT": offline},
                                     "ollama": {"JEV_OLLAMA_ENDPOINT": offline},
                                     "api": {"JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "key"}})
            result = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
            self.successful(result)
            report = json.loads(result.stdout)
            self.assertEqual(report["backend"]["kind"], "api")
            self.assertEqual(report["attempted"], ["local", "ollama", "api"])

    def test_unavailable_primary_without_fallback_is_unavailable(self):
        offline = "http://127.0.0.1:1/v1/systemone"
        self.write_profile(base={"JEV_MODE": "local", "JEV_REVIEW_BACKEND": "local"},
                           kinds={"local": {"JEV_LOCAL_ENDPOINT": offline}})
        result = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
        self.successful(result)
        report = json.loads(result.stdout)
        self.assertEqual(report["verdict"], "unavailable")
        self.assertEqual(report["attempted"], ["local"])

    def systemone_profile(self, base, **extra):
        settings = {"JEV_SYSTEMONE_ENDPOINT": base + "/v1/systemone", "JEV_SYSTEMONE_DRIVER": "typesafe",
                    "JEV_SYSTEMONE_MODEL": "fixture-JEV-9B", **extra}
        self.write_profile(base={"JEV_MODE": "systemone", "JEV_REVIEW_BACKEND": "systemone"}, kinds={"systemone": settings})
        return settings

    def test_permit_requires_matching_validated_model_attestation(self):
        with self.backend() as (base, requests):
            self.systemone_profile(base)
            unvalidated = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
            self.successful(unvalidated)
            report = json.loads(unvalidated.stdout)
            self.assertEqual(report["verdict"], "proposal_only")
            self.assertIsNone(report["backend"]["attestation"])
            self.systemone_profile(base, JEV_SYSTEMONE_VALIDATED_MODEL="fixture-JEV-9B")
            validated = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
            self.successful(validated)
            report = json.loads(validated.stdout)
            self.assertEqual(report["verdict"], "permit")
            self.assertEqual(report["backend"]["tier"], "validated")
            self.assertTrue(report["backend"]["attestation"]["eligible"])

    def test_stale_attestation_downgrades_to_proposal_only(self):
        with self.backend() as (base, requests):
            self.systemone_profile(base, JEV_SYSTEMONE_VALIDATED_MODEL="other-model")
            result = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
            self.successful(result)
            report = json.loads(result.stdout)
            self.assertEqual(report["verdict"], "proposal_only")
            self.assertFalse(report["backend"]["attestation"]["matched"])
            self.assertEqual(report["backend"]["attestation"]["state"], "stale")
            self.assertIn("attestation stale", report["reason"])

    def test_generative_and_local_attestation_never_validates(self):
        with self.backend(models=[{"id": "fixture-JEV-9B"}]) as (base, requests):
            cases = (("ollama", {"JEV_OLLAMA_ENDPOINT": base, "JEV_OLLAMA_MODEL": "fixture-JEV-9B",
                                 "JEV_OLLAMA_VALIDATED_MODEL": "fixture-JEV-9B"}),
                     ("lmstudio", {"JEV_LMSTUDIO_ENDPOINT": base, "JEV_LMSTUDIO_MODEL": "fixture-JEV-9B",
                                   "JEV_LMSTUDIO_VALIDATED_MODEL": "fixture-JEV-9B"}),
                     ("local", {"JEV_LOCAL_ENDPOINT": base + "/v1/systemone", "JEV_LOCAL_MODEL": "fixture-JEV-9B",
                                "JEV_LOCAL_VALIDATED_MODEL": "fixture-JEV-9B"}))
            for kind, settings in cases:
                with self.subTest(kind=kind):
                    self.write_profile(base={"JEV_MODE": kind, "JEV_REVIEW_BACKEND": kind}, kinds={kind: settings})
                    result = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
                    self.successful(result)
                    report = json.loads(result.stdout)
                    self.assertEqual(report["verdict"], "proposal_only", report)
                    self.assertEqual(report["backend"]["tier"], "unvalidated")
                    self.assertFalse(report["backend"]["attestation"]["eligible"])
                    self.assertEqual(report["backend"]["attestation"]["state"], "ineligible")
                    status = self.run_cli("status", "--operation", "review", env={"JEV_PROFILE": "fixture"})
                    self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
                    entry = json.loads(status.stdout)["backends"][kind]
                    self.assertEqual(entry["tier"], "unvalidated")
                    self.assertFalse(entry["attestation"]["eligible"])

    def test_receipt_v2_binds_backend_model_tier(self):
        with self.backend() as (base, requests):
            self.systemone_profile(base, JEV_SYSTEMONE_VALIDATED_MODEL="fixture-JEV-9B")
            first = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
            self.successful(first)
            report = json.loads(first.stdout)
            self.assertEqual(report["receiptVersion"], 2)
            self.assertEqual(report["backend"]["tier"], "validated")
            self.assertEqual(len(report["receipt"]), 64)
            self.systemone_profile(base, JEV_SYSTEMONE_MODEL="fixture-other", JEV_SYSTEMONE_VALIDATED_MODEL="fixture-other")
            second = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
            self.successful(second)
            self.assertNotEqual(report["receipt"], json.loads(second.stdout)["receipt"])

    def test_selection_strategy_sharded_when_cap_fits_else_shortlist(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="local", JEV_ENDPOINT=base + "/v1/systemone")
            sharded = self.run_cli("route-skills", "--top-k", "1", TASK)
            self.successful(sharded)
            self.assertEqual(json.loads(sharded.stdout)["selection"]["strategy"], "sharded")
            large = self.work / "large-catalog.json"
            entries = [{"name": f"skill-{i}", "category": "web" if i % 3 == 0 else "infrastructure" if i % 3 == 1 else "research",
                        "description": f"Skill {i} for general task work."} for i in range(70)]
            large.write_text(json.dumps({"categories": {"web": {}, "infrastructure": {}, "research": {}}, "skills": entries}))
            result = self.run_cli("route-skills", "--top-k", "1", "generic task",
                                  env={"JEV_CATALOG_PATH": str(large)})
            self.successful(result)
            self.assertEqual(json.loads(result.stdout)["selection"]["strategy"], "shortlist")

    def test_gate_and_fits_thresholds_yield_empty_topk_with_registry_fallback(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="key")
            gated = self.run_cli("route-skills", "plain prose only")
            self.successful(gated)
            gated_report = json.loads(gated.stdout)
            self.assertEqual(gated_report["topK"], [])
            self.assertEqual(gated_report["selection"]["reason"], "gate")
            self.assertIn("publicRegistryFallback", gated_report)
            fits = self.run_cli("route-skills", "unmatched astronomy task")
            self.successful(fits)
            fits_report = json.loads(fits.stdout)
            self.assertEqual(fits_report["topK"], [])
            self.assertEqual(fits_report["selection"]["reason"], "fits")
            self.assertIn("publicRegistryFallback", fits_report)

    def test_routing_field_from_model_policies_advisory(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="key")
            result = self.run_cli("route-skills", "--top-k", "1", TASK)
            self.successful(result)
            report = json.loads(result.stdout)
            self.assertTrue(report["routing"])
            route = report["routing"][0]
            self.assertEqual(route["skill"], report["topK"][0]["name"])
            self.assertEqual(route["policy"]["fallback"], "next")
            self.assertIn("/", route["chosen"])
            self.assertEqual(route["provenance"]["backend"]["kind"], "api")

    def test_status_chain_readiness_exit_codes(self):
        with self.backend() as (base, requests):
            offline = "http://127.0.0.1:1/v1/systemone"
            self.write_profile(base={"JEV_MODE": "api", "JEV_REVIEW_BACKEND": "api", "JEV_REVIEW_FALLBACK": "local"},
                               kinds={"api": {"JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "key"},
                                      "local": {"JEV_LOCAL_ENDPOINT": offline}})
            healthy_primary = self.run_cli("status", "--operation", "review", env={"JEV_PROFILE": "fixture"})
            self.assertEqual(healthy_primary.returncode, 0, healthy_primary.stderr)
            self.assertTrue(json.loads(healthy_primary.stdout)["policies"]["review"]["usable"])
            self.write_profile(base={"JEV_MODE": "local", "JEV_REVIEW_BACKEND": "local", "JEV_REVIEW_FALLBACK": "api"},
                               kinds={"local": {"JEV_LOCAL_ENDPOINT": offline},
                                      "api": {"JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "key"}})
            fallback_status = self.run_cli("status", "--operation", "review", env={"JEV_PROFILE": "fixture"})
            self.assertEqual(fallback_status.returncode, 0, fallback_status.stderr)
            live = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
            self.successful(live)
            live_report = json.loads(live.stdout)
            self.assertEqual(live_report["backend"]["kind"], "api")
            self.assertEqual(live_report["attempted"], ["local", "api"])
            self.write_profile(base={"JEV_MODE": "local", "JEV_REVIEW_BACKEND": "local"},
                               kinds={"local": {"JEV_LOCAL_ENDPOINT": offline}})
            unavailable = self.run_cli("status", "--operation", "review", env={"JEV_PROFILE": "fixture"})
            self.assertEqual(unavailable.returncode, 3)
            dead = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
            self.successful(dead)
            self.assertEqual(json.loads(dead.stdout)["verdict"], "unavailable")

    def vllm_assets(self):
        head = self.work / "decision_head.json"
        calibration = self.work / "calibration.json"
        head.write_text(json.dumps({"slots": {"ranges": {"noul": [0, 2], "score": [2, 8], "choice": [8, 24]}},
                                    "verbalizer_ids": list(range(1000, 1024)), "bias": [0.0] * 24}))
        calibration.write_text(json.dumps({"per_kind": {"noul": 1.0, "score": 1.0, "choice": 1.0}}))
        return {"JEV_SYSTEMONE_HEAD_JSON": str(head), "JEV_SYSTEMONE_CALIBRATION_JSON": str(calibration)}

    def test_systemone_decide_and_vllm_drivers_normalize_probabilities(self):
        with self.backend() as (base, requests):
            for driver, expected_path in (("decide", "/v1/decide"), ("vllm-jev-decision", "/v1/completions")):
                with self.subTest(driver=driver):
                    settings = {"JEV_SYSTEMONE_ENDPOINT": base, "JEV_SYSTEMONE_DRIVER": driver,
                                "JEV_SYSTEMONE_MODEL": "fixture-JEV-9B", **self.vllm_assets()}
                    self.write_profile(base={"JEV_MODE": "systemone", "JEV_REVIEW_BACKEND": "systemone"},
                                       kinds={"systemone": settings})
                    result = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
                    self.successful(result)
                    report = json.loads(result.stdout)
                    self.assertEqual(report["backend"]["driver"], driver)
                    self.assertIsNotNone(report["review"])
                    posts = [row for row in requests if row[0] == "POST" and row[1] == expected_path]
                    self.assertTrue(posts)
                    if driver == "decide":
                        self.assertEqual(posts[-1][3]["thinking"], "off")
                    else:
                        wire = posts[-1][3]
                        self.assertEqual(wire["max_tokens"], 1)
                        self.assertEqual(len(wire["allowed_token_ids"]), 2)
                        self.assertEqual({k: wire[k] for k in ("temperature", "top_p", "top_k", "min_p", "repetition_penalty")},
                                         {"temperature": 1.0, "top_p": 1.0, "top_k": 0, "min_p": 0.0, "repetition_penalty": 1.0})
                        self.assertFalse(wire["add_special_tokens"])
                        self.assertTrue(wire["return_tokens_as_token_ids"])
                    status = self.run_cli("status", "--operation", "review", env={"JEV_PROFILE": "fixture"})
                    self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
                    requests.clear()

    def test_systemone_typesafe_status_probes_sibling_models_with_auth(self):
        with self.backend() as (base, requests):
            settings = {"JEV_SYSTEMONE_ENDPOINT": base + "/gateway/v1/systemone", "JEV_SYSTEMONE_DRIVER": "typesafe",
                        "JEV_SYSTEMONE_MODEL": "fixture-JEV-9B", "JEV_SYSTEMONE_API_KEY": "gateway-secret"}
            self.write_profile(base={"JEV_MODE": "systemone"}, kinds={"systemone": settings})
            status = self.run_cli("status", "--operation", "review", env={"JEV_PROFILE": "fixture"})
            self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
            report = json.loads(status.stdout)
            self.assertEqual(report["backends"]["systemone"]["state"], "ready")
            probes = [row for row in requests if row[0] == "GET"]
            self.assertEqual([row[1] for row in probes], ["/gateway/v1/models"])
            self.assertEqual(probes[0][2].get("Authorization"), "Bearer gateway-secret")

    def test_vllm_missing_option_logprob_is_unavailable(self):
        def drop_second(allowed):
            return {f"token_id:{token_id}": 0.0 for token_id in allowed[:1]}
        with self.backend(completions_scores=drop_second) as (base, requests):
            settings = {"JEV_SYSTEMONE_ENDPOINT": base, "JEV_SYSTEMONE_DRIVER": "vllm-jev-decision",
                        "JEV_SYSTEMONE_MODEL": "fixture-JEV-9B", "JEV_SYSTEMONE_VALIDATED_MODEL": "fixture-JEV-9B",
                        **self.vllm_assets()}
            self.write_profile(base={"JEV_MODE": "systemone", "JEV_REVIEW_BACKEND": "systemone"}, kinds={"systemone": settings})
            result = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
            self.successful(result)
            report = json.loads(result.stdout)
            self.assertEqual(report["verdict"], "unavailable")
            self.assertIn("no logprob for token id", report["reason"])

    def test_oversized_review_is_rejected_before_io_and_only_explicit_fallback_may_take_it(self):
        big = {"patch": "x" * 7000, "evidence": "focused test passed"}
        with self.backend() as (base, requests):
            settings = {"JEV_SYSTEMONE_ENDPOINT": base, "JEV_SYSTEMONE_DRIVER": "decide",
                        "JEV_SYSTEMONE_MODEL": "fixture-JEV-9B", "JEV_SYSTEMONE_VALIDATED_MODEL": "fixture-JEV-9B"}
            self.write_profile(base={"JEV_MODE": "systemone", "JEV_REVIEW_BACKEND": "systemone"}, kinds={"systemone": settings})
            result = self.run_cli("review", TASK, json.dumps(big), env={"JEV_PROFILE": "fixture"})
            self.successful(result)
            report = json.loads(result.stdout)
            self.assertEqual(report["verdict"], "unavailable")
            self.assertIn("state too large for systemone/decide", report["reason"])
            self.assertIn("input was not trimmed", report["reason"])
            self.assertEqual([row for row in requests if row[0] == "POST"], [])
            self.write_profile(base={"JEV_MODE": "systemone", "JEV_REVIEW_BACKEND": "systemone", "JEV_REVIEW_FALLBACK": "api"},
                               kinds={"systemone": settings, "api": {"JEV_API_ENDPOINT": base + "/v1/systemone", "JEV_API_KEY": "key"}})
            routed = self.run_cli("review", TASK, json.dumps(big), env={"JEV_PROFILE": "fixture"})
            self.successful(routed)
            report = json.loads(routed.stdout)
            self.assertEqual(report["backend"]["kind"], "api")
            self.assertEqual(report["attempted"], ["systemone", "api"])
            self.assertEqual(report["verdict"], "proposal_only")
            posted = [row[3] for row in requests if row[0] == "POST" and row[1] == "/v1/systemone"]
            self.assertEqual(len(posted), 1)
            self.assertEqual(posted[0]["state"]["proposal"]["patch"], big["patch"])

    def test_attested_backend_without_served_model_cannot_permit(self):
        favorable = {"model": "", "usage": {"input_tokens": 1, "output_tokens": 1}, "answers": {key: {"type": "noul", "noul": value}
                                              for key, value in FAVORABLE.items()}}
        with self.backend(response=favorable) as (base, requests):
            self.systemone_profile(base, JEV_SYSTEMONE_VALIDATED_MODEL="fixture-JEV-9B")
            result = self.run_cli("review", TASK, json.dumps(PROPOSAL), env={"JEV_PROFILE": "fixture"})
            self.successful(result)
            report = json.loads(result.stdout)
            self.assertEqual(report["verdict"], "proposal_only")
            self.assertEqual(report["backend"]["tier"], "unvalidated")
            self.assertIsNone(report["backend"]["model"])
            self.assertFalse(report["backend"]["attestation"]["matched"])

    def test_smoke_never_permits_even_when_attested(self):
        with self.backend() as (base, requests):
            self.systemone_profile(base, JEV_SYSTEMONE_VALIDATED_MODEL="fixture-JEV-9B")
            live = self.run_cli("review", "Repair React performance", json.dumps({"patch": "fix render", "evidence": "focused test passed"}),
                                env={"JEV_PROFILE": "fixture"})
            self.successful(live)
            self.assertEqual(json.loads(live.stdout)["verdict"], "permit")
            smoke = self.run_cli("smoke", "--task", TASK, env={"JEV_PROFILE": "fixture"})
            self.successful(smoke)
            rows = [json.loads(line) for line in smoke.stdout.splitlines() if line.startswith("{")]
            review_rows = [row for row in rows if row["op"] == "review"]
            self.assertEqual(len(review_rows), 1)
            self.assertEqual(review_rows[0]["verdict"], "proposal_only")
            self.assertEqual(review_rows[0]["liveVerdict"], "permit")
            self.assertNotIn('"verdict": "permit"', smoke.stdout)
            self.assertIn("never authorizes", smoke.stdout)

    def test_per_question_drivers_scope_fit_state_to_the_named_candidate(self):
        with self.backend() as (base, requests):
            self.write_profile(base={"JEV_MODE": "systemone", "JEV_ROUTE_SKILLS_BACKEND": "systemone"},
                               kinds={"systemone": {"JEV_SYSTEMONE_ENDPOINT": base, "JEV_SYSTEMONE_DRIVER": "decide",
                                                     "JEV_SYSTEMONE_MODEL": "fixture-JEV-9B"}})
            result = self.run_cli("route-skills", "--top-k", "1", TASK, env={"JEV_PROFILE": "fixture"})
            self.successful(result)
            self.assertTrue(json.loads(result.stdout)["topK"])
            decides = [row[3] for row in requests if row[0] == "POST" and row[1] == "/v1/decide"]
            self.assertTrue(decides)
            fit_requests = [body for body in decides if "genuinely do what" in body["question"]]
            self.assertTrue(fit_requests)
            for body in fit_requests:
                candidates = body["state"]["candidates"]
                self.assertEqual(len(candidates), 1)
                self.assertIn(f"`{candidates[0]['name']}`", body["question"])
            which_requests = [body for body in decides if body["kind"] == "choice" and "candidate skills" in body["question"]]
            self.assertTrue(all(len(body["state"]["candidates"]) > 1 for body in which_requests))
            for body in decides:
                self.assertLessEqual(len(json.dumps(body["state"])), 3000)
        with self.backend() as (base, requests):
            self.config(JEV_MODE="local", JEV_ENDPOINT=base + "/v1/systemone")
            result = self.run_cli("route-skills", "--top-k", "1", TASK)
            self.successful(result)
            posts = [row[3] for row in requests if row[0] == "POST" and row[1] == "/v1/systemone"]
            self.assertGreater(len(posts), 1)
            for body in posts:
                names = {c["name"] for c in body["state"].get("candidates", [])}
                for identifier in body["questions"]:
                    if identifier.startswith("fits::"):
                        self.assertEqual(names, {identifier.split("::", 1)[1]})

    def test_sharded_gate_is_evaluated_once_and_enforced(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="key")
            result = self.run_cli("route-skills", "--top-k", "1", TASK)
            self.successful(result)
            report = json.loads(result.stdout)
            self.assertEqual(report["selection"]["strategy"], "sharded")
            posts = [row[3] for row in requests if row[0] == "POST" and row[1] == "/v1/systemone"]
            gate_posts = [body for body in posts if any(k.startswith("gate::") for k in body["questions"])]
            self.assertEqual(len(gate_posts), 1)
            self.assertTrue(any(k.startswith("shard::") for k in gate_posts[0]["questions"]))
            self.assertGreaterEqual(report["selection"]["gate"]["value"], 0.30)

    def test_systemone_status_fails_closed_on_stalled_or_malformed_discovery(self):
        for driver, stall_path in (("typesafe", "/v1/models"), ("decide", "/v1/decide/info")):
            with self.subTest(driver=driver, case="stalled"):
                with self.backend(stall_path=stall_path) as (base, requests):
                    endpoint = base + "/v1/systemone" if driver == "typesafe" else base
                    self.write_profile(base={"JEV_MODE": "systemone"},
                                       kinds={"systemone": {"JEV_SYSTEMONE_ENDPOINT": endpoint, "JEV_SYSTEMONE_DRIVER": driver,
                                                             "JEV_SYSTEMONE_MODEL": "fixture-JEV-9B"}})
                    script = self.work / f"stall-{driver}.mjs"
                    script.write_text(f"import {{jevStatus}} from {json.dumps(HARNESS.as_uri())};\n"
                                      "console.log(JSON.stringify(await jevStatus({timeoutMs: 100, operation: 'review'})));\n")
                    result = self.execute([self.node, str(script)], {"JEV_PROFILE": "fixture"})
                    self.successful(result)
                    report = json.loads(result.stdout)
                    self.assertFalse(report["ready"])
                    self.assertEqual(report["backends"]["systemone"]["state"], "warming")
                    self.assertTrue(any(row[1] == stall_path for row in requests))
        with self.subTest(driver="typesafe", case="malformed"):
            with self.backend(discovery_raw=b"not json") as (base, requests):
                self.write_profile(base={"JEV_MODE": "systemone"},
                                   kinds={"systemone": {"JEV_SYSTEMONE_ENDPOINT": base + "/v1/systemone", "JEV_SYSTEMONE_DRIVER": "typesafe",
                                                         "JEV_SYSTEMONE_MODEL": "fixture-JEV-9B"}})
                status = self.run_cli("status", "--operation", "review", env={"JEV_PROFILE": "fixture"})
                self.assertEqual(status.returncode, 3, status.stdout + status.stderr)
                self.assertEqual(json.loads(status.stdout)["backends"]["systemone"]["state"], "unavailable")

    def test_local_prune_batches_are_bounded_by_server_state_limit(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="local", JEV_ENDPOINT=base + "/v1/systemone")
            filler = "x" * 1500
            blocks = [{"id": f"noise-{i}", "text": f"drop {filler}"} for i in range(6)]
            blocks.append({"id": "far-essential", "text": "0.97 essential decision at the end"})
            blocks.append({"id": "oversized", "text": "0.98 " + "y" * 7000})
            result = self.run_cli("prune-context", input="\n".join(json.dumps(block) for block in blocks))
            self.successful(result)
            verdicts = [json.loads(line) for line in result.stdout.splitlines()]
            self.assertEqual([v["id"] for v in verdicts], [b["id"] for b in blocks])
            self.assertEqual([v["verdict"] for v in verdicts[:6]], ["drop"] * 6)
            self.assertEqual(verdicts[6]["verdict"], "keep")
            self.assertEqual(verdicts[7]["verdict"], "keep")
            self.assertIn("preserved unjudged", verdicts[7]["reason"])
            posts = [row for row in requests if row[0] == "POST" and row[1] == "/v1/systemone"]
            self.assertGreater(len(posts), 1)
            for row in posts:
                self.assertLessEqual(len(json.dumps({"blocks": row[3]["state"]["blocks"]})), 6000)
            judged_ids = [block["id"] for row in posts for block in row[3]["state"]["blocks"]]
            self.assertEqual(sorted(judged_ids), sorted(b["id"] for b in blocks[:7]))
            for row in posts:
                self.assertEqual(list(row[3]["questions"]), [f"essential::{i}" for i in range(len(row[3]["state"]["blocks"]))])

    def test_route_skills_model_override_reaches_every_stage(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="key")
            result = self.run_cli("route-skills", "--top-k", "1", "--model", "jev-1.13.0", TASK)
            self.successful(result)
            report = json.loads(result.stdout)
            self.assertTrue(report["topK"])
            posts = [row for row in requests if row[0] == "POST" and row[1] == "/v1/systemone"]
            self.assertGreaterEqual(len(posts), 3)
            self.assertEqual({row[3]["model"] for row in posts}, {"jev-1.13.0"})
            self.assertEqual(report["routing"][0]["provenance"]["backend"]["model"], "jev-1.13.0")

    def test_prune_context_batches_blocks_into_one_request(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="key")
            blocks = [{"id": f"b{i}", "text": "keep" if i else "drop"} for i in range(4)]
            result = self.run_cli("prune-context", input="\n".join(json.dumps(block) for block in blocks))
            self.successful(result)
            posts = [row for row in requests if row[0] == "POST" and row[1] == "/v1/systemone"]
            self.assertEqual(len(posts), 1)
            self.assertEqual(list(posts[0][3]["questions"]), [f"essential::{i}" for i in range(4)])
            self.assertEqual(len(result.stdout.splitlines()), 4)

    def test_prune_context_preserves_duplicate_block_ids(self):
        with self.backend() as (base, requests):
            self.config(JEV_MODE="api", JEV_ENDPOINT=base + "/v1/systemone", JEV_API_KEY="key")
            blocks = [{"id": "duplicate", "text": "drop"}, {"id": "duplicate", "text": "keep"}]
            result = self.run_cli("prune-context", input="\n".join(json.dumps(block) for block in blocks))
            self.successful(result)
            actual = [json.loads(line) for line in result.stdout.splitlines()]
            self.assertEqual([(item["id"], item["verdict"]) for item in actual],
                             [("duplicate", "drop"), ("duplicate", "keep")])

    def test_systemone_fixture_rejects_missing_model_with_422(self):
        with self.backend() as (base, requests):
            self.assertEqual(self.fixture_systemone(base, {"state": {}, "questions": {}}), 422)

    def test_systemone_models_discovery_accepts_typesafe_models_array(self):
        payload = json.dumps({"models": [{"name": "jevos-v5"}, {"name": "jev-latest"}]}).encode()
        with self.backend(discovery_raw=payload) as (base, _requests):
            self.write_profile(
                base={"JEV_MODE": "systemone"},
                kinds={"systemone": {
                    "JEV_SYSTEMONE_ENDPOINT": base + "/v1/systemone",
                    "JEV_SYSTEMONE_DRIVER": "typesafe",
                    "JEV_SYSTEMONE_MODEL": "jevos-v5",
                }},
            )
            status = self.run_cli("status", "--operation", "review", env={"JEV_PROFILE": "fixture"})
            self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
            report = json.loads(status.stdout)
            self.assertTrue(report["backends"]["systemone"]["ready"])
            self.assertEqual(report["backends"]["systemone"]["servedModel"], "jevos-v5")

    def test_local_default_jevos_download_verify_and_host(self):
        system = platform.system()
        machine = platform.machine().lower()
        if system == "Darwin" and machine == "arm64":
            asset_name = "jev-macos-arm64.tar.gz"
        elif system == "Linux" and machine in ("x86_64", "amd64"):
            asset_name = "jev-linux-x64.tar.gz"
        else:
            self.skipTest(f"Unsupported prebuilt jevos platform {system}/{machine}")

        pid_file = self.work / "mock-jevos.pid"
        mock_server_script = (
            f"#!{sys.executable}\n"
            "import json, os, socketserver, sys\n"
            "from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer\n"
            "class FastServer(ThreadingHTTPServer):\n"
            "    allow_reuse_address = True\n"
            "    daemon_threads = True\n"
            "    def server_bind(self):\n"
            "        socketserver.TCPServer.server_bind(self)\n"
            "        self.server_name, self.server_port = self.server_address[:2]\n"
            "args = sys.argv[1:]\n"
            "host = args[args.index('--host') + 1] if '--host' in args else '127.0.0.1'\n"
            "port = int(args[args.index('--port') + 1]) if '--port' in args else 8017\n"
            f"open({str(pid_file)!r}, 'w').write(str(os.getpid()))\n"
            "class H(BaseHTTPRequestHandler):\n"
            "    def log_message(self, *a): pass\n"
            "    def _json(self, code, data):\n"
            "        raw = json.dumps(data).encode()\n"
            "        self.send_response(code); self.send_header('Content-Type','application/json')\n"
            "        self.send_header('Content-Length', str(len(raw))); self.end_headers(); self.wfile.write(raw)\n"
            "    def do_GET(self):\n"
            "        if self.path == '/health':\n"
            "            self._json(200, {'status':'ready','model':'jevos-v5'})\n"
            "        elif self.path == '/v1/models':\n"
            "            self._json(200, {'models':[{'name':'jevos-v5'},{'name':'jev-latest'}]})\n"
            "        else:\n"
            "            self._json(404, {'detail':'Not Found'})\n"
            "    def do_POST(self):\n"
            "        n = int(self.headers.get('Content-Length','0'))\n"
            "        body = json.loads(self.rfile.read(n) or b'{}')\n"
            "        answers = {}\n"
            "        for qid, q in (body.get('questions') or {}).items():\n"
            "            if q.get('type') == 'choice':\n"
            "                opts = list((q.get('criteria') or {}).keys())\n"
            "                assert len(opts) <= 26, f'choiceCap exceeded: {len(opts)}'\n"
            "                probs = {o: (0.9 if i == 0 else 0.1 / max(1, len(opts) - 1)) for i, o in enumerate(opts)}\n"
            "                answers[qid] = {'type':'choice','choice':opts[0],'probabilities':probs,'confidence':0.88}\n"
            "            else:\n"
            "                p = 0.05 if 'prose' in qid else 0.92\n"
            "                answers[qid] = {'type':'noul','noul':p}\n"
            "        self._json(200, {'model':'jevos-v5','answers':answers,'usage':{'input_tokens':12,'output_tokens':0}})\n"
            "FastServer((host, port), H).serve_forever()\n"
        ).encode("utf-8")

        tar_buf = io.BytesIO()
        with tarfile.open(fileobj=tar_buf, mode="w:gz") as tf:
            info = tarfile.TarInfo("jev/jev")
            info.size = len(mock_server_script)
            info.mode = 0o755
            tf.addfile(info, io.BytesIO(mock_server_script))
        tar_bytes = tar_buf.getvalue()

        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, "w") as zf:
            zf.writestr("model/model.json", '{"name":"jevos-v5"}\n')
            zf.writestr("model/openvino_model.bin", b"openvino-weights")
            zf.writestr("model/openvino_model.xml", "<net/>")
            zf.writestr("model/tokenizer.gguf", b"GGUF")
        zip_bytes = zip_buf.getvalue()

        good_sums = (
            f"{hashlib.sha256(tar_bytes).hexdigest()}  {asset_name}\n"
            f"{hashlib.sha256(zip_bytes).hexdigest()}  jevos-v5-openvino-int8.zip\n"
        ).encode("utf-8")
        bad_sums = (
            f"{'0' * 64}  {asset_name}\n"
            f"{hashlib.sha256(zip_bytes).hexdigest()}  jevos-v5-openvino-int8.zip\n"
        ).encode("utf-8")

        state = {"sums": bad_sums}
        class ReleaseHandler(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                files = {
                    "/SHA256SUMS.txt": state["sums"],
                    f"/{asset_name}": tar_bytes,
                    "/jevos-v5-openvino-int8.zip": zip_bytes,
                }
                blob = files.get(self.path)
                if blob is None:
                    self.send_response(404); self.end_headers(); return
                self.send_response(200)
                self.send_header("Content-Length", str(len(blob)))
                self.end_headers()
                self.wfile.write(blob)

        rel_srv = ThreadingHTTPServer(("127.0.0.1", 0), ReleaseHandler)
        rel_thread = threading.Thread(target=rel_srv.serve_forever, daemon=True)
        rel_thread.start()
        self.addCleanup(rel_srv.shutdown)
        self.addCleanup(rel_srv.server_close)
        release_base = f"http://127.0.0.1:{rel_srv.server_address[1]}"

        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            jevos_port = sock.getsockname()[1]
        endpoint = f"http://127.0.0.1:{jevos_port}/v1/systemone"

        def stop_mock_jevos():
            if pid_file.exists():
                try:
                    pid = int(pid_file.read_text().strip())
                except (OSError, ValueError):
                    return
                try:
                    os.kill(pid, signal.SIGTERM)
                except OSError:
                    return
                for _ in range(20):
                    try:
                        os.kill(pid, 0)
                    except OSError:
                        return
                    time.sleep(0.1)
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass
        self.addCleanup(stop_mock_jevos)

        self.stub("npx", "exit 0")
        curl_shim = self.bin / "curl"
        curl_shim.write_text(
            f"#!{sys.executable}\n"
            "import sys, urllib.request\n"
            "args = sys.argv[1:]\n"
            "url = next((a for a in args if a.startswith('http://127.0.0.1:')), None)\n"
            "if not url: sys.exit(91)\n"
            "out = args[args.index('-o') + 1] if '-o' in args else None\n"
            "try:\n"
            "    with urllib.request.urlopen(url, timeout=5) as r:\n"
            "        data = r.read()\n"
            "        if out: open(out, 'wb').write(data)\n"
            "        else: sys.stdout.buffer.write(data)\n"
            "except Exception:\n"
            "    sys.exit(22)\n",
            encoding="utf-8",
        )
        curl_shim.chmod(0o700)

        big_catalog = self.work / "big-catalog.json"
        big_skills = [
            {"name": f"web-skill-{i}", "category": "web", "description": f"React performance skill {i}."}
            for i in range(120)
        ]
        big_catalog.write_text(json.dumps({"categories": {"web": {}}, "skills": big_skills, "model_policies": {}}))

        bad_res = self.execute(
            ["/bin/bash", str(SETUP), "--profile", "jevos-bad", "--mode", "jevos"],
            {"JEV_JEVOS_RELEASE_BASE": release_base, "JEV_ENDPOINT": endpoint},
            cwd=ROOT,
        )
        self.assertNotEqual(bad_res.returncode, 0)
        self.assertIn("SHA-256 verification failed", bad_res.stderr)
        self.assertFalse((self.home / ".agents/jev/jevos/jev/jev").exists())

        state["sums"] = good_sums
        ok_res = self.execute(
            ["/bin/bash", str(SETUP), "--profile", "jevos-prof", "--mode", "jevos"],
            {"JEV_JEVOS_RELEASE_BASE": release_base, "JEV_ENDPOINT": endpoint, "JEV_CATALOG_PATH": str(big_catalog)},
            cwd=ROOT,
            timeout=60,
        )
        self.successful(ok_res)
        self.assertTrue((self.home / ".agents/jev/jevos/jev/jev").is_file())
        self.assertTrue((self.home / ".agents/jev/jevos/jev/model/openvino_model.bin").is_file())
        local_env = (self.home / ".agents/jev/profiles/jevos-prof.local.env").read_text()
        self.assertIn("JEV_LOCAL_ENGINE=jevos", local_env)
        self.assertIn("JEV_LOCAL_MODEL=jevos-v5", local_env)
        self.assertIn(f"JEV_LOCAL_ENDPOINT={endpoint}", local_env)

        status = self.run_cli("status", env={"JEV_PROFILE": "jevos-prof"})
        self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
        status_json = json.loads(status.stdout)
        self.assertTrue(status_json["ready"])
        self.assertEqual(status_json["backends"]["local"]["driver"], "jevos")
        self.assertEqual(status_json["backends"]["local"]["servedModel"], "jevos-v5")

        routed = self.run_cli("route-skills", "--top-k", "1", TASK, env={"JEV_PROFILE": "jevos-prof", "JEV_CATALOG_PATH": str(big_catalog)})
        self.successful(routed)
        routed_json = json.loads(routed.stdout)
        self.assertEqual(routed_json["selection"]["strategy"], "shortlist")
        self.assertEqual(routed_json["selection"]["choiceCap"], 26)
        self.assertEqual(routed_json["backend"]["kind"], "local")
        self.assertEqual(routed_json["backend"]["tier"], "unvalidated")
        managed_pid_file = self.home / f".agents/jev/run/local-{jevos_port}.pid"
        self.assertTrue(managed_pid_file.is_file())
        old_jevos_pid = int(managed_pid_file.read_text().split("\t")[0])

        stop_res = self.execute(["/bin/bash", str(SETUP), "--profile", "jevos-prof", "--stop"], cwd=ROOT, timeout=30)
        self.successful(stop_res)
        self.assertFalse(managed_pid_file.exists())
        for _ in range(20):
            try:
                os.kill(old_jevos_pid, 0)
            except OSError:
                break
            time.sleep(0.1)
        else:
            self.fail(f"jevos server PID {old_jevos_pid} remained alive after --stop")
        stopped_status = self.run_cli("status", env={"JEV_PROFILE": "jevos-prof"})
        self.assertEqual(stopped_status.returncode, 3)
        self.assertFalse(json.loads(stopped_status.stdout)["ready"])

    def test_local_qev_crash_with_cached_model_is_not_success(self):
        self.stub("npx", "exit 0")
        model = self.work / "cached.gguf"
        model.write_bytes(b"GGUF-fixture")
        self.stub("llama-server", "exit 42")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        result = self.execute(
            ["/bin/bash", str(SETUP), "--profile", "cached", "--mode", "local"],
            {"JEV_LOCAL_MODEL_FILE": str(model), "JEV_SKIP_MODEL_DOWNLOAD": "true",
             "JEV_QEV_GATEWAY": "off", "JEV_LOCAL_ENDPOINT": f"http://127.0.0.1:{port}/v1/systemone"},
            cwd=ROOT,
        )
        self.assertIn("llama-server", self.external_log.read_text())
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("exited early", result.stderr)
        self.assertIn("llama-server.log", result.stderr)
        self.assertFalse((self.home / f".agents/jev/run/local-{port}.pid").exists())

    def test_local_qev_health_only_listener_is_not_accepted(self):
        self.stub("npx", "exit 0")
        model = self.work / "cached.gguf"
        model.write_bytes(b"GGUF-fixture")
        self.stub("llama-server", "exit 42")
        self.stub("curl", r'''
case "$*" in
  *--noproxy*http://127.0.0.1:*/health) printf '%s' '{"status":"ok"}' ;;
  *--noproxy*-X\ POST*http://127.0.0.1:*/v1/systemone) exit 22 ;;
  *http://127.0.0.1:*/health) printf '%s' '{"status":"ok"}' ;;
  *) exit 91 ;;
esac
''')
        result = self.execute(
            ["/bin/bash", str(SETUP), "--profile", "foreign", "--mode", "local"],
            {"JEV_LOCAL_MODEL_FILE": str(model), "JEV_SKIP_MODEL_DOWNLOAD": "true",
             "JEV_LOCAL_ENDPOINT": "http://127.0.0.1:18021/v1/systemone"},
            cwd=ROOT,
        )
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("System One probe failed", result.stderr)
        log = self.external_log.read_text()
        self.assertIn("--noproxy *", log)
        self.assertIn("-X POST", log)
        self.assertNotIn("llama-server", log)  # don't replace a process on an occupied port

    def _enable_loopback_curl(self):
        real_curl = shutil.which("curl")
        self.assertIsNotNone(real_curl, "A real curl binary is required")
        self.stub("curl", f'''
case "$*" in
  *http://127.0.0.1:*|*http://\\[::1\\]:*) exec '{real_curl}' "$@" ;;
  *) exit 91 ;;
esac
''')

    def test_local_systemone_probe_accepts_post_listener_and_rejects_foreign_200(self):
        self.stub("npx", "exit 0")
        self._enable_loopback_curl()
        model = self.work / "cached.gguf"
        model.write_bytes(b"GGUF-fixture")
        self.stub("llama-server", "exit 42")

        class RealSystemOneHandler(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                if self.path == "/health":
                    body = b'{"status":"ok"}'
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    # Real llama-server/jevos reject GET /v1/systemone with 404/405.
                    self.send_response(404)
                    self.end_headers()
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length else b"{}"
                payload = json.loads(raw.decode("utf-8") or "{}")
                if self.path == "/v1/systemone" and "questions" in payload:
                    body = json.dumps({
                        "model": payload.get("model") or "qev-0.8b-text-Q8_0",
                        "answers": {"p": {"type": "noul", "noul": 0.9}},
                    }).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_response(404)
                    self.end_headers()

        good_srv = ThreadingHTTPServer(("127.0.0.1", 0), RealSystemOneHandler)
        threading.Thread(target=good_srv.serve_forever, daemon=True).start()
        self.addCleanup(good_srv.shutdown)
        self.addCleanup(good_srv.server_close)
        good_port = good_srv.server_address[1]

        ok_res = self.execute(
            ["/bin/bash", str(SETUP), "--profile", "reuse-ok", "--mode", "local"],
            {"JEV_LOCAL_MODEL_FILE": str(model), "JEV_SKIP_MODEL_DOWNLOAD": "true",
             "JEV_LOCAL_ENDPOINT": f"http://127.0.0.1:{good_port}/v1/systemone"},
            cwd=ROOT,
        )
        self.successful(ok_res)
        self.assertIn("already listening", ok_res.stdout)
        self.assertNotIn("llama-server", self.external_log.read_text())

        class CatchAllHtmlHandler(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def _html(self):
                body = b"<html><body>unrelated app</body></html>"
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def do_GET(self): self._html()
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                if length:
                    self.rfile.read(length)
                self._html()

        bad_srv = ThreadingHTTPServer(("127.0.0.1", 0), CatchAllHtmlHandler)
        threading.Thread(target=bad_srv.serve_forever, daemon=True).start()
        self.addCleanup(bad_srv.shutdown)
        self.addCleanup(bad_srv.server_close)
        bad_port = bad_srv.server_address[1]

        bad_res = self.execute(
            ["/bin/bash", str(SETUP), "--profile", "foreign-html", "--mode", "local"],
            {"JEV_LOCAL_MODEL_FILE": str(model), "JEV_SKIP_MODEL_DOWNLOAD": "true",
             "JEV_LOCAL_ENDPOINT": f"http://127.0.0.1:{bad_port}/v1/systemone"},
            cwd=ROOT,
        )
        self.assertNotEqual(bad_res.returncode, 0, bad_res.stdout + bad_res.stderr)
        self.assertIn("System One probe failed", bad_res.stderr)
        self.assertNotIn("llama-server", self.external_log.read_text())

    def test_local_qev_gateway_early_exit_stops_backend_without_orphan(self):
        self.stub("npx", "exit 0")
        self._enable_loopback_curl()
        model = self.work / "cached.gguf"
        model.write_bytes(b"GGUF-fixture")
        backend_pid_record = self.work / "backend.pid"

        # Occupy local_port with a listener returning 404 on /health so setup tries to start
        # llama-server + jev-gateway, and jev-gateway crashes with EADDRINUSE on local_port.
        class OccupiedNonHealthHandler(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                self.send_response(404)
                self.end_headers()

        occ_srv = ThreadingHTTPServer(("127.0.0.1", 0), OccupiedNonHealthHandler)
        threading.Thread(target=occ_srv.serve_forever, daemon=True).start()
        self.addCleanup(occ_srv.shutdown)
        self.addCleanup(occ_srv.server_close)
        occ_port = occ_srv.server_address[1]

        mock_llama = self.bin / "llama-server"
        mock_llama.write_text(
            f"#!{sys.executable}\n"
            "import os, sys\n"
            "from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer\n"
            f"open({str(backend_pid_record)!r}, 'w').write(str(os.getpid()))\n"
            "args = sys.argv[1:]\n"
            "host = args[args.index('--host') + 1]\n"
            "port = int(args[args.index('--port') + 1])\n"
            "class H(BaseHTTPRequestHandler):\n"
            "    def log_message(self, *a): pass\n"
            "    def do_GET(self):\n"
            "        body = b'{\"status\":\"ok\"}'\n"
            "        self.send_response(200)\n"
            "        self.send_header('Content-Length', str(len(body)))\n"
            "        self.end_headers()\n"
            "        self.wfile.write(body)\n"
            "ThreadingHTTPServer((host, port), H).serve_forever()\n",
            encoding="utf-8",
        )
        mock_llama.chmod(0o700)

        res = self.execute(
            ["/bin/bash", str(SETUP), "--profile", "gw-crash", "--mode", "local"],
            {"JEV_LOCAL_MODEL_FILE": str(model), "JEV_SKIP_MODEL_DOWNLOAD": "true",
             "JEV_LLAMA_SERVER_BIN": str(mock_llama),
             "JEV_LOCAL_ENDPOINT": f"http://127.0.0.1:{occ_port}/v1/systemone"},
            cwd=ROOT,
            timeout=60,
        )
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("jev-gateway exited early", res.stderr)
        self.assertIn("jev-gateway.log", res.stderr)
        self.assertFalse((self.home / f".agents/jev/run/local-{occ_port}.pid").exists())
        self.assertFalse((self.home / f".agents/jev/run/backend-{occ_port}.pid").exists())
        self.assertTrue(backend_pid_record.is_file(), "mock llama-server never started")
        backend_pid = int(backend_pid_record.read_text().strip())
        for _ in range(20):
            try:
                os.kill(backend_pid, 0)
            except OSError:
                break
            time.sleep(0.1)
        else:
            os.kill(backend_pid, signal.SIGKILL)
            self.fail(f"backend llama-server PID {backend_pid} leaked as orphan after gateway early exit")

    def test_localhost_alias_normalizes_to_local_across_modes_and_routing_flags(self):
        self.stub("npx", "exit 0")
        res = self.execute(
            ["/bin/bash", str(SETUP),
             "--profile", "lh-norm",
             "--mode", "localhost",
             "--config-only",
             "--route-backend", "localhost",
             "--prune-backend", "api",
             "--review-backend", "localhost",
             "--fallback", "prune-context=ollama,localhost"],
            cwd=ROOT,
        )
        self.successful(res)
        profile_env = (self.home / ".agents/jev/profiles/lh-norm.env").read_text(encoding="utf-8")
        self.assertIn("JEV_MODE=local", profile_env)
        self.assertIn("JEV_ROUTE_SKILLS_BACKEND=local", profile_env)
        self.assertIn("JEV_PRUNE_CONTEXT_BACKEND=api", profile_env)
        self.assertIn("JEV_REVIEW_BACKEND=local", profile_env)
        self.assertIn("JEV_PRUNE_CONTEXT_FALLBACK=ollama,local", profile_env)
        self.assertNotIn("=localhost", profile_env)
        self.assertNotIn(",localhost", profile_env)

        self.successful(self.execute(["/bin/bash", str(SETUP), "--profile", "lh-norm", "--enable"], cwd=ROOT))
        # Harness must parse the normalized profile and all operation policies without validation errors.
        status = self.run_cli("status", env={"JEV_PROFILE": "lh-norm"})
        self.assertIn(status.returncode, (0, 3), status.stdout + status.stderr)
        payload = json.loads(status.stdout)
        self.assertEqual(payload["mode"], "local")
        self.assertEqual(payload["policies"]["route_skills"]["backend"], "local")
        self.assertEqual(payload["policies"]["prune_context"]["backend"], "api")
        self.assertEqual(payload["policies"]["prune_context"]["fallback"], ["ollama", "local"])
        self.assertEqual(payload["policies"]["review"]["backend"], "local")

    def test_local_default_qev_download_verify_and_host(self):
        pid_file = self.work / "mock-qev.pid"
        calls_file = self.work / "mock-qev-calls.jsonl"
        mock_llama = self.bin / "llama-server"
        mock_llama.write_text(
            f"#!{sys.executable}\n"
            "import json, os, socketserver, sys\n"
            "from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer\n"
            "class FastServer(ThreadingHTTPServer):\n"
            "    allow_reuse_address = True\n"
            "    daemon_threads = True\n"
            "    def server_bind(self):\n"
            "        socketserver.TCPServer.server_bind(self)\n"
            "        self.server_name, self.server_port = self.server_address[:2]\n"
            "args = sys.argv[1:]\n"
            "host = args[args.index('--host') + 1] if '--host' in args else '127.0.0.1'\n"
            "port = int(args[args.index('--port') + 1]) if '--port' in args else 8017\n"
            "alias = args[args.index('--alias') + 1] if '--alias' in args else 'qev-0.8b-text-Q8_0'\n"
            f"open({str(pid_file)!r}, 'w').write(str(os.getpid()))\n"
            "class H(BaseHTTPRequestHandler):\n"
            "    def log_message(self, *a): pass\n"
            "    def _json(self, code, data):\n"
            "        raw = json.dumps(data).encode()\n"
            "        self.send_response(code); self.send_header('Content-Type','application/json')\n"
            "        self.send_header('Content-Length', str(len(raw))); self.end_headers(); self.wfile.write(raw)\n"
            "    def do_GET(self):\n"
            "        if self.path == '/health':\n"
            "            self._json(200, {'status':'ok'})\n"
            "        elif self.path == '/v1/models':\n"
            "            self._json(200, {'data':[{'id': alias}]})\n"
            "        else:\n"
            "            self._json(404, {'error':'not found'})\n"
            "    def do_POST(self):\n"
            "        n = int(self.headers.get('Content-Length','0'))\n"
            "        body = json.loads(self.rfile.read(n) or b'{}')\n"
            f"        open({str(calls_file)!r}, 'a').write(json.dumps({{'qcount': len(body.get('questions') or {{}}), 'which': (body.get('questions') or {{}}).get('which')}}) + '\\n')\n"
            "        answers = {}\n"
            "        for qid, q in (body.get('questions') or {}).items():\n"
            "            if q.get('type') == 'choice':\n"
            "                opts = list((q.get('criteria') or {}).keys())\n"
            "                assert len(opts) <= 24, f'choiceCap exceeded: {len(opts)}'\n"
            "                probs = {o: (0.9 if i == 0 else 0.1 / max(1, len(opts) - 1)) for i, o in enumerate(opts)}\n"
            "                answers[qid] = {'type':'choice','choice':opts[0],'probabilities':probs,'confidence':0.88}\n"
            "            else:\n"
            "                p = 0.05 if 'prose' in qid else 0.92\n"
            "                answers[qid] = {'type':'noul','noul':p}\n"
            "        self._json(200, {'model': alias, 'answers': answers, 'usage': {'input_tokens': 20, 'output_tokens': 0}})\n"
            "FastServer((host, port), H).serve_forever()\n",
            encoding="utf-8",
        )
        mock_llama.chmod(0o755)

        gguf_bytes = b"GGUF-fixture-qev-0.8b-text-Q8_0"
        good_sha = hashlib.sha256(gguf_bytes).hexdigest()
        class ModelHandler(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                if self.path == "/qev-0.8b-text-Q8_0.gguf":
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(gguf_bytes)))
                    self.end_headers()
                    self.wfile.write(gguf_bytes)
                else:
                    self.send_response(404); self.end_headers()

        srv = ThreadingHTTPServer(("127.0.0.1", 0), ModelHandler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        self.addCleanup(srv.server_close)
        model_base = f"http://127.0.0.1:{srv.server_address[1]}"

        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        endpoint = f"http://127.0.0.1:{port}/v1/systemone"

        def stop_mock():
            if pid_file.exists():
                try:
                    pid = int(pid_file.read_text().strip())
                except (OSError, ValueError):
                    return
                try:
                    os.kill(pid, signal.SIGTERM)
                except OSError:
                    return
                for _ in range(20):
                    try:
                        os.kill(pid, 0)
                    except OSError:
                        return
                    time.sleep(0.1)
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass
        self.addCleanup(stop_mock)

        self.stub("npx", "exit 0")
        curl_shim = self.bin / "curl"
        curl_shim.write_text(
            f"#!{sys.executable}\n"
            "import sys, urllib.request\n"
            "args = sys.argv[1:]\n"
            "url = next((a for a in args if a.startswith('http://127.0.0.1:')), None)\n"
            "if not url: sys.exit(91)\n"
            "out = args[args.index('-o') + 1] if '-o' in args else None\n"
            "try:\n"
            "    with urllib.request.urlopen(url, timeout=5) as r:\n"
            "        data = r.read()\n"
            "        if out: open(out, 'wb').write(data)\n"
            "        else: sys.stdout.buffer.write(data)\n"
            "except Exception:\n"
            "    sys.exit(22)\n",
            encoding="utf-8",
        )
        curl_shim.chmod(0o700)

        big_catalog = self.work / "qev-big-catalog.json"
        big_skills = [
            {"name": f"web-skill-{i}", "category": "web", "description": f"React performance skill {i}."}
            for i in range(120)
        ]
        big_catalog.write_text(json.dumps({"categories": {"web": {}}, "skills": big_skills, "model_policies": {}}))

        bad_res = self.execute(
            ["/bin/bash", str(SETUP), "--profile", "qev-bad", "--mode", "local"],
            {"JEV_QEV_MODEL_BASE": model_base, "JEV_QEV_SHA256": "0" * 64, "JEV_ENDPOINT": endpoint, "JEV_LLAMA_SERVER_BIN": str(mock_llama)},
            cwd=ROOT,
        )
        self.assertNotEqual(bad_res.returncode, 0)
        self.assertIn("SHA-256 verification failed", bad_res.stderr)
        self.assertFalse((self.home / ".agents/jev/models/qev/qev-0.8b-text-Q8_0.gguf").exists())

        ok_res = self.execute(
            ["/bin/bash", str(SETUP), "--profile", "qev-prof", "--mode", "local"],
            {"JEV_QEV_MODEL_BASE": model_base, "JEV_QEV_SHA256": good_sha, "JEV_ENDPOINT": endpoint, "JEV_LLAMA_SERVER_BIN": str(mock_llama), "JEV_CATALOG_PATH": str(big_catalog)},
            cwd=ROOT,
            timeout=60,
        )
        self.successful(ok_res)
        self.assertEqual((self.home / ".agents/jev/models/qev/qev-0.8b-text-Q8_0.gguf").read_bytes(), gguf_bytes)
        local_env = (self.home / ".agents/jev/profiles/qev-prof.local.env").read_text()
        self.assertIn("JEV_LOCAL_ENGINE=qev", local_env)
        self.assertIn("JEV_LOCAL_MODEL=qev-0.8b-text-Q8_0", local_env)
        self.assertIn(f"JEV_LOCAL_ENDPOINT={endpoint}", local_env)

        status = self.run_cli("status", env={"JEV_PROFILE": "qev-prof"})
        self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
        status_json = json.loads(status.stdout)
        self.assertTrue(status_json["ready"])
        self.assertEqual(status_json["backends"]["local"]["driver"], "qev")
        self.assertEqual(status_json["backends"]["local"]["servedModel"], "qev-0.8b-text-Q8_0")

        routed = self.run_cli("route-skills", "--top-k", "1", TASK, env={"JEV_PROFILE": "qev-prof", "JEV_CATALOG_PATH": str(big_catalog)})
        self.successful(routed)
        routed_json = json.loads(routed.stdout)
        self.assertEqual(routed_json["selection"]["strategy"], "shortlist")
        self.assertEqual(routed_json["selection"]["choiceCap"], 24)
        self.assertEqual(routed_json["backend"]["kind"], "local")
        self.assertEqual(routed_json["backend"]["tier"], "unvalidated")
        calls = [json.loads(line) for line in calls_file.read_text().splitlines() if line.strip()]
        self.assertEqual(len(calls), 1)  # batched: 1 request for gate + which + 12 fits
        self.assertEqual(calls[0]["qcount"], 16)
        self.assertTrue(all(v is None for v in calls[0]["which"]["criteria"].values()))

        managed_pid_file = self.home / f".agents/jev/run/local-{port}.pid"
        self.assertTrue(managed_pid_file.is_file())
        first_pid = int(managed_pid_file.read_text().split("\t")[0])

        # Switching model on the same port must cleanly stop the previous managed server (no duplicate/leak).
        h2o_bytes = b"GGUF-fixture-h2o-lightning-4b-Q4_K_M"
        h2o_sha = hashlib.sha256(h2o_bytes).hexdigest()
        class H2OHandler(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                if self.path == "/h2o-lightning-4b-Q4_K_M.gguf":
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(h2o_bytes)))
                    self.end_headers()
                    self.wfile.write(h2o_bytes)
                else:
                    self.send_response(404); self.end_headers()
        h2o_srv = ThreadingHTTPServer(("127.0.0.1", 0), H2OHandler)
        threading.Thread(target=h2o_srv.serve_forever, daemon=True).start()
        self.addCleanup(h2o_srv.shutdown)
        self.addCleanup(h2o_srv.server_close)
        h2o_base = f"http://127.0.0.1:{h2o_srv.server_address[1]}"

        switch_res = self.execute(
            ["/bin/bash", str(SETUP), "--profile", "qev-prof", "--mode", "local", "--model", "h2o-lightning-4b-Q4_K_M"],
            {"JEV_QEV_MODEL_BASE": h2o_base, "JEV_QEV_SHA256": h2o_sha, "JEV_ENDPOINT": endpoint, "JEV_LLAMA_SERVER_BIN": str(mock_llama), "JEV_CATALOG_PATH": str(big_catalog)},
            cwd=ROOT,
            timeout=60,
        )
        self.successful(switch_res)
        for _ in range(20):
            try:
                os.kill(first_pid, 0)
            except OSError:
                break
            time.sleep(0.1)
        else:
            self.fail(f"previous qev server PID {first_pid} was not stopped on model switch")
        second_pid = int(managed_pid_file.read_text().split("\t")[0])
        self.assertNotEqual(second_pid, first_pid)

        stop_res = self.execute(["/bin/bash", str(SETUP), "--profile", "qev-prof", "--stop"], cwd=ROOT, timeout=30)
        self.successful(stop_res)
        self.assertFalse(managed_pid_file.exists())
        for _ in range(20):
            try:
                os.kill(second_pid, 0)
            except OSError:
                break
            time.sleep(0.1)
        else:
            self.fail(f"switched server PID {second_pid} remained alive after --stop")

if __name__ == "__main__":
    unittest.main()
