#!/usr/bin/env python3
"""Activate the jeo workflow stack for one project so queries alone drive it.

Run once after the skills are installed (and again to refresh). Every step is
idempotent, bounded by a timeout, reports ok / pending / skipped / failed, and
never overwrites foreign content: rules live in marker blocks, an existing
second-brain vault that this adapter does not own is an error, and no existing
skill, vault or settings file is removed.

Steps (in order): mex, zvec, second-brain, open-ontologies, openspace,
rtk-semble, jev, refresh, rules, harness2.

Opt-outs: --no-activate (rules + harness2 manifest only), --skip STEP,
JEO_SKILLS_SECOND_BRAIN=skip /
JEO_SKILLS_APPROVE_KNOWLEDGE_HOOKS=false / JEO_SKILLS_APPROVE_KNOWLEDGE_DATA=false
(veto second-brain), JEO_SKILLS_APPROVE_OPENSPACE=false,
JEO_SKILLS_APPROVE_SKILL_ROUTING_HOOKS=false and
JEO_SKILLS_APPROVE_ALL_HOOKS_MCP=false (veto the matching hook/MCP writes).

Rules are written as always-applied harness rules: YAML frontmatter with
``alwaysApply: true`` above the marker block, because jeopi skips a rule file
that has neither ``alwaysApply`` nor a description. ``--verify`` re-checks the
written rules and pointers read-only and exits 1 when one would not be applied.
It also reports a ``runtime`` section: whether the rtk and prompt-routing hooks sit in
every Claude Code config home (~/.claude, CLAUDE_CONFIG_DIR, Orca profiles) and whether
the enabled Jev profile's local backend answers. Runtime findings are warnings unless
``--strict``; ``--probe`` additionally pipes one sample prompt through the installed
routing hook (it may write Jev/OpenSpace caches, so it is opt-in).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

START = "<!-- JEO-WORKFLOWS:START -->"
END = "<!-- JEO-WORKFLOWS:END -->"
HOOK_START = "# JEO-WORKFLOWS:START zvec refresh"
HOOK_END = "# JEO-WORKFLOWS:END"
RULE_NAME = "jeo-workflows.md"
STEPS = ("mex", "knowledge", "host-isolation", "jeox", "zvec", "second-brain", "rules", "host-context",
         "open-ontologies", "openspace", "rtk-semble", "jev", "refresh", "harness2")
ALWAYS_STEPS = ("jev", "rules", "harness2")
# rtk-semble writes a host-global hook (every Claude config home), so a $HOME install needs it too.
GLOBAL_ONLY_STEPS = ("rules", "host-isolation", "second-brain", "host-context", "rtk-semble")
ZVEC_EMBEDDING = "local/potion-code-16m-v2"
ZVEC_GREP_VERSION = "0.2.2"
HOST_CLIS = ("jeopi", "omp", "jeo", "codex", "claude", "pi", "gjc")
BRAIN_TOOLS = ("crontab", "graphify", "mex-agent", "zg")
BRAIN_DEFAULTS = {
    "version": 1, "host": "auto", "model": "auto",
    "max_run_usd": 0.5, "daily_budget_usd": 5.0,
    "timeout_seconds": 300, "max_input_bytes": 262144,
    "consent": {"data": True, "model": True, "hooks": True,
                "schedule": True, "postcompact": True, "download": True},
    "integrations": {"ctx": True, "graphify": True, "mex": True, "zvec": True},
    "schedules": {"scan": "*/15 * * * *", "morning": "0 8 * * *",
                  "nightly": "0 22 * * *", "weekly": "0 18 * * 5",
                  "health": "0 21 * * 0"},
}

RULE_TEMPLATE = """\
# Workflow Rules (openspace → rtk → semble → jev, then project memory)

Applies to every prompt; refreshed in place by `scripts/setup-workspace.py`.

## Per-prompt order

Run in order. If a tool is missing, note it in one line and continue.

1. **openspace** — skill-router prior via `~/.agents/venvs/openspace/bin/python ~/.agents/skills/openspace/scripts/route_prompt.py`
   (system `python3` lacks `openspace`). With a Jev profile enabled it is only a weighted
   prior (`--json "<prompt>"`); without Jev it is standalone (use any hook note or
   `--explain "<prompt>"` and load the top match).
2. **rtk** — shell commands go through the rtk hook; where inactive, prefix with `rtk`.
3. **semble** — discovery before reading: `semble search "<query>" <path>`, then
   `semble find-related <file> <line> <path>`. No grep-and-read of whole files.
4. **jev** — only after steps 2 and 3 both ran, and only when profile `<p>` is enabled
   (`.harness2/workspace.json` `workflow.jev_profile`, else `$JEV_PROFILE`, else
   `~/.agents/jev/agents.json` `<host>.profile`; never empty `--profile`):
   `node ~/.agents/jev/jev-harness.mjs --profile <p> status`, then
   `route-skills --local-only --top-k 2 "<task>"` (`local` backend only; hosted needs
   approval), and `review` / `gate-tool` before risky actions. Details: `jev-control-plane.md`.
5. **Route by query type** (below).

## Context budget

Overrides the order above; load context on demand.

- Skip steps 1-4 when the user names the file/symbol or the turn is conversational.
- A pre-prompt hook note already carries Jev: do not re-run `route-skills` for the same
  prompt unless no note is present or the task changes materially.
- Never run `mex-agent graph scope` and `semble search` for the same question. Cap
  exploratory output (`| head -80`, `--limit`), read line ranges, and skip re-reads.

## Route by query type

- **Knowledge, decisions, notes** → repo `knowledge/` (`knowledge/index.md`,
  `knowledge/work/active/`, paired via `.mex/context/knowledge-pairings.md`) and vault
  `{vault}`. Read `index.md` first; `raw/**` is immutable. If uninitialized, say
  "second-brain pending". CRUD/search: `second-brain save|update|delete|search|init-indexes`.
- **Code structure, callers, impact, conventions** → mex. Read `.mex/ROUTER.md` first when it exists
  (empty `.mex/` → say so, use semble), then `mex-agent wiki for-code <nodeId>`,
  `mex-agent graph query ...`, `mex-agent impact <symbol|file>`. Never bare `mex`.
- **Meaning-based search (Context Gate)** →
  - Knowledge: `zg query "<q>" -g 'knowledge/**' -g '!knowledge/raw/**' -g '!knowledge/work/archive/**' --preview none --limit 5`.
  - Code: `zg query "<q>" -g '!knowledge/**' --preview none --limit 8`, confirm with `rg`/read (exact names → `rg`).
  If `zg status --check-ready` fails, run `zg index`, then query.
- **Code graph / DB fallback (jeox)** — when `.mex/` is missing (`.jeo/db/jeo.db` owned by `../jeo-code`):
  `jeo jeox who-calls|what-calls|where-defined|impact <name>`, `jeo jeox query "<q>"`, `jeo jeox build` (MCP `jeox`).
- **Optional remote discovery (`jevgrep`)** — explicit request + `--allow-remote` consent only
  (never automatic). Check offline: `jeo-skill explore --check --json`; if missing or
  unauthenticated, report `jg auth` and fall back to local `semble`/`zg`/`rg`/`jeo-skill search`.
- **RDF / OWL / SHACL / ontology** → `open-ontologies --no-connect --pretty batch -` and
  `jeo-ontology save|update|delete|search`. Start no listener or MCP server on your own.
- **Harness changes (rules, prompts, skills, hooks)** → harness2 method mode (`.harness2/workspace.json`).

## Global default vs project override

Globals live in `~/.agents/rules/{rule}` and `~/.agents/harness/workspace.json`. Projects
isolate via `"workflow": {"custom": true, ...}` (`scripts/setup-workspace.py --custom-workflow`);
global refreshes preserve it.

## Staying current

After meaningful work: `mex-agent log "<note>"`, `mex-agent check`, `zg index`. Post-commit
hooks and second-brain schedules refresh memory; re-running the installer refreshes all layers.

