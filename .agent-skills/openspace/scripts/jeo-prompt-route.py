#!/usr/bin/env python3
# @openspace-route-managed: universal mutually-exclusive prompt wrapper (Jev primary -> OpenSpace fallback).
"""Mutually-exclusive prompt-submit wrapper for all supported hosts.

Runs Jev (`jeo-preprompt-local`) first when configured/enabled, honors formal
abstention (`__JEV_ABSTAINED__`), yields when an active native Jev prompt hook
already handles the host turn, and falls back to OpenSpace only when Jev is
inactive, disabled, missing, or errors out.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import time

JEV_ABSTAIN_SENTINEL = "__JEV_ABSTAINED__"
HOSTS = (
    "claude",
    "codex",
    "cursor",
    "jeo",
    "gemini",
    "agy",
    "kimi",
    "pi",
    "jeopi",
    "omp",
    "gjc",
    "opencode",
    "text",
)
EMPTY_JSON_HOSTS = ("agy", "cursor")
AGENT_ALIASES = {
    "claude-code": "claude",
    "gemini-cli": "gemini",
    "antigravity-cli": "agy",
    "kimi-code-cli": "kimi",
    "oh-my-pi": "omp",
    "jeo-code": "jeo",
}


def canonical_host(host: str) -> str:
    norm = (host or "jeo").strip().lower()
    return AGENT_ALIASES.get(norm, norm)


def _extract_event_cwd(raw: str) -> str | None:
    try:
        event = json.loads(raw)
        if isinstance(event, dict):
            if isinstance(event.get("cwd"), str) and event["cwd"].strip():
                return event["cwd"].strip()
            for key in ("workspace_roots", "workspacePaths"):
                roots = event.get(key)
                if isinstance(roots, list) and roots and isinstance(roots[0], str) and roots[0].strip():
                    return roots[0].strip()
    except ValueError:
        pass
    return None


def _extract_prompt(raw: str, host: str) -> str:
    try:
        event = json.loads(raw)
    except ValueError:
        return "" if host in EMPTY_JSON_HOSTS else raw
    if isinstance(event, dict):
        if host == "agy":
            val = event.get("lastUserInput")
            if isinstance(val, str):
                return val
        for key in ("prompt", "lastUserInput", "user_prompt", "userPrompt", "input"):
            val = event.get(key)
            if isinstance(val, str):
                return val
            if key == "prompt" and isinstance(val, list):
                joined = "\n".join(
                    part["text"]
                    for part in val
                    if isinstance(part, dict) and part.get("type") == "text" and isinstance(part.get("text"), str)
                )
                if joined:
                    return joined
    return ""


def _normalize_jev_input(raw: str, prompt: str, cwd: str | None, host: str) -> str:
    try:
        event = json.loads(raw)
    except ValueError:
        payload: dict[str, object] = {"prompt": prompt}
        if cwd:
            payload["cwd"] = cwd
        return json.dumps(payload, ensure_ascii=False)
    if isinstance(event, dict):
        if isinstance(event.get("prompt"), str) and (host == "jeo" or not cwd or isinstance(event.get("cwd"), str)):
            return raw
        out = dict(event)
        out["prompt"] = prompt
        if cwd and not isinstance(out.get("cwd"), str):
            out["cwd"] = cwd
        return json.dumps(out, ensure_ascii=False)
    payload = {"prompt": prompt}
    if cwd:
        payload["cwd"] = cwd
    return json.dumps(payload, ensure_ascii=False)


def _project_workflow_override(cwd: str | None = None) -> dict | None:
    try:
        cur = Path(cwd or os.getcwd()).resolve()
    except OSError:
        return None
    for _ in range(8):
        manifest = cur / ".harness2/workspace.json"
        if manifest.is_file():
            try:
                data = json.loads(manifest.read_text(encoding="utf-8"))
                wf = data.get("workflow") if isinstance(data, dict) else None
                if isinstance(wf, dict) and wf.get("custom") is True:
                    return wf
            except (OSError, ValueError, TypeError):
                return None
            return None
        if cur.parent == cur:
            break
        cur = cur.parent
    return None


def _jev_disabled_by_override(override: dict | None) -> bool:
    if not override or not override.get("custom"):
        return False
    if override.get("jev_enabled") is False:
        return True
    order = override.get("order")
    return isinstance(order, list) and "jev" not in order


def _openspace_disabled_by_override(override: dict | None) -> bool:
    if not override or not override.get("custom"):
        return False
    if override.get("openspace_enabled") is False:
        return True
    order = override.get("order")
    return isinstance(order, list) and "openspace" not in order


def _parse_dotenv_map(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\s*(JEV_[A-Z0-9_]+)\s*=(.*)$", line)
            if not m:
                continue
            val = m.group(2).strip()
            if len(val) >= 2 and ((val[0] == val[-1] == '"') or (val[0] == val[-1] == "'")):
                val = val[1:-1]
            out[m.group(1)] = val
    except OSError:
        return {}
    return out


def _extract_hook_profile(command_text: str) -> str | None:
    m = re.search(r"--profile(?:=|\s+)([^\s'\"]+)", command_text or "")
    return m.group(1).strip() if m and m.group(1).strip() else None


def _native_hook_command_runnable(command_text: str) -> bool:
    """Return False when an explicit-path executable in argv[0] is missing or not executable."""
    try:
        tokens = shlex.split(command_text or "")
    except ValueError:
        return True
    idx = 0
    while idx < len(tokens):
        tok = tokens[idx]
        if tok == "env" or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tok):
            idx += 1
            continue
        break
    if idx >= len(tokens):
        return False
    exe = tokens[idx]
    if os.sep in exe or "/" in exe or exe.startswith("~"):
        expanded = os.path.expanduser(exe)
        return os.path.isfile(expanded) and os.access(expanded, os.X_OK)
    return True


def _host_has_jev_prompt_hook(host: str, home: Path) -> tuple[bool, str | None]:
    try:
        if host == "claude":
            cfg_dir = Path(os.environ.get("CLAUDE_CONFIG_DIR") or (home / ".claude")).expanduser()
            cfg = json.loads((cfg_dir / "settings.json").read_text(encoding="utf-8"))
            for g in cfg.get("hooks", {}).get("UserPromptSubmit", []):
                if not isinstance(g, dict):
                    continue
                for h in (g.get("hooks") or []):
                    if not isinstance(h, dict):
                        continue
                    cmd = str(h.get("command", ""))
                    if any(tok in cmd for tok in ("jev-plugin.mjs", "jev-hook.mjs", "jev-control-plane")) and _native_hook_command_runnable(cmd):
                        return True, _extract_hook_profile(cmd)
            return False, None
        if host == "codex":
            codex_home = Path(os.environ.get("CODEX_HOME") or (home / ".codex")).expanduser()
            cfg = json.loads((codex_home / "hooks.json").read_text(encoding="utf-8"))
            for g in cfg.get("hooks", {}).get("UserPromptSubmit", []):
                if not isinstance(g, dict):
                    continue
                for h in (g.get("hooks") or []):
                    if not isinstance(h, dict):
                        continue
                    cmd = str(h.get("command", ""))
                    if any(tok in cmd for tok in ("jev-plugin.mjs", "jev-hook.mjs", "jev-control-plane")) and _native_hook_command_runnable(cmd):
                        return True, _extract_hook_profile(cmd)
            return False, None
        if host == "cursor":
            cursor_dir = Path(os.environ.get("CURSOR_CONFIG_DIR") or (home / ".cursor")).expanduser()
            cfg = json.loads((cursor_dir / "hooks.json").read_text(encoding="utf-8"))
            for entry in (cfg.get("hooks") or {}).get("beforeSubmitPrompt", []):
                if not isinstance(entry, dict):
                    continue
                cmd = str(entry.get("command", ""))
                if any(tok in cmd for tok in ("jev-cursor-adapter.mjs", "jev-plugin.mjs")) and _native_hook_command_runnable(cmd):
                    return True, _extract_hook_profile(cmd)
            return False, None
        if host == "agy":
            agy_dir = Path(os.environ.get("AGY_CONFIG_DIR") or (home / ".gemini/config")).expanduser()
            cfg = json.loads((agy_dir / "hooks.json").read_text(encoding="utf-8"))
            for entry in cfg.values():
                if not isinstance(entry, dict) or entry.get("enabled") is False:
                    continue
                for h in (entry.get("PreInvocation") or []):
                    if not isinstance(h, dict):
                        continue
                    cmd = str(h.get("command", ""))
                    if any(tok in cmd for tok in ("jev-plugin.mjs", "jev-hook.mjs", "jev-control-plane")) and _native_hook_command_runnable(cmd):
                        return True, _extract_hook_profile(cmd)
            return False, None
        if host in ("jeopi", "omp", "pi", "gjc"):
            ext_home = os.environ.get("JEV_EXTENSION_HOME")
            env_dir = os.environ.get(f"{host.upper()}_CODING_AGENT_DIR")
            ext_dir = (
                Path(ext_home).expanduser()
                if ext_home
                else (Path(env_dir).expanduser() if env_dir else home / f".{host}" / "agent") / "extensions"
            )
            if any((ext_dir / name).is_file() for name in ("jev-control-plane.js", "jev-control-plane.ts")):
                return True, None
            return False, None
        if host == "opencode":
            cfg_dir = os.environ.get("OPENCODE_CONFIG_DIR")
            base_dir = (
                Path(cfg_dir).expanduser()
                if cfg_dir
                else Path(os.environ.get("XDG_CONFIG_HOME") or (home / ".config")).expanduser() / "opencode"
            )
            if any((base_dir / "plugins" / name).is_file() for name in ("jev-control-plane.js", "jev-control-plane.ts")):
                return True, None
            return False, None
    except (OSError, ValueError, TypeError):
        return False, None
    return False, None


def _resolve_profile(host: str, home: Path, explicit_profile: str | None = None, override: dict | None = None) -> tuple[str | None, bool]:
    if override and override.get("custom") and isinstance(override.get("jev_profile"), str) and override["jev_profile"].strip():
        return override["jev_profile"].strip(), True
    if explicit_profile and explicit_profile.strip():
        return explicit_profile.strip(), True
    env_profile = os.environ.get("JEV_PROFILE", "").strip()
    if env_profile:
        return env_profile, True
    agents_path = home / ".agents/jev/agents.json"
    if not agents_path.is_file():
        return None, False
    try:
        agents_cfg = json.loads(agents_path.read_text(encoding="utf-8"))
        host_entry = agents_cfg.get(host) if isinstance(agents_cfg.get(host), dict) else (agents_cfg.get("agents") or {}).get(host, {})
        candidate = host_entry.get("profile") if isinstance(host_entry, dict) else None
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip(), True
    except (OSError, ValueError, TypeError):
        return None, True
    return None, True


def _profile_is_enabled(home: Path, profile: str) -> bool:
    env_map = _parse_dotenv_map(home / ".agents/jev/profiles" / f"{profile}.env")
    if env_map.get("JEV_ENABLED", "").strip().lower() != "true":
        return False
    if env_map.get("JEV_RUNTIME_MODE", "").strip().lower() == "off":
        return False
    return True


def _native_jev_hook_will_handle(host: str, home: Path, override: dict | None) -> bool:
    if host == "jeo" or _jev_disabled_by_override(override) or os.environ.get("JEV_DISABLE", "").strip() == "1":
        return False
    has_hook, hook_profile = _host_has_jev_prompt_hook(host, home)
    if not has_hook:
        return False
    profile, _ = _resolve_profile(host, home, hook_profile, override)
    if not profile:
        return False
    return _profile_is_enabled(home, profile)


def _should_invoke_jev(host: str, plugin: Path, home: Path, explicit_profile: str | None, override: dict | None) -> tuple[bool, str | None]:
    if os.environ.get("JEV_DISABLE", "").strip() == "1" or _jev_disabled_by_override(override):
        return False, None
    if not plugin.is_file():
        return False, None
    if (
        host == "jeo"
        and not explicit_profile
        and not (home / ".agents/jev/agents.json").is_file()
        and not (home / ".agents/jev/profiles").is_dir()
    ):
        return True, None
    profile, has_registry = _resolve_profile(host, home, explicit_profile, override)
    if has_registry:
        if not profile:
            return False, None
        if not _profile_is_enabled(home, profile):
            return False, None
        return True, (explicit_profile or (override.get("jev_profile") if override and override.get("custom") else None))
    return False, None


def _find_node() -> str | None:
    node = shutil.which("node")
    if node:
        return node
    for candidate in ("/opt/homebrew/bin/node", "/usr/local/bin/node", "/usr/bin/node"):
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return None


def _append_jev_fallback_event(
    host: str,
    reason: str,
    duration_ms: float,
    cwd: str | None,
    override: dict | None,
) -> None:
    try:
        state_dir = Path(os.environ.get("JEO_SKILL_STATE_DIR") or (Path.home() / ".local/state/jeo-skill"))
        state_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(state_dir, 0o700)
        log_path = state_dir / "workflow-events.jsonl"
        if log_path.is_symlink():
            return
        if log_path.exists() and log_path.stat().st_size > 5 * 1024 * 1024:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            rotated = state_dir / f"workflow-events.{stamp}-{os.getpid()}.jsonl"
            try:
                os.replace(log_path, rotated)
            except OSError:
                pass
        custom = bool(override and override.get("custom"))
        entry = {
            "v": 1,
            "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "stage": "jev-fallback",
            "outcome": "fallback",
            "reason": reason,
            "host": host,
            "duration_ms": round(duration_ms, 2),
            "flow_mode": "project-custom" if custom else "global",
            "project": str(Path(cwd or os.getcwd()).resolve()),
        }
        line = json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n"
        fd = os.open(str(log_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(fd, line.encode("utf-8"))
            os.fchmod(fd, 0o600)
        finally:
            os.close(fd)
    except OSError:
        pass


def run_detailed(
    command: list[str],
    stdin: str,
    timeout: float,
    env: dict[str, str] | None = None,
    cwd: str | None = None,
) -> tuple[str, int | None, bool]:
    try:
        run_cwd = cwd if cwd and Path(cwd).is_dir() else None
        result = subprocess.run(
            command,
            input=stdin,
            text=True,
            capture_output=True,
            timeout=timeout,
            env=env,
            cwd=run_cwd,
        )
    except subprocess.TimeoutExpired:
        return "", None, True
    except (OSError, subprocess.SubprocessError):
        return "", None, False
    return (result.stdout.strip() if result.returncode == 0 else ""), result.returncode, False


def run(
    command: list[str],
    stdin: str,
    timeout: float,
    env: dict[str, str] | None = None,
    cwd: str | None = None,
) -> str:
    out, _, _ = run_detailed(command, stdin, timeout, env=env, cwd=cwd)
    return out


def openspace_context(raw: str) -> str:
    if not raw:
        return ""
    try:
        payload = json.loads(raw)
    except ValueError:
        return raw
    if not isinstance(payload, dict):
        return ""
    hook_output = payload.get("hookSpecificOutput")
    if isinstance(hook_output, dict):
        ctx = hook_output.get("additionalContext")
        return ctx if isinstance(ctx, str) else ""
    if isinstance(payload.get("additionalContext"), str):
        return payload["additionalContext"]
    if isinstance(payload.get("additional_context"), str):
        return payload["additional_context"]
    if isinstance(payload.get("context"), str):
        return payload["context"]
    steps = payload.get("injectSteps")
    if isinstance(steps, list) and steps and isinstance(steps[0], dict):
        msg = steps[0].get("ephemeralMessage")
        return msg if isinstance(msg, str) else ""
    return ""


def host_output(host: str, note: str, raw_mode: bool = False) -> str:
    if raw_mode:
        return note
    if host == "jeo":
        return json.dumps({"additionalContext": note}, ensure_ascii=False)
    if host in ("claude", "codex"):
        return json.dumps(
            {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": note}},
            ensure_ascii=False,
        )
    if host == "cursor":
        return json.dumps({"additional_context": note[:9500]}, ensure_ascii=False)
    if host == "gemini":
        return json.dumps(
            {"hookSpecificOutput": {"hookEventName": "BeforeAgent", "additionalContext": note}},
            ensure_ascii=False,
        )
    if host == "agy":
        return json.dumps({"injectSteps": [{"ephemeralMessage": note}]}, ensure_ascii=False)
    if host in ("pi", "jeopi", "omp", "gjc", "opencode"):
        return json.dumps({"context": note}, ensure_ascii=False)
    return note


def emit_empty(host: str, raw_mode: bool = False) -> None:
    if not raw_mode and host in EMPTY_JSON_HOSTS:
        print("{}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--host", default="jeo")
    parser.add_argument("--profile", default=None)
    parser.add_argument("--raw", action="store_true")
    parser.add_argument("--force-jev", action="store_true")
    args, rest = parser.parse_known_args(sys.argv[1:] if argv is None else argv)

    host = canonical_host(args.host)
    if host not in HOSTS:
        host = "text"

    home = Path.home()
    defaults = [
        str(home / ".agents/hooks/openspace-route.sh"),
        str(home / ".agents/jev/jev-plugin.mjs"),
        "5",
        "10",
    ]
    wrapper, plugin, jev_timeout, openspace_timeout = (rest + defaults[len(rest) :])[:4]
    plugin_path = Path(plugin)
    wrapper_path = Path(wrapper)

    event = sys.stdin.read()
    if not event.strip():
        emit_empty(host, args.raw)
        return 0

    cwd = _extract_event_cwd(event)
    override = _project_workflow_override(cwd)
    prompt = _extract_prompt(event, host).strip()
    if host != "jeo" and (not prompt or prompt.startswith("/")):
        emit_empty(host, args.raw)
        return 0

    if not args.force_jev and _native_jev_hook_will_handle(host, home, override):
        emit_empty(host, args.raw)
        return 0

    jev_elapsed_s: float | None = None
    invoke_jev, explicit_profile = _should_invoke_jev(host, plugin_path, home, args.profile, override)
    if invoke_jev:
        node = _find_node()
        if node:
            cmd = [node, str(plugin_path), "jeo-preprompt-local", "--agent", host]
            if explicit_profile:
                cmd.extend(["--profile", explicit_profile])
            jev_env = dict(os.environ)
            jev_env["JEV_PREPROMPT_ABSTAIN_SENTINEL"] = "1"
            jev_env["OPENSPACE_WRAPPER_ACTIVE"] = "1"
            jev_stdin = _normalize_jev_input(event, prompt, cwd, host)
            t_start = time.monotonic()
            jev, rc, timed_out = run_detailed(cmd, jev_stdin, float(jev_timeout), env=jev_env, cwd=cwd)
            jev_elapsed_s = time.monotonic() - t_start
            if jev == JEV_ABSTAIN_SENTINEL:
                emit_empty(host, args.raw)
                return 0
            if jev:
                print(host_output(host, jev, raw_mode=args.raw))
                return 0
            fallback_reason = "timeout" if timed_out else ("error" if rc != 0 else "empty")
            _append_jev_fallback_event(host, fallback_reason, jev_elapsed_s * 1000.0, cwd, override)

    if os.environ.get("OPENSPACE_ROUTE", "").strip().lower() == "off" or _openspace_disabled_by_override(override):
        emit_empty(host, args.raw)
        return 0

    if wrapper_path.is_file():
        os_env = dict(os.environ)
        os_env["OPENSPACE_WRAPPER_ACTIVE"] = "1"
        os_env["OPENSPACE_SKIP_JEV_CHECK"] = "1"
        os_timeout = float(openspace_timeout)
        if host != "jeo" and jev_elapsed_s is not None:
            os_timeout = max(2.0, min(os_timeout, os_timeout - jev_elapsed_s))
        os_out = run(["/bin/sh", str(wrapper_path), host], event, os_timeout, env=os_env, cwd=cwd)
        if host == "jeo" and not args.raw:
            ctx = openspace_context(os_out)
            if ctx:
                print(json.dumps({"additionalContext": ctx}, ensure_ascii=False))
        elif args.raw:
            ctx = openspace_context(os_out)
            if ctx:
                print(ctx)
        elif os_out:
            sys.stdout.write(os_out + "\n")
        else:
            emit_empty(host, args.raw)
        return 0

    emit_empty(host, args.raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