"""


POINTER_TEMPLATE = """\
## Workflow rules
Every prompt: openspace route → rtk shell → semble search → jev (only after rtk and
semble, if a profile is enabled) → then by query: knowledge → second-brain vault,
code/memory → `.mex/`, semantic search → `zg query`, ontology → open-ontologies,
harness changes → `.harness2/`. Code graph/DB fallback: `jeox` (`.jeo/db/jeo.db`,
managed exclusively by `../jeo-code` — `jeo jeox who-calls|what-calls|where-defined|impact|query`,
MCP `tools.jeox.*`). Full rules: `.agents/rules/{rule}` (global copy `~/.agents/rules/{rule}`).
"""


DEFAULT_WORKFLOW_ORDER = ("openspace", "rtk", "semble", "jev", "memory")
DISABLED_PROFILES = {"off", "none", "disabled", "false"}


def _parse_order(raw: str | None) -> list[str]:
    if not raw:
        return list(DEFAULT_WORKFLOW_ORDER)
    seen: list[str] = []
    for part in raw.split(","):
        token = part.strip()
        if token and token not in seen:
            seen.append(token)
    return seen or list(DEFAULT_WORKFLOW_ORDER)


class Ctx:
    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.global_only = bool(getattr(args, "global_only", False))
        self.home = Path(args.home).expanduser().resolve()
        self.project = Path(args.project).expanduser().resolve()
        self.skills_root = Path(args.skills_root).expanduser().resolve() if args.skills_root \
            else Path(os.environ.get("SKILLS_ROOT") or self.home / ".agents/skills")
        self.dry = args.dry_run
        self.repair = bool(getattr(args, "repair", False))
        self.force_jeox = bool(getattr(args, "force_jeox", False))
        self.env = dict(os.environ, HOME=str(self.home))
        extra = [self.home / d for d in (".local/bin", ".cargo/bin", ".bun/bin")]
        self.env["PATH"] = os.pathsep.join([str(p) for p in extra] + [self.env.get("PATH", "")])
        self.vault = Path(args.vault).expanduser() if args.vault else self.home / "vaults/jeo-second-brain"
        self.inbox = Path(args.inbox).expanduser() if args.inbox else self.home / "vaults/jeo-second-brain-inbox"
        self.custom_workflow_flag = bool(getattr(args, "custom_workflow", False))
        self.workflow_order_arg = getattr(args, "workflow_order", None)
        self.jev_profile_arg = getattr(args, "jev_profile", None)
        self.reset_project_workflow = bool(getattr(args, "reset_project_workflow", False))
        self.has_explicit_workflow_flags = bool(
            self.custom_workflow_flag or self.workflow_order_arg or self.jev_profile_arg is not None
        )
        self.results: dict[str, dict] = {}

    def veto(self, name: str) -> bool:
        return self.env.get(name, "").strip().lower() == "false"

    def which(self, name: str) -> str | None:
        return shutil.which(name, path=self.env["PATH"])

    def run(self, cmd: list[str], timeout: int, cwd: Path | None = None,
            env: dict[str, str] | None = None) -> tuple[int, str]:
        if self.dry:
            return 0, "[dry-run] " + " ".join(cmd)
        try:
            proc = subprocess.run(cmd, cwd=cwd, env=env or self.env, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return 124, f"timed out after {timeout}s"
        except OSError as exc:
            return 127, str(exc)
        return proc.returncode, (proc.stdout + proc.stderr).strip()

    def skill_script(self, skill: str, script: str) -> Path | None:
        path = self.skills_root / skill / "scripts" / script
        return path if path.is_file() else None


def result(status: str, detail: str) -> dict:
    return {"status": status, "detail": detail}


def tail(text: str, lines: int = 4) -> str:
    return " | ".join(text.strip().splitlines()[-lines:])


def atomic_write(path: Path, text: str, mode: int | None = None) -> None:
    target = path.resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=target.parent, prefix=".jeo-wf-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        if mode is not None:
            os.chmod(tmp, mode)
        elif target.exists():
            os.chmod(tmp, target.stat().st_mode & 0o7777)
        os.replace(tmp, target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def merge_block(existing: str | None, body: str, start: str, end: str, where: str) -> tuple[str, str]:
    """Return (new_text, status) after inserting or replacing one marker block."""
    block = f"{start}\n{body.rstrip()}\n{end}\n"
    if existing is None:
        return block, "created"
    if start in existing:
        head, _, rest = existing.partition(start)
        if end not in rest:
            raise ValueError(f"{where}: start marker without end marker; refusing to edit")
        tail_text = rest.partition(end)[2].lstrip("\n")
        new = head + block + (("\n" + tail_text) if tail_text else "")
        return new, "unchanged" if new == existing else "updated"
    return existing.rstrip("\n") + "\n\n" + block, "updated"


def upsert_block(ctx: Ctx, path: Path, body: str, start: str = START, end: str = END,
                 comment: bool = False) -> str:
    """Insert or replace one marker block; text outside the markers is never touched."""
    real = path.resolve()
    existing = real.read_text(encoding="utf-8") if real.is_file() else None
    new, status = merge_block(existing, body, start, end, str(path))
    if status != "unchanged" and not ctx.dry:
        atomic_write(path, new)
    return status


RULE_DESCRIPTION = "Per-prompt workflow order - openspace, rtk, semble, jev, then project memory"


def frontmatter_key(line: str) -> str | None:
    """Top-level YAML key of one frontmatter line (None for nested or non-key lines)."""
    if not line or line.startswith((" ", "\t", "#", "-")) or ":" not in line:
        return None
    return line.split(":", 1)[0].strip()


def split_frontmatter(text: str) -> tuple[list[str] | None, str]:
    """Split a leading ``---`` YAML block off ``text``; (None, text) when there is none."""
    lines = text.split("\n")
    if lines and lines[0].rstrip() == "---":
        for i in range(1, len(lines)):
            if lines[i].rstrip() == "---":
                return lines[1:i], "\n".join(lines[i + 1:])
    return None, text


def with_always_apply(fm: list[str] | None, custom_workflow: bool | None = None) -> list[str]:
    """Force ``alwaysApply: true`` and manage optional ``customWorkflow`` flag."""
    out: list[str] = []
    seen = False
    for line in fm or []:
        key = frontmatter_key(line)
        if key == "alwaysApply":
            if not seen:
                out.append("alwaysApply: true")
            seen = True
        elif key == "customWorkflow":
            continue
        else:
            out.append(line)
    if not seen:
        out.append("alwaysApply: true")
    if custom_workflow is True:
        out.append("customWorkflow: true")
    if not any(frontmatter_key(line) == "description" for line in out):
        out.insert(0, f"description: {RULE_DESCRIPTION}")
    return out


def upsert_rule_file(ctx: Ctx, path: Path, body: str, custom_workflow: bool | None = None) -> str:
    """Write the rule as an always-applied harness rule: frontmatter first, marker block below."""
    real = path.resolve()
    existing = real.read_text(encoding="utf-8") if real.is_file() else None
    fm, rest = split_frontmatter(existing) if existing is not None else (None, "")
    new_body, status = merge_block(None if existing is None else rest.lstrip("\n"),
                                   body, START, END, str(path))
    new = "---\n" + "\n".join(with_always_apply(fm, custom_workflow=custom_workflow)) + "\n---\n" + new_body
    if existing is not None:
        status = "unchanged" if new == existing else "updated"
    if status != "unchanged" and not ctx.dry:
        atomic_write(path, new)
    return status


def rule_text(ctx: Ctx) -> str:
    return RULE_TEMPLATE.replace("{vault}", str(brain_vault(ctx))).replace("{rule}", RULE_NAME)


def read_existing_harness_manifest(project: Path) -> dict:
    """Safely read existing .harness2/workspace.json if it is a regular non-symlink file."""
    path = project / ".harness2/workspace.json"
    if path.is_symlink() or not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def is_existing_custom_project(ctx: Ctx) -> bool:
    manifest = read_existing_harness_manifest(ctx.project)
    wf = manifest.get("workflow") if isinstance(manifest.get("workflow"), dict) else {}
    if wf.get("custom") is True:
        return True
    rule_path = ctx.project / ".agents/rules" / RULE_NAME
    if rule_path.is_file() and not rule_path.is_symlink():
        fm, _ = split_frontmatter(rule_path.read_text(encoding="utf-8"))
        for line in fm or []:
            if frontmatter_key(line) == "customWorkflow" and line.split(":", 1)[1].strip().lower() == "true":
                return True
    return False


def resolve_project_workflow(ctx: Ctx) -> tuple[dict, bool]:
    """Return (workflow_config, preserved_existing_custom) for project isolation."""
    global_manifest_path = str(ctx.home / ".agents/harness/workspace.json")
    default_wf = {
        "custom": False,
        "inherits": global_manifest_path,
        "order": list(DEFAULT_WORKFLOW_ORDER),
        "openspace_enabled": True,
        "jev_enabled": True,
        "jev_profile": None,
        "skills_root": str(ctx.skills_root),
    }
    if ctx.reset_project_workflow:
        return default_wf, False

    existing_manifest = read_existing_harness_manifest(ctx.project)
    existing_wf = existing_manifest.get("workflow") if isinstance(existing_manifest.get("workflow"), dict) else {}
    project_skills = ctx.project / ".agents/skills"

    if ctx.has_explicit_workflow_flags:
        order = _parse_order(ctx.workflow_order_arg) if ctx.workflow_order_arg else (
            list(existing_wf["order"]) if isinstance(existing_wf.get("order"), list) else list(DEFAULT_WORKFLOW_ORDER)
        )
        raw_profile = ctx.jev_profile_arg
        if raw_profile is None:
            jev_profile = existing_wf.get("jev_profile")
        elif raw_profile.strip().lower() in DISABLED_PROFILES:
            jev_profile = None
        else:
            jev_profile = raw_profile.strip()
        jev_enabled = ("jev" in order) and (
            raw_profile is None or raw_profile.strip().lower() not in DISABLED_PROFILES
        )
        skills_dir = str(project_skills) if project_skills.is_dir() else str(ctx.skills_root)
        return {
            "custom": True,
            "order": order,
            "openspace_enabled": "openspace" in order,
            "jev_enabled": jev_enabled,
            "jev_profile": jev_profile if jev_enabled else None,
            "skills_root": skills_dir,
        }, False

    if is_existing_custom_project(ctx):
        preserved = dict(default_wf)
        preserved.update(existing_wf)
        preserved["custom"] = True
        preserved.pop("inherits", None)
        return preserved, True

    return default_wf, False


def project_rule_text(ctx: Ctx, wf: dict) -> str:
    base = rule_text(ctx).rstrip()
    if not wf.get("custom"):
        return base + "\n"
    order = ", ".join(wf.get("order") or DEFAULT_WORKFLOW_ORDER)
    jev_desc = (
        f"disabled (`jev_enabled: false`)"
        if not wf.get("jev_enabled", True)
        else (f"profile `{wf['jev_profile']}`" if wf.get("jev_profile") else "default profile")
    )
    os_desc = "enabled" if wf.get("openspace_enabled", True) else "disabled"
    override_block = (
        "\n\n## Project-Isolated Workflow Override (`customWorkflow: true`)\n\n"
        f"- Order: `{order}`\n"
        f"- OpenSpace router: `{os_desc}`\n"
        f"- Jev control plane: {jev_desc}\n"
        f"- Skills root: `{wf.get('skills_root') or ctx.skills_root}`\n"
        "- Preserved automatically across global `setup-workspace.py` runs "
        "(use `--reset-project-workflow` to restore global defaults).\n"
    )
    return base + override_block


def append_workflow_log(ctx: Ctx, stage: str, details: dict) -> None:
    if ctx.dry:
        return
    state_dir = Path(ctx.env.get("JEO_SKILL_STATE_DIR") or (ctx.home / ".local/state/jeo-skill"))
    log_path = state_dir / "workflow-events.jsonl"
    try:
        state_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(state_dir, 0o700)
        if log_path.is_symlink():
            return
        if log_path.exists() and log_path.stat().st_size > 5 * 1024 * 1024:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            rotated = state_dir / f"workflow-events.{stamp}-{os.getpid()}.jsonl"
            try:
                os.replace(log_path, rotated)
            except OSError:
                pass
        custom = bool(details.get("custom"))
        entry = {
            "v": 1,
            "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "stage": stage,
            "outcome": details.get("outcome") or "ok",
            "flow_mode": details.get("flow_mode") or ("project-custom" if custom else "global"),
            "workflow_order": details.get("workflow_order") or details.get("order") or list(DEFAULT_WORKFLOW_ORDER),
            "host": details.get("host") or "cli",
            "project": str(ctx.project),
            **details,
        }
        fd = os.open(str(log_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(fd, (json.dumps(entry, sort_keys=True) + "\n").encode("utf-8"))
            os.fchmod(fd, 0o600)
        finally:
            os.close(fd)
    except OSError:
        pass


def brain_config_path(ctx: Ctx) -> Path:
    env = ctx.env.get("JEO_SECOND_BRAIN_CONFIG")
    return Path(env) if env else ctx.home / ".jeo/second-brain-config.json"


def brain_vault(ctx: Ctx) -> Path:
    try:
        data = json.loads(brain_config_path(ctx).read_text(encoding="utf-8"))
        if isinstance(data.get("vault"), str) and os.path.isabs(data["vault"]):
            return Path(data["vault"])
    except (OSError, ValueError):
        pass
    return ctx.vault


def step_mex(ctx: Ctx) -> dict:
    installer = ctx.skill_script("mex", "install.sh")
    if not installer:
        return result("pending", "mex skill not installed under the skills root")
    code, out = ctx.run(["bash", str(installer), str(ctx.project), "--skip-skill"], 900)
    if code != 0:
        return result("failed", f"mex install.sh exit {code}: {tail(out)}")
    return result("ok", ".mex/ scaffold, code graph and drift check ready")


def step_knowledge(ctx: Ctx) -> dict:
    bootstrap = ctx.skill_script("repo-knowledge-wiki", "bootstrap.py")
    if not bootstrap:
        return result("pending", "repo-knowledge-wiki skill not installed under the skills root")
    cmd = [sys.executable, str(bootstrap), "--project", str(ctx.project), "--json"]
    if ctx.dry:
        cmd.append("--dry-run")
    code, out = ctx.run(cmd, 120)
    if code != 0:
        return result("failed", f"repo-knowledge-wiki bootstrap exit {code}: {tail(out)}")
    return result("ok", "knowledge/ scaffold and .mex/context/knowledge-pairings.md bridge ready")


def _find_jeo_code_mem(ctx: Ctx) -> tuple[list[str], Path | None] | None:
    """Resolve `../jeo-code`'s jeo-mem runner. `.jeo/db/jeo.db` is managed exclusively by jeo-code."""
    override = ctx.env.get("JEO_CODE_ROOT")
    candidates: list[Path] = []
    if override is not None:
        raw = override.strip()
        if not raw or raw.lower() in {"none", "off", "skip"}:
            return None
        candidates.append(Path(raw).expanduser().resolve())
    else:
        candidates.append((ctx.project.parent / "jeo-code").resolve())
        candidates.append((Path(__file__).resolve().parents[2] / "jeo-code").resolve())
        candidates.append((ctx.home / ".jeo/global/node_modules/jeo-code").resolve())

    bun_bin = ctx.which("bun")
    if bun_bin:
        for cand in candidates:
            mem_cli = cand / "packages/jeo-mem/src/cli.ts"
            if mem_cli.is_file():
                return [bun_bin, str(mem_cli)], mem_cli
            jeo_entry = cand / "src/cli.ts"
            if (cand / "src/commands/jeox.ts").is_file() and jeo_entry.is_file():
                return [bun_bin, str(jeo_entry), "jeox"], mem_cli if mem_cli.is_file() else None

    if override is None:
        jeo_bin = ctx.which("jeo")
        if jeo_bin:
            try:
                pkg_root = Path(jeo_bin).resolve().parent.parent
                if (pkg_root / "src/commands/jeox.ts").is_file():
                    mem_cli = pkg_root / "packages/jeo-mem/src/cli.ts"
                    return [jeo_bin, "jeox"], (mem_cli if mem_cli.is_file() else None)
                if bun_bin and (pkg_root / "packages/jeo-mem/src/cli.ts").is_file():
                    mem_cli = pkg_root / "packages/jeo-mem/src/cli.ts"
                    return [bun_bin, str(mem_cli)], mem_cli
            except OSError:
                pass
    return None


def step_jeox(ctx: Ctx) -> dict:
    """Delegate per-repo `.jeo/db/jeo.db` indexing & MCP setup exclusively to `../jeo-code`."""
    notes = []
    bin_dir = ctx.home / ".local/bin"
    if not ctx.dry:
        bin_dir.mkdir(parents=True, exist_ok=True)
    flow_src = ctx.project / "scripts/workflow-log.py"
    if flow_src.is_file():
        flow_link = bin_dir / "jeo-flow-log"
        want_flow = str(flow_src)
        if flow_link.is_symlink() and os.readlink(flow_link) == want_flow:
            notes.append("jeo-flow-log symlink current")
        elif not ctx.dry and (not flow_link.exists() or flow_link.is_symlink()):
            tmp_f = flow_link.with_suffix(".tmp")
            tmp_f.unlink(missing_ok=True)
            os.symlink(want_flow, tmp_f)
            os.replace(tmp_f, flow_link)
            notes.append(f"jeo-flow-log symlink {flow_link}")

    resolved = _find_jeo_code_mem(ctx)
    if resolved is None:
        detail = "; ".join(notes + [".jeo/db/jeo.db is managed exclusively by ../jeo-code (unavailable)"])
        return result("skipped", detail)
    cmd_prefix, mem_cli = resolved

    if mem_cli is not None:
        link = bin_dir / "jeox"
        want = str(mem_cli)
        if link.is_symlink() and os.readlink(link) == want:
            notes.append("jeox symlink -> jeo-code current")
        elif ctx.dry:
            notes.append(f"jeox symlink would point {link} -> {want}")
        elif not link.exists() or link.is_symlink():
            if os.access(mem_cli, os.X_OK) is False:
                try:
                    mem_cli.chmod(0o755)
                except OSError:
                    pass
            tmp = link.with_suffix(".tmp")
            tmp.unlink(missing_ok=True)
            os.symlink(want, tmp)
            os.replace(tmp, link)
            notes.append(f"jeox symlink -> {want}")

    if (ctx.project / ".mex/graph.db").is_file() and not ctx.force_jeox:
        notes.append("skipped jeo-code build (.mex/graph.db present; pass --force-jeox to rebuild)")
    else:
        code, out = ctx.run([*cmd_prefix, "build", "--repo", str(ctx.project)], 300, ctx.project)
        notes.append("jeo-code build " + (tail(out) if code == 0 else f"exit {code}"))
        if code != 0:
            return result("failed", "; ".join(notes))

    oc = ctx.project / ".opencode/opencode.json"
    if oc.parent.is_dir() and not ctx.dry:
        try:
            cfg = json.loads(oc.read_text(encoding="utf-8")) if oc.is_file() else {}
        except json.JSONDecodeError:
            cfg = {}
        mcp = cfg.setdefault("mcp", {})
        want_oc = {"type": "local", "command": [*cmd_prefix, "mcp", "--repo", str(ctx.project)], "enabled": True}
        if mcp.get("jeox") != want_oc:
            mcp["jeox"] = want_oc
            oc.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            notes.append("opencode mcp jeox -> jeo-code")
        else:
            notes.append("opencode mcp jeox current")
    return result("ok", "; ".join(notes))


def step_zvec(ctx: Ctx) -> dict:
    if not ctx.which("zg"):
        return result("pending", f"zg not installed (npm install -g @zvec/zvec-grep@{ZVEC_GREP_VERSION})")
    if ctx.dry:
        return result("ok", f"would verify zg version {ZVEC_GREP_VERSION} and refresh the workspace index")
    code, out = ctx.run(["zg", "version"], 120, ctx.project)
    if code != 0:
        return result("failed", f"zg version exit {code}: {tail(out)}")
    version = out.strip()
    if version != ZVEC_GREP_VERSION:
        return result("failed", f"unsupported zg version {version or '<empty>'}; expected {ZVEC_GREP_VERSION}")
    cmd = ["zg", "index"]
    if not (ctx.project / ".zvec-grep").exists():
        cmd += ["--embedding", ZVEC_EMBEDDING]
    code, out = ctx.run(cmd, 1800, ctx.project)
    if code != 0:
        return result("failed", f"zg index exit {code}: {tail(out)}")
    code, out = ctx.run(["zg", "status", "--check-ready"], 120, ctx.project)
    if code != 0:
        return result("failed", f"zg index finished but not ready: {tail(out)}")
    return result("ok", "workspace index ready (incremental on re-run)")


def _install_python_wrapper(ctx: Ctx, bin_name: str, target_script: Path) -> Path | None:
    if ctx.dry or not target_script.is_file():
        return None
    bin_dir = ctx.home / ".local/bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    wrapper = bin_dir / bin_name
    content = f'#!/usr/bin/env bash\nexec "{sys.executable}" "{target_script}" "$@"\n'
    atomic_write(wrapper, content, mode=0o755)
    return wrapper


def step_second_brain(ctx: Ctx) -> dict:
    sb_env = ctx.env.get("JEO_SKILLS_SECOND_BRAIN", "").strip().lower()
    if sb_env in {"skip", "false", "0", "no", "off"}:
        return result("skipped", f"skipped by JEO_SKILLS_SECOND_BRAIN={sb_env}")
    if ctx.veto("JEO_SKILLS_APPROVE_KNOWLEDGE_HOOKS") or ctx.veto("JEO_SKILLS_APPROVE_KNOWLEDGE_DATA"):
        return result("skipped", "vetoed by JEO_SKILLS_APPROVE_KNOWLEDGE_HOOKS/DATA=false")
    setup = ctx.skill_script("obsidian-second-brain", "setup.py")
    if not setup:
        return result("pending", "obsidian-second-brain skill not installed under the skills root")
    missing = [t for t in BRAIN_TOOLS if not ctx.which(t)]
    if not any(ctx.which(h) for h in HOST_CLIS):
        missing.append("a host CLI (" + "/".join(HOST_CLIS) + ")")
    if missing:
        return result("pending", "missing prerequisites: " + ", ".join(missing))
    config = brain_config_path(ctx)
    if not config.exists():
        data = dict(BRAIN_DEFAULTS, vault=str(ctx.vault), inbox=str(ctx.inbox))
        if not ctx.dry:
            config.parent.mkdir(parents=True, exist_ok=True)
            ctx.vault.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(config, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(data, handle, indent=2)
                handle.write("\n")
    cmd = [sys.executable, str(setup), "--config", str(config)]
    if ctx.env.get("JEO_SECOND_BRAIN_SOURCE"):
        cmd += ["--source", ctx.env["JEO_SECOND_BRAIN_SOURCE"]]
    if ctx.repair:
        cmd.append("--repair")
    code, out = ctx.run(cmd, 900)
    if code != 0:
        if "explicit model identifier is required" in out and not ctx.env.get("JEO_SECOND_BRAIN_CONFIG"):
            return result("pending", "no host model configured (set SECOND_BRAIN_MODEL or model in host settings, then re-run)")
        return result("failed", f"second-brain setup exit {code}: {tail(out)}")
    notes: list[str] = []
    vault_ops = ctx.skill_script("obsidian-second-brain", "vault_ops.py")
    if vault_ops:
        wrapper = _install_python_wrapper(ctx, "second-brain", vault_ops)
        if wrapper:
            notes.append(f"cli {wrapper}")
        idx_code, _ = ctx.run([sys.executable, str(vault_ops), "--config", str(config), "init-indexes", "--json"], 120)
        if idx_code == 0 and not ctx.dry:
            notes.append("indexes ready")
    extra_note = f"; {', '.join(notes)}" if notes else ""
    return result("ok", f"vault {brain_vault(ctx)} (budget ${BRAIN_DEFAULTS['max_run_usd']}/run, "
                        f"${BRAIN_DEFAULTS['daily_budget_usd']}/day{extra_note})")


def _load_host_context_module(ctx: Ctx):
    candidates = [
        Path(__file__).resolve().parent / "setup-host-context.py",
        ctx.skills_root / "jeo-skill" / "scripts" / "setup-host-context.py",
    ]
    for candidate in candidates:
        if candidate.is_file():
            spec = importlib.util.spec_from_file_location("setup_host_context", str(candidate))
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                return mod
    return None


def step_host_context(ctx: Ctx) -> dict:
    mod = _load_host_context_module(ctx)
    if mod is None:
        return result("skipped", "setup-host-context.py not adjacent")
    repo_root = Path(__file__).resolve().parents[1]
    if not (repo_root / "hooks").is_dir():
        repo_root = None
    report = mod.sync_host_context(
        ctx.home,
        repo_root=repo_root,
        second_brain_config=str(brain_config_path(ctx)),
        second_brain_vault=str(brain_vault(ctx)),
        dry_run=ctx.dry,
        include_hooks=True,
        respect_veto=True,
        env=ctx.env,
    )
    if report.get("skipped"):
        return result("skipped", report.get("reason", "vetoed"))
    changed_count = len(report.get("changed") or [])
    host_count = len(report.get("hosts") or [])
    return result("ok", f"{changed_count} item(s) across {host_count} detected host(s)")


def _ensure_ontology_ops(ctx: Ctx) -> list[str]:
    notes: list[str] = []
    onto_ops = ctx.skill_script("open-ontologies", "onto_ops.py")
    if not onto_ops:
        return notes
    wrapper = _install_python_wrapper(ctx, "jeo-ontology", onto_ops)
    if wrapper:
        notes.append(f"cli {wrapper}")
    cmd = [sys.executable, str(onto_ops), "init-store", "--json"]
    proj_onto = ctx.project / "knowledge/ontology"
    if proj_onto.is_dir():
        cmd += ["--dir", str(proj_onto)]
    init_code, init_out = ctx.run(cmd, 120)
    if init_code == 0 and not ctx.dry:
        try:
            parsed = json.loads(init_out)
            if isinstance(parsed, dict):
                notes.append("store initialized" + (" with embeddings" if parsed.get("embeddings") else ""))
        except Exception:
            notes.append("store initialized")
    return notes


def step_ontologies(ctx: Ctx) -> dict:
    smoke = ctx.skill_script("open-ontologies", "smoke.py")
    binary = ctx.which("open-ontologies")
    if not binary:
        installer = ctx.skill_script("open-ontologies", "install.sh")
        if not installer:
            return result("pending", "open-ontologies skill not installed under the skills root")
        if not ctx.which("cargo"):
            return result("pending", "Rust toolchain (cargo) missing; needed to build open-ontologies")
        code, out = ctx.run(["bash", str(installer)], 3600)
        if code != 0:
            return result("failed", f"open-ontologies install.sh exit {code}: {tail(out)}")
        binary = ctx.which("open-ontologies")
        if not binary and not ctx.dry:
            return result("failed", "install.sh finished but open-ontologies is not on PATH")
        notes = _ensure_ontology_ops(ctx)
        suffix = f" ({'; '.join(notes)})" if notes else ""
        return result("ok", f"built and smoke-tested {binary or 'binary'}{suffix}")
    if not smoke:
        notes = _ensure_ontology_ops(ctx)
        suffix = f"; {'; '.join(notes)}" if notes else ""
        return result("ok", f"binary {binary} present (smoke helper unavailable{suffix})")
    code, out = ctx.run([sys.executable, str(smoke), "--binary", binary, "--json"], 300)
    if code != 0:
        return result("failed", f"smoke test exit {code}: {tail(out)}")
    notes = _ensure_ontology_ops(ctx)
    suffix = f" ({'; '.join(notes)})" if notes else ""
    return result("ok", f"binary {binary} passes the offline smoke test{suffix}")

def step_openspace(ctx: Ctx) -> dict:
    notes = []
    if ctx.veto("JEO_SKILLS_APPROVE_OPENSPACE"):
        notes.append("install vetoed")
    else:
        installer = ctx.skill_script("openspace", "install-openspace.sh")
        if not installer:
            return result("pending", "openspace skill not installed under the skills root")
        if (ctx.home / ".agents/venvs/openspace/bin/openspace-mcp").exists():
            notes.append("runtime already installed")
        else:
            code, out = ctx.run(["bash", str(installer)], 900)
            if code != 0:
                return result("failed", f"install-openspace.sh exit {code}: {tail(out)}")
            notes.append("runtime installed")
    if ctx.veto("JEO_SKILLS_APPROVE_SKILL_ROUTING_HOOKS") or ctx.veto("JEO_SKILLS_APPROVE_ALL_HOOKS_MCP"):
        notes.append("routing hooks vetoed")
        return result("skipped", ", ".join(notes))
    hooks = ctx.skill_script("openspace", "route-hooks.py")
    if not hooks:
        return result("pending", ", ".join(notes + ["route-hooks.py missing"]))
    code, out = ctx.run([sys.executable, str(hooks), "install"], 120)
    if code != 0:
        return result("failed", f"route-hooks.py install exit {code}: {tail(out)}")
    notes.append("prompt-time routing hooks installed")
    return result("ok", ", ".join(notes))


RTK_HOOK_TOKENS = ("rtk hook", "rtk-rewrite")
PROMPT_ROUTE_TOKENS = ("openspace-route.sh", "jev-plugin.mjs", "jev-hook.mjs", "jev-control-plane")


def account_home() -> Path | None:
    """The account's home from the password database, not $HOME.

    A staging run sets HOME and --home to the same temp dir, so comparing against $HOME
    would treat it as the real home and follow an inherited CLAUDE_CONFIG_DIR /
    ORCA_USER_DATA_PATH into the operator's live settings.
    """
    try:
        import pwd

        return Path(pwd.getpwuid(os.getuid()).pw_dir).resolve()
    except (ImportError, KeyError, OSError):
        return None


def _within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (OSError, ValueError):
        return False


def claude_config_homes(ctx: Ctx, include_missing_default: bool = False) -> list[tuple[str, Path]]:
    """(label, dir) for every config home Claude Code may be started with.

    ~/.claude is the default, but CLAUDE_CONFIG_DIR and Orca's per-profile homes
    (``<orca data>/claude-profiles/*/home``) redirect Claude Code completely: a hook written
    only to ~/.claude never runs there. Mirrors openspace ``route-hooks.py redirected_homes``.
    A sandboxed ``--home`` other than the real home only counts directories inside it, so a
    test or staging run never patches the operator's live settings.
    """
    real_home = ctx.home == account_home()
    found: list[tuple[str, Path]] = []
    seen: set[Path] = set()

    def add(label: str, directory: Path, need_settings: bool) -> None:
        try:
            resolved = directory.expanduser().resolve()
        except OSError:
            return
        if resolved in seen or (not real_home and not _within(resolved, ctx.home)):
            return
        if need_settings and not (resolved / "settings.json").is_file():
            return
        seen.add(resolved)
        found.append((label, resolved))

    default = (ctx.home / ".claude").resolve()
    seen.add(default)
    if default.is_dir() or include_missing_default:
        found.append(("claude", default))
    raw_orca = ctx.env.get("ORCA_USER_DATA_PATH", "").strip()
    if raw_orca:
        orca = Path(raw_orca)
    elif sys.platform == "darwin":
        orca = ctx.home / "Library/Application Support/orca"
    else:
        orca = Path(ctx.env.get("XDG_CONFIG_HOME") or ctx.home / ".config") / "orca"
    for profile in sorted((orca / "claude-profiles").glob("*/home")):
        add(f"claude@orca-{profile.parent.name[:8]}", profile, need_settings=True)
    raw = ctx.env.get("CLAUDE_CONFIG_DIR", "").strip()
    if raw and Path(raw).expanduser().is_dir():
        add("claude@claude_config_dir", Path(raw), need_settings=False)
    return found


def _settings_hook_commands(settings: Path, event: str) -> list[str]:
    try:
        data = json.loads(settings.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    hooks = data.get("hooks") if isinstance(data, dict) else None
    groups = hooks.get(event) if isinstance(hooks, dict) else None
    out: list[str] = []
    for group in groups if isinstance(groups, list) else []:
        for hook in (group.get("hooks") or []) if isinstance(group, dict) else []:
            if isinstance(hook, dict) and isinstance(hook.get("command"), str):
                out.append(hook["command"])
    return out


def settings_has_hook(settings: Path, event: str, tokens: tuple[str, ...]) -> bool:
    return any(tok in cmd for cmd in _settings_hook_commands(settings, event) for tok in tokens)


def step_rtk_semble(ctx: Ctx) -> dict:
    has_rtk = bool(ctx.which("rtk"))
    has_semble = bool(ctx.which("semble"))
    if not has_rtk:
        missing = ["rtk"] + ([] if has_semble else ["semble"])
        return result("pending", "not installed: " + ", ".join(missing) + " (run the full-tools helper)")
    semble_note = "semble CLI present" if has_semble else "semble not installed (optional)"
    if ctx.veto("JEO_SKILLS_APPROVE_ALL_HOOKS_MCP"):
        return result("skipped", f"rtk hook registration vetoed; {semble_note}")
    homes = claude_config_homes(ctx, include_missing_default=bool(ctx.which("claude")))
    if not homes:
        return result("ok", f"rtk present; {semble_note}; no Claude Code settings to patch")
    default = (ctx.home / ".claude").resolve()
    registered, present = [], []
    for label, directory in homes:
        if settings_has_hook(directory / "settings.json", "PreToolUse", RTK_HOOK_TOKENS):
            present.append(label)
            continue
        env = dict(ctx.env)
        # rtk writes to $CLAUDE_CONFIG_DIR when set, else ~/.claude: pin it per home.
        if directory == default:
            env.pop("CLAUDE_CONFIG_DIR", None)
        else:
            env["CLAUDE_CONFIG_DIR"] = str(directory)
        code, out = ctx.run(["rtk", "init", "-g", "--auto-patch"], 120, env=env)
        if code != 0:
            return result("failed", f"rtk init ({label}) exit {code}: {tail(out)}")
        # Exit 0 is not proof: an older rtk or a settings rewrite can leave no hook behind.
        if not ctx.dry and not settings_has_hook(directory / "settings.json", "PreToolUse", RTK_HOOK_TOKENS):
            return result("failed", f"rtk init ({label}) exited 0 but no PreToolUse rtk hook landed in "
                                    f"{directory / 'settings.json'}: {tail(out)}")
        registered.append(label)
    parts = []
    if registered:
        parts.append(("rtk hook would be registered in " if ctx.dry else "rtk hook registered in ")
                     + ", ".join(registered))
    if present:
        parts.append("already present in " + ", ".join(present))
    return result("ok", "; ".join(parts) + f"; {semble_note}")


def step_jev(ctx: Ctx) -> dict:
    agents = ctx.home / ".agents/jev/agents.json"
    if not agents.is_file():
        return result("skipped", "Jev not installed; the jev step stays inert (rules order unchanged)")
    try:
        profiles = json.loads(agents.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return result("failed", f"unreadable {agents}: {exc}")
    return result("ok", f"{len(profiles)} host profile(s) bound; runs after rtk and semble when enabled")


def _resolve_git_hooks_dir(project: Path) -> Path | None:
    """Resolve the git hooks directory for both standard repos and linked git worktrees."""
    dot_git = project / ".git"
    if dot_git.is_dir():
        return dot_git / "hooks"
    if dot_git.is_file():
        try:
            first = dot_git.read_text(encoding="utf-8").splitlines()[0].strip()
        except (OSError, IndexError, ValueError):
            return None
        if not first.startswith("gitdir:"):
            return None
        raw_gitdir = first.split(":", 1)[1].strip()
        if not raw_gitdir:
            return None
        gitdir = Path(raw_gitdir)
        if not gitdir.is_absolute():
            gitdir = (project / gitdir).resolve()
        commondir_file = gitdir / "commondir"
        if commondir_file.is_file():
            try:
                raw_common = commondir_file.read_text(encoding="utf-8").strip()
                if raw_common:
                    common = Path(raw_common)
                    if not common.is_absolute():
                        common = (gitdir / common).resolve()
                    return common / "hooks"
            except OSError:
                pass
        return gitdir / "hooks"
    return None


def step_refresh(ctx: Ctx) -> dict:
    hooks_dir = _resolve_git_hooks_dir(ctx.project)
    if hooks_dir is None:
        return result("skipped", "not a git repository; schedules and installer re-run still refresh")
    notes = []
    if (ctx.project / ".mex").is_dir() and ctx.which("mex-agent"):
        code, out = ctx.run(["mex-agent", "watch"], 60, ctx.project)
        if code != 0:
            return result("failed", f"mex-agent watch exit {code}: {tail(out)}")
        notes.append("mex post-commit hook")
    if ctx.which("zg"):
        hook = hooks_dir / "post-commit"
        existing = hook.read_text(encoding="utf-8") if hook.is_file() else ""
        first = existing.splitlines()[0] if existing else "#!/bin/sh"
        if first.startswith("#!") and not any(s in first for s in ("sh", "bash")):
            notes.append("zg hook skipped (post-commit is not a shell script)")
        else:
            block = (
                '(if [ -x "$HOME/.local/bin/ctx" ]; then '
                '"$HOME/.local/bin/ctx" refresh --scope zvec >/dev/null 2>&1 & '
                'elif command -v zg >/dev/null 2>&1 && [ -d .zvec-grep ]; then '
                'zg index >/dev/null 2>&1 & fi)'
            )
            if HOOK_START in existing:
                head, _, rest = existing.partition(HOOK_START)
                body = rest.partition(HOOK_END)[2].lstrip("\n")
                new = head + f"{HOOK_START}\n{block}\n{HOOK_END}\n" + body
            elif existing:
                lines = existing.splitlines(keepends=True)
                new = (lines[0] if first.startswith("#!") else "#!/bin/sh\n") \
                    + f"{HOOK_START}\n{block}\n{HOOK_END}\n" \
                    + "".join(lines[1:] if first.startswith("#!") else lines)
            else:
                new = f"#!/bin/sh\n{HOOK_START}\n{block}\n{HOOK_END}\n"
            if new != existing and not ctx.dry:
                hooks_dir.mkdir(parents=True, exist_ok=True)
                atomic_write(hook, new, 0o755)
            notes.append("zg post-commit refresh")
    return result("ok", ", ".join(notes) if notes else "nothing to hook (mex/zg absent)")



_PI_HOST_SKILL_FLAGS: tuple[tuple[str, str], ...] = (
    ("enabled", "true"),
    ("enableClaudeUser", "false"),
    ("enableClaudeProject", "false"),
    ("enableCodexUser", "false"),
    ("enablePiUser", "true"),
    ("enablePiProject", "true"),
    ("enableAgentsUser", "true"),
    ("enableAgentsProject", "true"),
)


def _update_yaml_section_keys(lines: list[str], section: str, updates: tuple[tuple[str, str], ...]) -> list[str]:
    """Update or insert scalar keys under a top-level YAML mapping block, preserving other keys/lists."""
    desired = dict(updates)
    start = next((i for i, ln in enumerate(lines) if ln.startswith(f"{section}:") and ln.strip() == f"{section}:"), None)
    if start is None:
        out = list(lines)
        out.append(f"{section}:")
        for key, val in updates:
            out.append(f"  {key}: {val}")
        return out

    end = len(lines)
    for i in range(start + 1, len(lines)):
        stripped = lines[i].strip()
        if stripped and not stripped.startswith("#") and not lines[i][0].isspace():
            end = i
            break

    block = lines[start + 1 : end]
    indent = "  "
    for ln in block:
        s = ln.lstrip()
        if s and not s.startswith("#") and len(ln) > len(s):
            indent = ln[: len(ln) - len(s)]
            break

    seen: set[str] = set()
    new_block: list[str] = []
    for ln in block:
        if ln.startswith(indent) and len(ln) > len(indent) and not ln[len(indent)].isspace():
            key_part, sep, _ = ln.strip().partition(":")
            if sep and key_part in desired:
                seen.add(key_part)
                new_block.append(f"{indent}{key_part}: {desired[key_part]}")
                continue
        new_block.append(ln)
    for key, val in updates:
        if key not in seen:
            new_block.append(f"{indent}{key}: {val}")
    return lines[: start + 1] + new_block + lines[end:]


def _ensure_yaml_list_item(lines: list[str], section: str, item: str) -> list[str]:
    """Ensure a string item exists in a top-level YAML list (e.g. disabledProviders)."""
    for i, ln in enumerate(lines):
        if ln.startswith(f"{section}:") and not ln[0].isspace():
            rest = ln[len(section) + 1 :].strip()
            if rest == "[]":
                return lines[:i] + [f"{section}:", f"  - {item}"] + lines[i + 1 :]
            if rest.startswith("[") and rest.endswith("]"):
                items = [p.strip().strip("'\"") for p in rest[1:-1].split(",") if p.strip()]
                if item in items:
                    return lines
                items.append(item)
                return lines[:i] + [f"{section}: [{', '.join(items)}]"] + lines[i + 1 :]
            end = len(lines)
            for j in range(i + 1, len(lines)):
                stripped = lines[j].strip()
                if stripped and not stripped.startswith("#") and not lines[j][0].isspace():
                    end = j
                    break
            block = lines[i + 1 : end]
            existing = {
                ln2.strip()[2:].strip().strip("'\"")
                for ln2 in block
                if ln2.strip().startswith("- ")
            }
            if item in existing:
                return lines
            return lines[:end] + [f"  - {item}"] + lines[end:]
    return list(lines) + [f"{section}:", f"  - {item}"]


def _isolate_pi_family_config(ctx: Ctx, host: str, cfg_path: Path) -> str:
    if cfg_path.is_symlink():
        return f"{host}: skipped (symlinked config)"
    old = cfg_path.read_text(encoding="utf-8") if cfg_path.is_file() else ""
    lines = old.splitlines()
    lines = _update_yaml_section_keys(lines, "skills", _PI_HOST_SKILL_FLAGS)
    lines = _ensure_yaml_list_item(lines, "disabledProviders", "claude-plugins")
    new = "\n".join(lines).rstrip() + "\n"
    if new == old:
        return f"{host}: current"
    if ctx.dry:
        return f"{host}: would isolate skills in {cfg_path}"
    mode = cfg_path.stat().st_mode & 0o777 if cfg_path.is_file() else 0o600
    atomic_write(cfg_path, new, mode)
    return f"{host}: isolated ({cfg_path})"


def _isolate_jeo_config(ctx: Ctx, cfg_path: Path) -> str:
    if cfg_path.is_symlink():
        return "jeo: skipped (symlinked config)"
    data: dict = {}
    if cfg_path.is_file():
        try:
            parsed = json.loads(cfg_path.read_text(encoding="utf-8"))
            if not isinstance(parsed, dict):
                return "jeo: skipped (non-object config.json)"
            data = parsed
        except (OSError, ValueError):
            return "jeo: skipped (unreadable config.json)"
    skills_cfg = data.get("skills")
    if skills_cfg is not None and not isinstance(skills_cfg, dict):
        return "jeo: skipped (non-object skills block)"
    desired = dict(skills_cfg or {})
    if desired.get("includeForeignDirs") is False and desired.get("enableClaude") is False:
        return "jeo: current"
    desired["includeForeignDirs"] = False
    desired["enableClaude"] = False
    data["skills"] = desired
    if ctx.dry:
        return f"jeo: would isolate skills in {cfg_path}"
    mode = cfg_path.stat().st_mode & 0o777 if cfg_path.is_file() else 0o600
    atomic_write(cfg_path, json.dumps(data, indent=2, ensure_ascii=False) + "\n", mode)
    return f"jeo: isolated ({cfg_path})"


def _prune_redundant_shared_links(ctx: Ctx) -> list[str]:
    shared_targets = {
        ctx.skills_root.resolve(),
        (ctx.home / ".agents/skills").resolve(),
        ctx.skills_root.absolute(),
        (ctx.home / ".agents/skills").absolute(),
    }
    notes: list[str] = []
    for label, root in (
        ("opencode", ctx.home / ".config/opencode/skills"),
        ("cursor", ctx.home / ".cursor/skills"),
        ("jeo", ctx.home / ".jeo/skills"),
        ("jeobts", ctx.home / ".jeobts/skills"),
    ):
        if root.is_symlink() or not root.is_dir():
            continue
        pruned = 0
        for entry in sorted(root.iterdir()):
            if not entry.is_symlink():
                continue
            try:
                raw = Path(os.readlink(entry))
                direct = Path(os.path.abspath(raw if raw.is_absolute() else (root / raw)))
                resolved = entry.resolve()
            except OSError:
                continue
            if any(
                cand == target or target in cand.parents
                for cand in (direct, resolved)
                for target in shared_targets
            ):
                if not ctx.dry:
                    entry.unlink()
                pruned += 1
        if pruned:
            verb = "would prune" if ctx.dry else "pruned"
            notes.append(f"{label}: {verb} {pruned} redundant shared-root link(s)")
    return notes


def step_host_isolation(ctx: Ctx) -> dict:
    if ctx.env.get("JEO_SKILLS_HOST_ISOLATION", "").strip().lower() in ("skip", "false", "0"):
        return result("skipped", "JEO_SKILLS_HOST_ISOLATION=skip")
    notes: list[str] = []
    for host in ("jeopi", "omp", "gjc"):
        agent_dir = ctx.home / f".{host}/agent"
        cfg_path = agent_dir / "config.yml"
        if cfg_path.is_file() or agent_dir.is_dir() or ctx.which(host):
            notes.append(_isolate_pi_family_config(ctx, host, cfg_path))
    jeo_dir = ctx.home / ".jeo"
    if (jeo_dir / "config.json").is_file() or jeo_dir.is_dir() or ctx.which("jeo"):
        notes.append(_isolate_jeo_config(ctx, jeo_dir / "config.json"))
    notes.extend(_prune_redundant_shared_links(ctx))
    return result("ok", "; ".join(notes) if notes else "no installed hosts required skill isolation")

def host_rule_targets(ctx: Ctx) -> list[tuple[str, Path, str]]:
    """Return (label, path, mode) for installed host instruction files."""
    targets: list[tuple[str, Path, str]] = []
    host_globals = (
        ("agy", ctx.home / ".gemini", ctx.home / ".gemini/GEMINI.md", ("agy",)),
        ("claude", ctx.home / ".claude", ctx.home / ".claude/CLAUDE.md", ("claude",)),
        ("codex", ctx.home / ".codex", ctx.home / ".codex/AGENTS.md", ("codex",)),
        ("pi", ctx.home / ".pi/agent", ctx.home / ".pi/agent/AGENTS.md", ("pi",)),
        ("gjc", ctx.home / ".gjc/agent", ctx.home / ".gjc/agent/AGENTS.md", ("gjc",)),
        ("opencode", ctx.home / ".config/opencode", ctx.home / ".config/opencode/AGENTS.md", ("opencode",)),
    )
    for label, host_dir, target, bins in host_globals:
        if host_dir.is_dir() or any(ctx.which(b) for b in bins):
            targets.append((label, target, "pointer"))
    if (ctx.project / ".cursor").is_dir() or (ctx.home / ".cursor").is_dir() or ctx.which("cursor"):
        targets.append(("cursor", ctx.project / ".cursor/rules/jeo-workflows.mdc", "rule"))
    return targets


def step_rules(ctx: Ctx) -> dict:
    global_only = bool(getattr(ctx.args, "global_only", False))
    global_text = rule_text(ctx)
    pointer = POINTER_TEMPLATE.replace("{rule}", RULE_NAME)
    changed = []
    global_rule = ctx.home / ".agents/rules" / RULE_NAME
    changed.append(f"{global_rule}: {upsert_rule_file(ctx, global_rule, global_text, custom_workflow=False)}")

    if not global_only:
        wf, preserved_custom = resolve_project_workflow(ctx)
        is_custom = bool(wf.get("custom"))
        proj_text = project_rule_text(ctx, wf)
        project_rule = ctx.project / ".agents/rules" / RULE_NAME
        if preserved_custom and project_rule.is_file():
            changed.append(f"{project_rule}: preserved (customWorkflow)")
        else:
            changed.append(f"{project_rule}: {upsert_rule_file(ctx, project_rule, proj_text, custom_workflow=is_custom)}")

        anchors = [ctx.project / n for n in ("AGENTS.md", "CLAUDE.md") if (ctx.project / n).is_file()]
        # A CLAUDE.md that only imports AGENTS.md already carries its pointer block; a second copy
        # would load the same text twice on every prompt.
        if (ctx.project / "AGENTS.md").is_file() and ctx.project / "CLAUDE.md" in anchors \
                and any(ln.strip() == "@AGENTS.md" for ln in (ctx.project / "CLAUDE.md").read_text(encoding="utf-8").splitlines()):
            anchors.remove(ctx.project / "CLAUDE.md")
        for anchor in anchors or [ctx.project / "AGENTS.md"]:
            changed.append(f"{anchor.name}: {upsert_block(ctx, anchor, pointer)}")
    else:
        preserved_custom = False
        is_custom = False
        proj_text = global_text

    for label, target, mode in host_rule_targets(ctx):
        if global_only and mode == "rule":
            continue
        if mode == "rule":
            if preserved_custom and target.is_file():
                status = "preserved (customWorkflow)"
            else:
                status = upsert_rule_file(ctx, target, proj_text if is_custom else global_text,
                                          custom_workflow=is_custom if is_custom else None)
        else:
            status = upsert_block(ctx, target, pointer)
        changed.append(f"{label} {target}: {status}")
    return result("ok", "; ".join(changed))


COMPONENTS = {
    "c1_system_prompt": ("AGENTS.md", "CLAUDE.md"),
    "c2_guardrails": (".agents/rules",),
    "c3_memory": (".mex", "knowledge"),
    "c4_tool_guidance": (".agents/rules/" + RULE_NAME,),
    "c5_subagents": (".claude/agents",),
    "c6_skills": (".agents/skills", ".claude/skills"),
    "c7_scripts": ("scripts",),
    "c8_plugins_hooks": (".claude/settings.json", ".git/hooks/post-commit"),
}


def step_harness2(ctx: Ctx) -> dict:
    preflight = ctx.skill_script("harness2", "preflight.py")
    pre = "unavailable"
    if preflight:
        code, out = ctx.run([sys.executable, str(preflight), "--bench", "method", "--json"], 60)
        pre = "ok" if code == 0 else f"exit {code}"
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    global_path = ctx.home / ".agents/harness/workspace.json"
    if not ctx.dry and not global_path.is_symlink():
        global_manifest = {
            "version": 1,
            "scope": "global",
            "mode": "method",
            "updated": now_iso,
            "default_workflow": {
                "custom": False,
                "order": list(DEFAULT_WORKFLOW_ORDER),
                "openspace_enabled": True,
                "jev_enabled": True,
                "jev_profile": None,
                "skills_root": str(ctx.skills_root),
            },
        }
        atomic_write(global_path, json.dumps(global_manifest, indent=2, sort_keys=True) + "\n")

    wf, preserved_custom = resolve_project_workflow(ctx)
    manifest = {
        "version": 1, "mode": "method", "project": str(ctx.project),
        "updated": now_iso,
        "preflight_method": pre,
        "components": {k: [p for p in paths if (ctx.project / p).exists()] for k, paths in COMPONENTS.items()},
        "workflow": wf,
        "workflow_status": {k: v["status"] for k, v in ctx.results.items()},
        "benchmarks": "on demand: need Vertex credentials, Docker and explicit approval",
    }
    path = ctx.project / ".harness2/workspace.json"
    text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    if not ctx.dry and not path.is_symlink():
        atomic_write(path, text)
    mode_tag = "custom-preserved" if preserved_custom else ("custom" if wf.get("custom") else "global-default")
    return result("ok", f"{path} (method-mode component map, workflow={mode_tag}, preflight {pre})")


# Hosts whose rule loading was read from the installed harness source, not assumed.
RULE_LOADERS = (
    ("jeopi", "frontmatter rules from .agents/rules (project walk-up and ~/.agents/rules); "
              "injected into the system prompt only when alwaysApply is true"),
    ("jeo", "raw guidance files from .agents/rules and ~/.agents/rules (frontmatter shown as text)"),
    ("other hosts", "the pointer block in the project's AGENTS.md / CLAUDE.md (not exercised here)"),
)


def check_rule_file(path: Path, expected: str, label: str, allow_custom: bool = False) -> dict:
    """Read-only: would a harness that honours frontmatter inject this rule file?"""
    entry = {"target": label, "path": str(path)}
    if not path.is_file():
        return {**entry, "state": "missing", "detail": "run setup-workspace.py to create it"}
    fm, rest = split_frontmatter(path.resolve().read_text(encoding="utf-8"))
    keys = {frontmatter_key(line): line.split(":", 1)[1].strip() for line in fm or [] if frontmatter_key(line)}
    if fm is None or keys.get("alwaysApply", "").lower() != "true":
        return {**entry, "state": "inert",
                "detail": "no `alwaysApply: true` frontmatter; jeopi skips it. Re-run setup-workspace.py"}
    if START not in rest or END not in rest:
        return {**entry, "state": "inert", "detail": "marker block missing; re-run setup-workspace.py"}
    if allow_custom and keys.get("customWorkflow", "").lower() == "true":
        return {**entry, "state": "ok", "detail": "alwaysApply true, customWorkflow preserved"}
    if rest.partition(START)[2].partition(END)[0].strip() != expected.strip():
        return {**entry, "state": "stale", "detail": "rule text differs from this installer's; re-run to refresh"}
    return {**entry, "state": "ok", "detail": "alwaysApply true, marker block current"}


def check_pointer(project: Path) -> dict:
    entry = {"target": "project pointer", "path": str(project)}
    for name in ("AGENTS.md", "CLAUDE.md"):
        path = project / name
        if path.is_file() and START in path.resolve().read_text(encoding="utf-8"):
            return {**entry, "path": str(path), "state": "ok", "detail": f"{name} carries the workflow pointer"}
    return {**entry, "state": "missing", "detail": "no AGENTS.md / CLAUDE.md pointer block; run setup-workspace.py"}


def check_pointer_block(path: Path, expected_pointer: str, label: str) -> dict:
    entry = {"target": label, "path": str(path)}
    if not path.is_file():
        return {**entry, "state": "missing", "detail": "run setup-workspace.py to create it"}
    text = path.resolve().read_text(encoding="utf-8")
    if START not in text or END not in text:
        return {**entry, "state": "missing", "detail": "JEO-WORKFLOWS pointer block missing; run setup-workspace.py"}
    if text.partition(START)[2].partition(END)[0].strip() != expected_pointer.strip():
        return {**entry, "state": "stale", "detail": "pointer block differs from this installer's; re-run to refresh"}
    return {**entry, "state": "ok", "detail": "marker block current"}


LOCAL_BACKEND_DEFAULTS = {
    "local": "http://127.0.0.1:8017",
    "ollama": "http://127.0.0.1:11434",
    "lmstudio": "http://127.0.0.1:1234",
}
LOOPBACK_HOSTS = ("127.0.0.1", "localhost", "::1", "0.0.0.0")
PROBE_PROMPT = "Use the semble skill to search this codebase for where the workflow rules are loaded"


def _read_env_file(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return out
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        out[key.strip()] = value
    return out


def resolve_jev_profile(ctx: Ctx, wf: dict, host: str = "claude") -> tuple[str | None, str]:
    """The profile the prompt hook would use for ``host`` here, and where it came from."""
    if wf.get("custom") and wf.get("jev_enabled") is False:
        return None, "disabled by the project override"
    if wf.get("custom") and isinstance(wf.get("jev_profile"), str) and wf["jev_profile"].strip():
        return wf["jev_profile"].strip(), "project override"
    env_profile = ctx.env.get("JEV_PROFILE", "").strip()
    if env_profile:
        return env_profile, "JEV_PROFILE"
    try:
        agents = json.loads((ctx.home / ".agents/jev/agents.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None, "Jev not installed"
    entry = agents.get(host) if isinstance(agents, dict) else None
    profile = entry.get("profile") if isinstance(entry, dict) else None
    if isinstance(profile, str) and profile.strip():
        return profile.strip(), f"agents.json[{host}]"
    return None, f"no agents.json binding for {host}"


def _loopback_reachable(url: str, timeout: float = 1.5) -> tuple[bool | None, str]:
    """TCP-connect a loopback endpoint (sends no data). None when the URL is not loopback."""
    import socket
    from urllib.parse import urlsplit

    try:
        parts = urlsplit(url)
        host, port = parts.hostname or "", parts.port or (443 if parts.scheme == "https" else 80)
    except ValueError:
        return None, url
    if host not in LOOPBACK_HOSTS:
        return None, f"{host}:{port}"
    try:
        with socket.create_connection(("127.0.0.1" if host == "0.0.0.0" else host, port), timeout=timeout):
            return True, f"{host}:{port}"
    except OSError:
        return False, f"{host}:{port}"


def _local_endpoint(base: dict[str, str], local: dict[str, str]) -> str:
    """Mirror jev-harness describeBackend('local') endpoint precedence."""
    def cfg(key: str) -> str | None:
        return local.get(key) if key in local else base.get(key)

    mode = base.get("JEV_MODE") or "api"
    endpoint = (cfg("JEV_ENDPOINT") if mode == "local" else None) or cfg("JEV_LOCAL_ENDPOINT")
    if endpoint:
        return endpoint
    engine = cfg("JEV_LOCAL_ENGINE") or ""
    model = (cfg("JEV_LOCAL_MODEL") if (local or mode == "local") else None) or ""
    is_qev = engine == "qev" or (not engine and bool(re.search(r"(?:^|/)(?:qev|h2o-lightning)", model, re.I))) \
        or (not engine and not model)
    is_jevos = not is_qev and (engine == "jevos" or (not engine and bool(re.match(r"jevos", model, re.I))))
    return "http://127.0.0.1:8017/v1/systemone" if (is_qev or is_jevos) else "http://127.0.0.1:8763/v1/systemone"


def jev_backend_check(ctx: Ctx, wf: dict) -> dict:
    """Probe the backend the prompt hook really uses: it routes local-only, so the
    route-skills chain ([backend] + fallback) is filtered to `local` exactly like the harness."""
    entry = {"target": "runtime:jev-backend", "path": str(ctx.home / ".agents/jev/profiles")}
    profile, source = resolve_jev_profile(ctx, wf)
    if not profile:
        return {**entry, "state": "skipped", "detail": source}
    profiles = ctx.home / ".agents/jev/profiles"
    base = _read_env_file(profiles / f"{profile}.env")
    entry["path"] = str(profiles / f"{profile}.env")
    if not base:
        return {**entry, "state": "missing", "detail": f"profile `{profile}` ({source}) has no profile file"}
    if base.get("JEV_ENABLED", "").lower() != "true" or base.get("JEV_RUNTIME_MODE", "").lower() == "off":
        return {**entry, "state": "skipped", "detail": f"profile `{profile}` ({source}) is disabled"}
    primary = base.get("JEV_ROUTE_SKILLS_BACKEND") or base.get("JEV_MODE") or "api"
    chain = [primary] + [k.strip() for k in (base.get("JEV_ROUTE_SKILLS_FALLBACK") or "").split(",")
                         if k.strip() and k.strip() != primary]
    if "local" not in chain:
        return {**entry, "state": "degraded",
                "detail": (f"profile `{profile}` ({source}) route-skills chain {chain} has no `local` backend: "
                           "the prompt hook and `route-skills --local-only` only route locally, so only "
                           "OpenSpace answers. Add `local` to JEV_ROUTE_SKILLS_FALLBACK or run a local backend")}
    endpoint = _local_endpoint(base, _read_env_file(profiles / f"{profile}.local.env"))
    up, where = _loopback_reachable(endpoint)
    if up is None:
        return {**entry, "state": "degraded",
                "detail": f"profile `{profile}` `local` endpoint {where} is not loopback: local-only routing refuses it"}
    if up:
        return {**entry, "state": "ok", "detail": f"profile `{profile}` ({source}) `local` backend answers on {where}"}
    agents_dir = ctx.home / "Library/LaunchAgents"
    labels = [p.stem for p in sorted(agents_dir.glob("com.jeo-skills.*.plist"))
              if p.stem.rsplit(".", 1)[-1] in ("qev-server", "qev-gateway", "bge-m3-embed", "bge-reranker-v2-m3")]
    if labels:
        fix = ("for l in " + " ".join(labels) + "; do launchctl enable gui/$(id -u)/$l; "
               "launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/$l.plist; done")
    else:
        fix = f"bash ~/.agents/jev/jev-setup.sh --profile {shlex.quote(profile)} --install-daemon"
    return {**entry, "state": "degraded",
            "detail": (f"profile `{profile}` ({source}) `local` backend {where} is down: prompt-time skill "
                       f"routing degrades to the offline lexical index. Restart: {fix}")}


def probe_prompt_hook(ctx: Ctx, wrapper: Path, timeout: int = 25) -> dict:
    """Pipe one sample prompt through the installed routing wrapper as Claude Code would."""
    entry = {"target": "runtime:prompt-route-probe", "path": str(wrapper)}
    event = json.dumps({"hook_event_name": "UserPromptSubmit", "session_id": "jeo-verify-probe",
                        "cwd": str(ctx.project), "prompt": PROBE_PROMPT})
    started = datetime.now(timezone.utc)
    try:
        proc = subprocess.run(["/bin/sh", str(wrapper), "claude"], input=event, env=ctx.env,
                              cwd=str(ctx.project) if ctx.project.is_dir() else None,
                              capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {**entry, "state": "degraded", "detail": f"routing hook timed out after {timeout}s"}
    except OSError as exc:
        return {**entry, "state": "missing", "detail": f"routing hook could not run: {exc}"}
    ms = int((datetime.now(timezone.utc) - started).total_seconds() * 1000)
    note = ""
    try:
        payload = json.loads(proc.stdout) if proc.stdout.strip() else {}
        note = ((payload.get("hookSpecificOutput") or {}).get("additionalContext") or "") if isinstance(payload, dict) else ""
    except ValueError:
        note = proc.stdout.strip()
    if note.strip():
        first = note.strip().splitlines()[0][:160]
        return {**entry, "state": "ok", "detail": f"{ms} ms: {first}"}
    return {**entry, "state": "degraded",
            "detail": f"{ms} ms: hook ran (exit {proc.returncode}) but injected no routing note for a prompt naming a skill"}


JEVGREP_PROVIDERS = frozenset({"vercel", "typesafe", "openrouter", "opencode", "custom"})
NATIVE_JEV_HOOK_TOKENS = ("jev-plugin.mjs", "jev-hook.mjs", "jev-cursor-adapter.mjs")


def _jevgrep_credentials_path(ctx: Ctx) -> Path:
    xdg = ctx.env.get("XDG_CONFIG_HOME", "").strip()
    if xdg:
        return Path(xdg).expanduser() / "jevgrep" / "credentials.json"
    if os.name == "nt":
        base = ctx.env.get("APPDATA", "").strip()
        root = Path(base) if base else (ctx.home / "AppData" / "Roaming")
        return root / "jevgrep" / "credentials.json"
    return ctx.home / ".config" / "jevgrep" / "credentials.json"


def jevgrep_runtime_check(ctx: Ctx) -> dict:
    """Offline check for optional remote `jevgrep` (`jg`); never runs jg or leaks secrets."""
    cred_path = _jevgrep_credentials_path(ctx)
    entry = {"target": "runtime:jevgrep", "path": str(cred_path)}
    if not ctx.which("jg"):
        return {
            **entry,
            "state": "skipped",
            "detail": "optional remote discovery: jg not installed; local fallbacks: semble, zg, jeo-skill search",
        }
    if cred_path.is_file():
        try:
            raw = json.loads(cred_path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("not an object")
            api_key = raw.get("apiKey")
            provider = raw.get("provider", "vercel")
            if not isinstance(api_key, str) or not api_key.strip() or provider not in JEVGREP_PROVIDERS:
                raise ValueError("invalid credentials")
            if provider == "custom" and not (
                isinstance(raw.get("baseURL"), str) and raw["baseURL"].strip()
                and isinstance(raw.get("model"), str) and raw["model"].strip()
            ):
                raise ValueError("incomplete custom endpoint")
            return {
                **entry,
                "state": "ok",
                "detail": f"optional remote discovery: jg installed and authenticated (provider={provider})",
            }
        except (OSError, ValueError, TypeError):
            pass
    return {
        **entry,
        "state": "auth-needed",
        "detail": (
            f"optional remote discovery: jg installed, unauthenticated ({cred_path}); "
            "run `jg auth` privately or use local semble/zg/rg/jeo-skill search"
        ),
    }


def _explicit_hook_binary_broken(command_text: str) -> str | None:
    """Return the missing/non-executable argv[0] path if explicit, else None."""
    try:
        tokens = shlex.split(command_text or "")
    except ValueError:
        return None
    idx = 0
    while idx < len(tokens):
        tok = tokens[idx]
        if tok == "env" or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tok):
            idx += 1
            continue
        break
    if idx >= len(tokens):
        return None
    exe = tokens[idx]
    if os.sep in exe or "/" in exe or exe.startswith("~"):
        expanded = os.path.expanduser(exe)
        if not (os.path.isfile(expanded) and os.access(expanded, os.X_OK)):
            return exe
    return None


def _orca_data_root(ctx: Ctx) -> Path:
    raw_orca = ctx.env.get("ORCA_USER_DATA_PATH", "").strip()
    if raw_orca:
        return Path(raw_orca)
    if sys.platform == "darwin":
        return ctx.home / "Library/Application Support/orca"
    return Path(ctx.env.get("XDG_CONFIG_HOME") or ctx.home / ".config") / "orca"


def _codex_config_homes(ctx: Ctx) -> list[tuple[str, Path]]:
    real_home = ctx.home == account_home()
    found: list[tuple[str, Path]] = []
    seen: set[Path] = set()

    def add(label: str, directory: Path) -> None:
        try:
            resolved = directory.expanduser().resolve()
        except OSError:
            return
        if resolved in seen or (not real_home and not _within(resolved, ctx.home)):
            return
        if not (resolved / "hooks.json").is_file():
            return
        seen.add(resolved)
        found.append((label, resolved))

    add("codex", ctx.home / ".codex")
    orca = _orca_data_root(ctx)
    add("codex@orca-runtime", orca / "codex-runtime-home/home")
    for account in sorted((orca / "codex-accounts").glob("*/home")):
        add(f"codex@orca-{account.parent.name[:8]}", account)
    raw = ctx.env.get("CODEX_HOME", "").strip()
    if raw:
        add("codex@codex_home", Path(raw))
    return found


def broken_native_hook_checks(ctx: Ctx) -> list[dict]:
    """Emit degraded findings only when a native Jev hook points at a dead explicit-path binary."""
    findings: list[dict] = []
    real_home = ctx.home == account_home()

    def inspect_commands(label: str, cfg_path: Path, commands: list[str], fix_hint: str) -> None:
        broken: list[str] = []
        for cmd in commands:
            if not any(tok in cmd for tok in NATIVE_JEV_HOOK_TOKENS):
                continue
            bad_bin = _explicit_hook_binary_broken(cmd)
            if bad_bin and bad_bin not in broken:
                broken.append(bad_bin)
        if broken:
            findings.append({
                "target": f"runtime:native-jev-hook@{label}",
                "path": str(cfg_path),
                "state": "degraded",
                "detail": (
                    f"native Jev hook references missing/non-executable binary {', '.join(broken)}; "
                    f"{fix_hint}"
                ),
            })

    for label, directory in claude_config_homes(ctx):
        settings = directory / "settings.json"
        if settings.is_file():
            inspect_commands(
                label,
                settings,
                _settings_hook_commands(settings, "UserPromptSubmit"),
                "repair with `node ~/.agents/jev/jev-plugin.mjs hooks-install --agent claude --profile claude --apply`",
            )
    for label, directory in _codex_config_homes(ctx):
        hooks_file = directory / "hooks.json"
        cmds = _settings_hook_commands(hooks_file, "UserPromptSubmit") + _settings_hook_commands(hooks_file, "PreToolUse")
        inspect_commands(
            label,
            hooks_file,
            cmds,
            f"repair with `CODEX_HOME={shlex.quote(str(directory))} node ~/.agents/jev/jev-plugin.mjs hooks-install --agent codex --profile codex --apply`",
        )
    raw_cursor = ctx.env.get("CURSOR_CONFIG_DIR", "").strip()
    cursor_dir = Path(raw_cursor).expanduser() if raw_cursor else (ctx.home / ".cursor")
    if (real_home or _within(cursor_dir, ctx.home)) and (cursor_dir / "hooks.json").is_file():
        cursor_hooks = cursor_dir / "hooks.json"
        try:
            data = json.loads(cursor_hooks.read_text(encoding="utf-8"))
            hooks_obj = data.get("hooks") if isinstance(data, dict) else None
            cmds = [
                e["command"]
                for ev in ("beforeSubmitPrompt", "preToolUse")
                for e in ((hooks_obj.get(ev) or []) if isinstance(hooks_obj, dict) else [])
                if isinstance(e, dict) and isinstance(e.get("command"), str)
            ]
        except (OSError, ValueError):
            cmds = []
        inspect_commands(
            "cursor",
            cursor_hooks,
            cmds,
            "repair with `node ~/.agents/jev/jev-plugin.mjs hooks-install --agent cursor --profile cursor --apply`",
        )
    raw_agy = ctx.env.get("AGY_CONFIG_DIR", "").strip()
    agy_dir = Path(raw_agy).expanduser() if raw_agy else (ctx.home / ".gemini/config")
    if (real_home or _within(agy_dir, ctx.home)) and (agy_dir / "hooks.json").is_file():
        agy_hooks = agy_dir / "hooks.json"
        try:
            data = json.loads(agy_hooks.read_text(encoding="utf-8"))
            cmds = [
                h["command"]
                for entry in (data.values() if isinstance(data, dict) else [])
                if isinstance(entry, dict) and entry.get("enabled") is not False
                for h in (entry.get("PreInvocation") or [])
                if isinstance(h, dict) and isinstance(h.get("command"), str)
            ]
        except (OSError, ValueError):
            cmds = []
        inspect_commands(
            "agy",
            agy_hooks,
            cmds,
            "repair with `node ~/.agents/jev/jev-plugin.mjs hooks-install --agent agy --profile agy --apply`",
        )
    return findings


def runtime_checks(ctx: Ctx, wf: dict, probe: bool = False) -> list[dict]:
    """Read-only: would the per-prompt hooks actually fire in each Claude Code config home?"""
    checks: list[dict] = []
    homes = claude_config_homes(ctx)
    wrapper = ctx.home / ".agents/hooks/openspace-route.sh"
    routing_installed = wrapper.is_file() or (ctx.skills_root / "openspace/scripts/route-hooks.py").is_file()
    route_hooks = ctx.skills_root / "openspace/scripts/route-hooks.py"
    if not homes:
        checks.append({"target": "runtime:claude-homes", "path": str(ctx.home / ".claude"), "state": "skipped",
                       "detail": "no Claude Code config home found"})
    for label, directory in homes:
        settings = directory / "settings.json"
        if not ctx.which("rtk"):
            checks.append({"target": f"runtime:rtk-hook@{label}", "path": str(settings), "state": "skipped",
                           "detail": "rtk not installed"})
        elif settings_has_hook(settings, "PreToolUse", RTK_HOOK_TOKENS):
            checks.append({"target": f"runtime:rtk-hook@{label}", "path": str(settings), "state": "ok",
                           "detail": "PreToolUse rtk hook present"})
        else:
            pin = ("env -u CLAUDE_CONFIG_DIR " if directory == (ctx.home / ".claude").resolve()
                   else f"CLAUDE_CONFIG_DIR={shlex.quote(str(directory))} ")
            checks.append({"target": f"runtime:rtk-hook@{label}", "path": str(settings), "state": "missing",
                           "detail": f"no rtk PreToolUse hook: shell output is not compressed. Fix: {pin}rtk init -g --auto-patch"})
        if not routing_installed:
            checks.append({"target": f"runtime:prompt-route@{label}", "path": str(settings), "state": "skipped",
                           "detail": "openspace routing not installed"})
        elif settings_has_hook(settings, "UserPromptSubmit", PROMPT_ROUTE_TOKENS):
            checks.append({"target": f"runtime:prompt-route@{label}", "path": str(settings), "state": "ok",
                           "detail": "UserPromptSubmit routing hook present"})
        else:
            checks.append({"target": f"runtime:prompt-route@{label}", "path": str(settings), "state": "missing",
                           "detail": f"no UserPromptSubmit routing hook. Fix: python3 {shlex.quote(str(route_hooks))} install"})
    checks.append(jev_backend_check(ctx, wf))
    checks.append(jevgrep_runtime_check(ctx))
    checks.extend(broken_native_hook_checks(ctx))
    if probe and wrapper.is_file():
        native = [label for label, d in homes
                  if settings_has_hook(d / "settings.json", "UserPromptSubmit", ("jev-plugin.mjs", "jev-hook.mjs"))]
        if native:
            checks.append({"target": "runtime:prompt-route-probe", "path": str(wrapper), "state": "skipped",
                           "detail": "a native Jev prompt hook handles routing in " + ", ".join(native)
                                     + "; the OpenSpace wrapper yields to it"})
        else:
            checks.append(probe_prompt_hook(ctx, wrapper))
    return checks


def run_verify(ctx: Ctx, as_json: bool) -> int:
    global_only = bool(getattr(ctx.args, "global_only", False))
    expected = rule_text(ctx)
    pointer = POINTER_TEMPLATE.replace("{rule}", RULE_NAME)
    allow_custom = False if global_only else is_existing_custom_project(ctx)
    wf = (
        {
            "custom": False,
            "order": list(DEFAULT_WORKFLOW_ORDER),
            "openspace_enabled": True,
            "jev_enabled": True,
            "jev_profile": None,
            "skills_root": str(ctx.skills_root),
        }
        if global_only
        else resolve_project_workflow(ctx)[0]
    )
    checks = [
        check_rule_file(ctx.home / ".agents/rules" / RULE_NAME, expected, "global rule", allow_custom=False),
    ]
    if not global_only:
        checks.extend([
            check_rule_file(ctx.project / ".agents/rules" / RULE_NAME, expected, "project rule", allow_custom=allow_custom),
            check_pointer(ctx.project),
        ])
    for label, target, mode in host_rule_targets(ctx):
        if global_only and mode == "rule":
            continue
        checks.append(
            check_rule_file(target, expected, f"host {label}", allow_custom=(allow_custom and label == "cursor"))
            if mode == "rule"
            else check_pointer_block(target, pointer, f"host {label}")
        )
    hc_mod = _load_host_context_module(ctx)
    if hc_mod is not None and (global_only or (ctx.home / ".agents/context-config.json").is_file()):
        if hc_mod.context_veto_reason(ctx.env) is None:
            _hc_ok, hc_checks = hc_mod.verify_host_context(
                ctx.home,
                second_brain_config=str(brain_config_path(ctx)),
                second_brain_vault=str(brain_vault(ctx)),
                env=ctx.env,
            )
            for item in hc_checks:
                checks.append({
                    "target": f"context:{item['check']}",
                    "path": item["detail"],
                    "state": "ok" if item["ok"] else "missing",
                    "detail": item["detail"],
                })
    bad = [c for c in checks if c["state"] != "ok"]
    runtime = runtime_checks(ctx, wf, probe=bool(getattr(ctx.args, "probe", False)))
    runtime_bad = [c for c in runtime if c["state"] in ("missing", "degraded")]
    strict = bool(getattr(ctx.args, "strict", False))
    if as_json:
        print(json.dumps({"project": str(ctx.project), "global_only": global_only, "checks": checks,
                          "runtime": runtime, "runtime_ok": not runtime_bad, "strict": strict,
                          "workflow": wf, "loaders": dict(RULE_LOADERS),
                          "ok": not bad and not (strict and runtime_bad)}, indent=2))
    else:
        for c in checks:
            print(f"{c['target']:16} {c['state']:8} {c['path']} - {c['detail']}")
        for c in runtime:
            print(f"{c['target']:16} {c['state']:8} {c['detail']}")
        for host, how in RULE_LOADERS:
            print(f"loader {host:12} {how}")
        if runtime_bad:
            note = "failing (--strict)" if strict else "warnings; add --strict to fail on them"
            print(f"runtime: {len(runtime_bad)} hook/backend finding(s) above are {note}", file=sys.stderr)
    return 1 if bad or (strict and runtime_bad) else 0


STEP_FUNCS = {
    "mex": step_mex, "knowledge": step_knowledge, "zvec": step_zvec,
    "second-brain": step_second_brain, "host-context": step_host_context,
    "open-ontologies": step_ontologies, "openspace": step_openspace,
    "rtk-semble": step_rtk_semble, "jev": step_jev, "refresh": step_refresh,
    "host-isolation": step_host_isolation,
    "rules": step_rules, "harness2": step_harness2, "jeox": step_jeox,
}


def parse(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project", default=os.getcwd(), help="project directory (default: cwd)")
    p.add_argument("--home", default=str(Path.home()))
    p.add_argument("--skills-root", help="installed skills root (default: $SKILLS_ROOT or ~/.agents/skills)")
    p.add_argument("--vault", help="new second-brain vault (default: ~/vaults/jeo-second-brain)")
    p.add_argument("--inbox", help="second-brain inbox (default: ~/vaults/jeo-second-brain-inbox)")
    p.add_argument("--skip", action="append", choices=STEPS, default=[], help="skip a step (repeatable)")
    p.add_argument("--global-only", action="store_true",
                   help="sync global rules, second-brain, host-isolation, and detected host context without touching a project directory")
    p.add_argument("--custom-workflow", action="store_true",
                   help="isolate this project's workflow/rules/harness2 from global defaults")
    p.add_argument("--workflow-order", help="comma-separated per-project order (e.g. rtk,semble,mex)")
    p.add_argument("--jev-profile", help="per-project Jev profile name, or 'off' to disable Jev in this project")
    p.add_argument("--reset-project-workflow", action="store_true",
                   help="clear project customWorkflow lock and restore global defaults")
    p.add_argument("--no-activate", action="store_true",
                   help="write only the rules and the .harness2 manifest; run no tool")
    p.add_argument("--dry-run", action="store_true", help="report the plan; run and write nothing")
    p.add_argument("--repair", action="store_true",
                   help="explicitly repair drifted owned second-brain hook settings or managed crontab block")
    p.add_argument("--force-jeox", action="store_true",
                   help="rebuild .jeo/db/jeo.db via jeo-code even when .mex/graph.db is present")
    p.add_argument("--json", action="store_true", help="machine-readable report")
    p.add_argument("--verify", action="store_true",
                   help="read-only: check the written rules would be applied; exit 1 if not")
    p.add_argument("--strict", action="store_true",
                   help="with --verify: also exit 1 on runtime findings (missing rtk/routing hook, Jev backend down)")
    p.add_argument("--probe", action="store_true",
                   help="with --verify: pipe one sample prompt through the installed routing hook "
                        "(may write Jev/OpenSpace caches)")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    ctx = Ctx(args)
    if not args.global_only:
        if not ctx.project.is_dir():
            print(f"error: project is not a directory: {ctx.project}", file=sys.stderr)
            return 2
        if ctx.project in (ctx.home, Path(ctx.project.anchor)):
            print("error: refusing to activate the home directory or filesystem root as a workspace", file=sys.stderr)
            return 2
    if args.verify:
        return run_verify(ctx, args.json)
    selected_steps = GLOBAL_ONLY_STEPS if args.global_only else STEPS
    for name in selected_steps:
        if name in args.skip:
            ctx.results[name] = result("skipped", "--skip")
        elif args.no_activate and name not in ALWAYS_STEPS:
            ctx.results[name] = result("skipped", "--no-activate")
        else:
            try:
                ctx.results[name] = STEP_FUNCS[name](ctx)
            except Exception as exc:  # one step must never abort the rest
                ctx.results[name] = result("failed", f"{type(exc).__name__}: {exc}")
    if ctx.dry:  # nothing ran: "ok" would claim a verified state
        for res in ctx.results.values():
            if res["status"] == "ok":
                res["status"] = "planned"
    elif not args.global_only:
        wf, preserved_custom = resolve_project_workflow(ctx)
        failed_steps = [k for k, v in ctx.results.items() if v["status"] == "failed"]
        outcome = "failed" if failed_steps else ("reset" if ctx.reset_project_workflow else ("preserved" if preserved_custom else "ok"))
        append_workflow_log(ctx, "setup-workspace", {
            "outcome": outcome,
            "custom": bool(wf.get("custom")),
            "flow_mode": "project-custom" if wf.get("custom") else "global",
            "order": wf.get("order"),
            "workflow_order": wf.get("order"),
            "jev_profile": wf.get("jev_profile"),
            "statuses": {k: v["status"] for k, v in ctx.results.items()},
        })
    failed = [k for k, v in ctx.results.items() if v["status"] == "failed"]
    if args.json:
        print(json.dumps({"project": str(ctx.project), "global_only": bool(args.global_only),
                          "dry_run": ctx.dry, "steps": ctx.results, "failed": failed}, indent=2))
    else:
        for name, res in ctx.results.items():
            print(f"{name:16} {res['status']:8} {res['detail']}")
        pending = [k for k, v in ctx.results.items() if v["status"] == "pending"]
        if pending:
            print("pending (not failures): " + ", ".join(pending), file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
