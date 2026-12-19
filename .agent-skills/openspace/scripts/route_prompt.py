#!/usr/bin/env python3
"""OpenSpace prompt-time skill router.

Ranks the installed skill catalog against one user prompt with OpenSpace's
local BM25 ranker (``SkillRanker.bm25_only``: no LLM, no embeddings, no
network) and prints a short routing note in the format the calling host
expects. Because the choice is made here, before the model sees the prompt,
routing behaves the same whichever model the host is running.

Hosts call it once per prompt (``UserPromptSubmit``, ``BeforeAgent``,
``before_agent_start``, ``chat.message``, jeo's ``pre-prompt``) with the host's JSON
event on stdin; every host sends the text as ``prompt``. Nothing is printed when no
skill clears the gate, and every failure is silent with exit status 0, so a
broken router never blocks a prompt.

    route_prompt.py --host claude < event.json
    route_prompt.py --explain "review this diff for over-engineering"

Environment:
    OPENSPACE_HOST_SKILL_DIRS  comma- or os.pathsep-separated skill roots
                               (default: ~/.agents/skills)
    OPENSPACE_ROUTE            "off" disables routing
    OPENSPACE_ROUTE_TOP_K      maximum skills to suggest (default: 3)
    OPENSPACE_ROUTE_CACHE      index cache directory
                               (default: ~/.cache/openspace-route)
    OPENSPACE_ROUTE_DEBUG      "1" prints failures to stderr
"""
from __future__ import annotations

import argparse
from bisect import bisect_left
from datetime import datetime, timezone
import hashlib
import inspect
import json
import os
import re
import shlex
import sys
import tempfile
import time
from pathlib import Path

HOSTS = ("claude", "codex", "cursor", "jeo", "gemini", "agy", "kimi", "pi", "jeopi", "omp", "gjc", "opencode", "text")
INDEX_VERSION = 4
BODY_CHARS = 2000  # OpenSpace's BM25 corpus uses body[:2000]
DESCRIPTION_CHARS = 150
# A query term anchors a skill when it is rare: in at most this share of the
# skills written in the term's script (or RARE_MIN skills).
RARE_SHARE = 0.05
RARE_MIN = 3
# A skill named in the prompt needs one name term no more common than this.
NAME_SHARE = 0.08
# An anchored skill must contain this share of the prompt's content terms.
COVERAGE = 0.5
# Suggestions must score at least this share of the best qualifying skill.
RELATIVE_CUT = 0.5

CJK = "\u1100-\u11ff\u3040-\u30ff\u3130-\u318f\u3400-\u9fff\uac00-\ud7a3"
CJK_TERM = re.compile(rf"[{CJK}]")
# "openspace가" is one \w+ token; split where ASCII letters/digits meet CJK.
SCRIPT_BOUNDARY = re.compile(rf"(?<=[a-z0-9])(?=[{CJK}])|(?<=[{CJK}])(?=[a-z0-9])")
HANGUL_WORD = re.compile(r"[\uac00-\ud7a3]{3,}")
# "hooks" and "hook" must meet; only plain -s plurals of words of 4+ letters.
ENGLISH_PLURAL = re.compile(r"\b[a-z]{3,}s\b")
# Korean attaches particles and endings to words ("특허를", "검색해줘"); strip one
# from both prompt and catalog so the stems meet. Longest first.
KOREAN_SUFFIXES = sorted(
    """에서 으로 에게 한테 까지 부터 처럼 보다 하고 이랑 이나 해주세요 해줘요 해줘 해서 하게 하는 하기 하면 했어 합니다
    어줘 아줘 줘 을 를 이 가 은 는 의 에 로 와 과 도 만 랑""".split(),
    key=len,
    reverse=True,
)
TOKEN_SPLIT = re.compile(r"[^\w]+")
STOPWORDS = frozenset(
    """a about above after again all also am an and any are as at be been before being below between both but by
    can could did do does doing done down during each few for from further get got had has have having he her here
    him his how i if in into is it its just let like make me more most my need no nor not now of off on once only
    or other our out over own please same she should so some such than that the their them then there these they
    this those through to too under until up us use using very want was we were what when where which while who
    whom why will with would you your yours
    그거 그냥 그래서 그리고 근데 다시 이거 저거 좀 지금 하자 해라 해요 해주세요 해줘""".split()
)
# Intent and process words: they rank but never identify a skill on their own.
GENERIC = frozenset(
    """add better build change check create describe do done explain file files fix good great help improve issue new
    problem quick run show simple tell thing things update way work write
    개선 검토 결과 기능 내용 만들 문제 방법 보여 사용 설명 설정 수정 알려 업데이트 자동화 작업 정리 진행 추가 최적화 해결 현재 확인""".split()
)

# Acknowledgements alone carry no new skill-routing intent. Require every word
# to be an approval word so accompanying task terms or skill names still route.
APPROVAL_WORDS = frozenset(
    """yes yeah yep sure ok okay fine approve approved approval all everything
    proceed go ahead please do it confirm confirmed absolutely
    응 네 예 넵 그래 좋아 좋아요 알겠어 알겠습니다 모두 전부 다 승인 승인해 승인해요
    승인합니다 승인해주세요 승인할게요 진행 진행해 진행해요 진행해주세요 해 해요 해줘 해주세요
    확인 확인해 확인해요 확인했습니다 부탁해 부탁해요""".split()
)


def strip_korean_suffix(match: re.Match) -> str:
    word = match.group(0)
    for suffix in KOREAN_SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 2:
            return word[: -len(suffix)]
    return word


def fold_plural(match: re.Match) -> str:
    word = match.group(0)
    return word[:-1] if not word.endswith(("ss", "us", "is", "os")) else word


def normalize(text: str) -> str:
    text = SCRIPT_BOUNDARY.sub(" ", text.lower())
    return HANGUL_WORD.sub(strip_korean_suffix, ENGLISH_PLURAL.sub(fold_plural, text))


def split_terms(normalized: str) -> list[str]:
    """OpenSpace's BM25 tokenizer (``SkillRanker._tokenize``) on already normalized text."""
    return [token for token in TOKEN_SPLIT.split(normalized) if token]


def tokens(text: str) -> list[str]:
    return split_terms(normalize(text))


APPROVAL_TERMS = frozenset(tokens(" ".join(APPROVAL_WORDS)))


def _project_workflow_override(cwd: str | None = None) -> dict | None:
    """Walk up from cwd stopping before $HOME to locate custom .harness2/workspace.json workflow overrides."""
    try:
        cur = Path(cwd or os.getcwd()).expanduser().resolve()
        home = Path.home().expanduser().resolve()
    except OSError:
        return None
    for _ in range(12):
        if cur == home:
            break
        manifest = cur / ".harness2" / "workspace.json"
        try:
            if not manifest.is_symlink() and manifest.is_file() and manifest.stat().st_size <= 262_144:
                data = json.loads(manifest.read_text(encoding="utf-8"))
                wf = data.get("workflow") if isinstance(data, dict) else None
                if isinstance(wf, dict) and wf.get("custom") is True:
                    return {**wf, "project_root": str(cur)}
                return None
        except (OSError, ValueError):
            return None
        if cur.parent == cur:
            break
        cur = cur.parent
    return None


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


def _append_workflow_event(stage: str, payload: dict) -> None:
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
        custom = bool(payload.get("customProject") or payload.get("flow_mode") == "project-custom")
        entry = {
            "v": 1,
            "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "stage": stage,
            "outcome": payload.get("outcome") or ("skipped" if payload.get("skipped") else "ok"),
            "flow_mode": payload.get("flow_mode") or ("project-custom" if custom else "global"),
            "workflow_order": payload.get("workflow_order") or ["openspace", "rtk", "semble", "jev", "memory"],
            **payload,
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


def _openspace_disabled_by_override(override: dict | None) -> bool:
    if not override or not override.get("custom"):
        return False
    if override.get("openspace_enabled") is False:
        return True
    order = override.get("order")
    return isinstance(order, list) and "openspace" not in order


def skill_roots(override: dict | None = None) -> list[Path]:
    raw = os.environ.get("OPENSPACE_HOST_SKILL_DIRS", "").strip()
    items = re.split(rf"[,{re.escape(os.pathsep)}]", raw) if raw else [str(Path.home() / ".agents" / "skills")]
    roots: list[Path] = []
    if override and override.get("custom"):
        for cand_str in (
            override.get("skills_root"),
            str(Path(override["project_root"]) / ".agents" / "skills") if override.get("project_root") else None,
        ):
            if isinstance(cand_str, str) and cand_str.strip():
                cand = Path(cand_str.strip()).expanduser()
                if cand.is_dir() and cand not in roots:
                    roots.append(cand)
    for item in items:
        item = item.strip()
        if item:
            root = Path(item).expanduser()
            if root not in roots:
                roots.append(root)
    return roots


def cache_dir() -> Path:
    raw = os.environ.get("OPENSPACE_ROUTE_CACHE", "").strip()
    if raw:
        return Path(raw).expanduser()
    base = os.environ.get("XDG_CACHE_HOME", "").strip()
    return (Path(base).expanduser() if base else Path.home() / ".cache") / "openspace-route"


def token_digest(text: str, words: list[str]) -> str:
    return hashlib.sha256((text + "\0" + "\0".join(words)).encode("utf-8")).hexdigest()


def skill_entry(text: str) -> dict:
    """Index fields for one SKILL.md, parsed with OpenSpace and normalized once."""
    from openspace.skill_engine.skill_utils import parse_frontmatter, strip_frontmatter

    front = parse_frontmatter(text)
    name, description = front.get("name"), front.get("description")
    if not (isinstance(name, str) and name.strip() and isinstance(description, str) and description.strip()):
        return {"name": None}
    name, description = name.strip(), " ".join(description.split())
    name_norm, description_norm = normalize(name), normalize(description)
    body = normalize(strip_frontmatter(text)[: BODY_CHARS * 2])[:BODY_CHARS]
    corpus = f"{name_norm} {description_norm}" + (f" {body}" if body else "")
    bm25_tokens = split_terms(corpus)
    return {
        "name": name,
        "description": description,
        "name_norm": name_norm,
        "description_norm": description_norm,
        "body": body,
        "bm25_tokens": bm25_tokens,
        "bm25_digest": token_digest(corpus, bm25_tokens),
        "name_terms": sorted(set(split_terms(name_norm))),
        "meta_terms": sorted(set(split_terms(f"{name_norm} {description_norm}"))),
        "terms": sorted(set(split_terms(f"{name_norm} {description_norm} {body}"))),
        "cjk": bool(CJK_TERM.search(f"{description_norm} {body}")),
    }


def valid_entry(entry: object) -> bool:
    if not isinstance(entry, dict) or not isinstance(entry.get("mtime_ns"), int) or not isinstance(entry.get("size"), int):
        return False
    if entry.get("name") is None:
        return "name" in entry
    if not all(isinstance(entry.get(key), str) for key in ("name", "description", "name_norm", "description_norm", "body")):
        return False
    if not isinstance(entry.get("cjk"), bool):
        return False
    return all(isinstance(entry.get(key), list) and all(isinstance(term, str) for term in entry[key])
               for key in ("name_terms", "meta_terms", "terms"))


def load_index(roots: list[Path]) -> list[dict]:
    """Parsed skills for ``roots``, re-reading only SKILL.md files whose mtime or size changed."""
    key = json.dumps([str(root) for root in roots])
    cache_file = cache_dir() / "index.json"
    try:
        cached = json.loads(cache_file.read_text(encoding="utf-8"))
        if not isinstance(cached, dict) or cached.get("version") != INDEX_VERSION or cached.get("roots") != key:
            cached = {}
    except (OSError, ValueError):
        cached = {}
    previous = cached.get("skills", {})
    if not isinstance(previous, dict):
        previous = {}
    skills: dict[str, dict] = {}
    changed = False
    for root in roots:
        for path in sorted(root.glob("*/SKILL.md")):
            try:
                stat = path.stat()
            except OSError:
                continue
            entry = previous.get(str(path))
            if not valid_entry(entry) or entry["mtime_ns"] != stat.st_mtime_ns or entry["size"] != stat.st_size:
                changed = True
                try:
                    text = path.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                entry = {"mtime_ns": stat.st_mtime_ns, "size": stat.st_size, **skill_entry(text)}
            # Unparseable skills are cached too, so they are not re-read every prompt.
            skills[str(path)] = entry
    if changed or set(previous) != set(skills):
        try:
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            fd, temporary = tempfile.mkstemp(prefix=".index.", dir=cache_file.parent)
            with os.fdopen(fd, "w", encoding="utf-8") as out:
                json.dump({"version": INDEX_VERSION, "roots": key, "skills": skills}, out, separators=(",", ":"))
            os.replace(temporary, cache_file)
        except OSError:
            pass
    seen: set[str] = set()
    result = []
    for path, entry in skills.items():
        if entry["name"] and entry["name"] not in seen:
            seen.add(entry["name"])
            result.append({"path": path, **entry})
    return result


def rank(prompt: str, skills: list[dict], top_k: int) -> tuple[list[dict], list[dict]]:
    """Return (suggestions, explained candidates) for one prompt."""
    words = split_terms(prompt.lower())
    if words and all(word in APPROVAL_WORDS for word in words):
        return [], []

    from openspace.utils.logging import Logger

    # OpenSpace otherwise opens a log file on the first ranker import.
    Logger.configure(log_to_console=False, log_to_file=None)
    from openspace.skill_engine.skill_ranker import SkillCandidate, SkillRanker

    query_terms = {t for t in tokens(prompt) if len(t) > 1 and t not in STOPWORDS}
    content_terms = query_terms - GENERIC - APPROVAL_TERMS
    # Keep explicitly named skills routable even when their name uses an approval word.
    if not content_terms:
        content_terms = query_terms - GENERIC
    if not content_terms or not skills:
        return [], []
    candidates = [
        SkillCandidate(
            skill_id=skill["path"],
            name=skill["name_norm"],
            description=skill["description_norm"],
            body=skill["body"],
            metadata=skill,
        )
        for skill in skills
    ]
    frequency: dict[str, int] = {}
    for skill in skills:
        terms = skill["terms"]
        n_terms = len(terms)
        for term in query_terms:
            idx = bisect_left(terms, term)
            if idx < n_terms and terms[idx] == term:
                frequency[term] = frequency.get(term, 0) + 1
    # Rarity is judged among skills written in the term's script: most of the
    # catalog is English, so a common Korean word would otherwise look rare.
    population = {False: len(skills), True: sum(skill["cjk"] for skill in skills)}

    def rare(term: str, share: float = RARE_SHARE) -> bool:
        return frequency.get(term, 0) <= max(RARE_MIN, share * population[bool(CJK_TERM.search(term))])

    named_terms = set().union(*(set(skill["name_terms"]) for skill in skills if set(skill["name_terms"]) <= query_terms))
    ranking_terms = (query_terms - APPROVAL_TERMS) | named_terms
    corpus_tokens = {}
    for c in candidates:
        text = f"{c.name} {c.description}" + (f" {c.body[:2000]}" if c.body else "")
        words = c.metadata.get("bm25_tokens")
        if isinstance(words, list) and all(isinstance(word, str) and "\0" not in word for word in words):
            try:
                if c.metadata.get("bm25_digest") == token_digest(text, words):
                    corpus_tokens[text] = words
            except UnicodeError:
                pass
    ranker = SkillRanker(enable_cache=False)
    # Cached tokens use split_terms, which matches this exact upstream tokenizer.
    # Any upstream change (even cosmetic) falls back to the ranker's own method.
    try:
        tokenizer_source = inspect.getsource(ranker._tokenize).encode("utf-8")
        compatible = hashlib.sha256(tokenizer_source).hexdigest() == "e26c4e675da578c3aed27cfc9b188c762ac5b4a9753aa343a5c20fad8e7df708"
    except (AttributeError, OSError, TypeError):
        compatible = False
    if compatible:
        tokenize = ranker._tokenize
        ranker._tokenize = lambda text: corpus_tokens[text] if text in corpus_tokens else tokenize(text)
    def names(meta: dict) -> bool:
        # The prompt names the skill: every name term present, one of them distinctive.
        name_terms = set(meta["name_terms"])
        return bool(name_terms) and name_terms <= query_terms and any(rare(t, NAME_SHARE) for t in name_terms)

    lowered = prompt.lower()

    def cued(meta: dict) -> bool:
        # Past the cut a one-word name must be invoked, not merely used as an ordinary word
        # ("the survey form", "trace the bug"): "use X", "$X", "/X", "X skill", or a Hangul
        # particle glued to it ("graphify로", "mex랑"). Multi-word names are specific enough.
        if len(meta["name_terms"]) > 1:
            return True
        name = re.escape(str(meta.get("name_norm") or "").strip())
        if not name:
            return False
        return bool(re.search(
            rf"(?:\b(?:use|using|with|via|run|invoke|load|try)\s+|[$/@`]){name}(?![\w-])"
            rf"|(?<![\w-]){name}`?\s+(?:skill|cli|tool)\b|(?<![\w-]){name}(?=[\uac00-\ud7a3])",
            lowered,
        ))

    ranked_all = ranker.bm25_only(" ".join(sorted(ranking_terms)), candidates, top_k=len(candidates))
    # A long prompt can push an explicitly named skill ("... use mex and graphify ...")
    # out of the BM25 top 10, where it was never checked; keep invoked ones past the cut.
    ranked = ranked_all[:10] + [c for c in ranked_all[10:]
                                if c.bm25_score > 0 and names(c.metadata) and cued(c.metadata)]
    explained = []
    for candidate in ranked:
        if candidate.bm25_score <= 0:
            continue
        terms = set(candidate.metadata["terms"])
        name_terms = set(candidate.metadata["name_terms"])
        named = names(candidate.metadata)
        meta_terms = set(candidate.metadata["meta_terms"])
        # Frontmatter is the skill's trigger contract: a rare prompt term there, or a
        # name term that is merely uncommon ("react" in "react-bits"), anchors it.
        anchors = sorted(
            t for t in content_terms & meta_terms if rare(t) or (t in name_terms and rare(t, NAME_SHARE))
        )
        # Catalog frontmatter is English, so Korean skills carry their triggers in the
        # body; a body-only Korean anchor is weaker evidence and needs every term.
        body_anchors = sorted(t for t in content_terms & terms if CJK_TERM.search(t) and rare(t)) if not anchors else []
        coverage = len(content_terms & terms) / len(content_terms)
        explained.append(
            {
                "skill": candidate.metadata,
                "score": candidate.bm25_score,
                "anchors": anchors or [f"body:{t}" for t in body_anchors],
                "coverage": coverage,
                "named": named,
                "qualified": named or (bool(anchors) and coverage >= COVERAGE) or (bool(body_anchors) and coverage == 1),
            }
        )
    qualified = [item for item in explained if item["qualified"]]
    if not qualified:
        return [], explained
    best = max(item["score"] for item in qualified)
    named = [item for item in qualified if item["named"]]
    others = [item for item in qualified if not item["named"] and item["score"] >= RELATIVE_CUT * best]
    return (named + others)[:top_k], explained


def shorten(text: str, limit: int = DESCRIPTION_CHARS) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:.")
    return f"{cut}..."


def routing_note(suggestions: list[dict]) -> str:
    lines = ["OpenSpace skill routing: local BM25 matches for this request (chosen before the model, no LLM involved)."]
    for index, item in enumerate(suggestions, 1):
        skill = item["skill"]
        lines.append(f"{index}. {skill['name']} - {skill['path']} - {shorten(skill['description'])}")
    lines.append("If one of these fits the request, read its SKILL.md and follow it before acting; otherwise ignore this note.")
    # Gemini escapes angle brackets in hook context; keep the note plain text.
    return "\n".join(lines).replace("<", "(").replace(">", ")")


EMPTY_JSON_HOSTS = ("agy", "cursor")


def host_output(host: str, note: str) -> str:
    if host in ("claude", "codex", "jeo"):
        return json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": note}})
    if host == "cursor":
        return json.dumps({"additional_context": note[:9500]}, ensure_ascii=False)
    if host == "gemini":
        return json.dumps({"hookSpecificOutput": {"hookEventName": "BeforeAgent", "additionalContext": note}})
    if host == "agy":
        return json.dumps({"injectSteps": [{"ephemeralMessage": note}]})
    if host in ("pi", "jeopi", "omp", "gjc", "opencode"):
        return json.dumps({"context": note})
    return note  # kimi reads plain stdout as the hook message


def prompt_from_stdin(raw: str, host: str) -> str:
    try:
        event = json.loads(raw)
    except ValueError:
        if host in EMPTY_JSON_HOSTS:
            return ""
        return raw
    if isinstance(event, dict):
        if host == "agy":
            value = event.get("lastUserInput")
            return value if isinstance(value, str) else ""
        for key in ("prompt", "user_prompt", "userPrompt", "input"):
            user_text = event.get(key)
            if isinstance(user_text, str):
                return user_text
            if host == "kimi" and key == "prompt" and isinstance(user_text, list):
                return "\n".join(
                    part["text"] for part in user_text
                    if isinstance(part, dict) and part.get("type") == "text" and isinstance(part.get("text"), str)
                )
    return ""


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
            groups = cfg.get("hooks", {}).get("UserPromptSubmit", [])
            for g in groups:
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
            groups = cfg.get("hooks", {}).get("UserPromptSubmit", [])
            for g in groups:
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
            entries = (cfg.get("hooks") or {}).get("beforeSubmitPrompt", [])
            for entry in entries:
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
            ext_dir = Path(ext_home).expanduser() if ext_home else (Path(env_dir).expanduser() if env_dir else home / f".{host}" / "agent") / "extensions"
            if any((ext_dir / name).is_file() for name in ("jev-control-plane.js", "jev-control-plane.ts")):
                return True, None
            return False, None
        if host == "opencode":
            cfg_dir = os.environ.get("OPENCODE_CONFIG_DIR")
            base_dir = Path(cfg_dir).expanduser() if cfg_dir else Path(os.environ.get("XDG_CONFIG_HOME") or (home / ".config")).expanduser() / "opencode"
            if any((base_dir / "plugins" / name).is_file() for name in ("jev-control-plane.js", "jev-control-plane.ts")):
                return True, None
            return False, None
    except (OSError, ValueError, TypeError):
        return False, None
    return False, None


def _jev_disabled_by_override(override: dict | None) -> bool:
    if not override or not override.get("custom"):
        return False
    if override.get("jev_enabled") is False:
        return True
    order = override.get("order")
    return isinstance(order, list) and "jev" not in order


def jev_prompt_hook_active(host: str, cwd: str | None = None) -> bool:
    if (
        os.environ.get("OPENSPACE_FORCE_ROUTE", "").strip() == "1"
        or os.environ.get("OPENSPACE_SKIP_JEV_CHECK", "").strip() == "1"
        or host == "text"
    ):
        return False
    override = _project_workflow_override(cwd)
    if _jev_disabled_by_override(override):
        return False
    home = Path.home()
    has_hook, hook_profile = _host_has_jev_prompt_hook(host, home)
    if not has_hook:
        return False
    agents_path = home / ".agents/jev/agents.json"
    profile: str | None = None
    if override and override.get("custom") and isinstance(override.get("jev_profile"), str) and override["jev_profile"].strip():
        profile = override["jev_profile"].strip()
    elif hook_profile:
        profile = hook_profile
    elif os.environ.get("JEV_PROFILE", "").strip():
        profile = os.environ["JEV_PROFILE"].strip()
    elif agents_path.is_file():
        try:
            agents_cfg = json.loads(agents_path.read_text(encoding="utf-8"))
            host_entry = agents_cfg.get(host) if isinstance(agents_cfg.get(host), dict) else (agents_cfg.get("agents") or {}).get(host, {})
            candidate = host_entry.get("profile") if isinstance(host_entry, dict) else None
            if isinstance(candidate, str) and candidate.strip():
                profile = candidate.strip()
        except (OSError, ValueError, TypeError):
            return False
    if not profile:
        return False
    env_map = _parse_dotenv_map(home / ".agents/jev/profiles" / f"{profile}.env")
    if env_map.get("JEV_ENABLED", "").strip().lower() != "true":
        return False
    if env_map.get("JEV_RUNTIME_MODE", "").strip().lower() == "off":
        return False
    return True

def top_k() -> int:
    try:
        return max(1, min(5, int(os.environ.get("OPENSPACE_ROUTE_TOP_K", "3"))))
    except ValueError:
        return 3


def check() -> int:
    """Exercise the exact OpenSpace surface the router uses, offline."""
    try:
        # BM25 needs a few documents for positive IDF; one target among unrelated skills.
        corpus = {
            "probe-router": "Probe the router contract with a synthetic request.",
            "calendar-notes": "Summarize meeting notes into calendar entries.",
            "image-resize": "Resize and compress images for the web.",
            "invoice-export": "Export invoices to spreadsheet files.",
        }
        skills = [
            {"path": name, **skill_entry(f"---\nname: {name}\ndescription: {text}\n---\n{text}\n")}
            for name, text in corpus.items()
        ]
        suggestions, _ = rank("probe the router", skills, 1)
        names = [item["skill"]["name"] for item in suggestions]
        assert names == ["probe-router"], f"expected probe-router, ranked {names}"
    except Exception as exc:
        print(f"OpenSpace router not ready: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    roots = ", ".join(str(root) for root in skill_roots())
    print(f"OpenSpace router ready (local BM25, no network); skill roots: {roots}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--host", choices=HOSTS)
    mode.add_argument("--explain", metavar="PROMPT", help="print the ranking and gate decisions")
    mode.add_argument("--json", metavar="PROMPT", help="print ranked suggestions as JSON for weighted router priors")
    mode.add_argument("--check", action="store_true", help="verify the OpenSpace ranker contract offline")
    args = parser.parse_args(argv)

    if args.check:
        return check()

    if args.json is not None:
        try:
            override = _project_workflow_override()
            if _openspace_disabled_by_override(override):
                print("[]")
                return 0
            suggestions, _ = rank(args.json, load_index(skill_roots(override)), top_k())
            payload = [
                {
                    "name": item["skill"]["name"],
                    "score": round(float(item["score"]), 4),
                    "coverage": round(float(item["coverage"]), 4),
                    "named": bool(item["named"]),
                    "anchors": list(item["anchors"]),
                    "path": str(item["skill"]["path"]),
                }
                for item in suggestions
            ]
            print(json.dumps(payload, ensure_ascii=False))
        except Exception:
            print("[]")
        return 0

    if args.explain is not None:
        override = _project_workflow_override()
        suggestions, explained = rank(args.explain, load_index(skill_roots(override)), top_k())
        chosen = {id(item) for item in suggestions}
        for item in explained:
            mark = "*" if id(item) in chosen else " "
            print(
                f"{mark} {item['score']:7.3f} {item['skill']['name']:32s} named={'yes' if item['named'] else 'no'} "
                f"coverage={item['coverage']:.2f} anchors={','.join(item['anchors']) or '-'}"
            )
        print(routing_note(suggestions) if suggestions else "(no suggestion)")
        return 0
    try:
        t0 = time.perf_counter()
        cwd_override = _project_workflow_override()
        if os.environ.get("OPENSPACE_ROUTE", "").strip().lower() == "off" or _openspace_disabled_by_override(cwd_override):
            if _openspace_disabled_by_override(cwd_override):
                _append_workflow_event("openspace-skip", {
                    "host": args.host,
                    "outcome": "skipped",
                    "skipped": "project-workflow-disabled",
                    "flow_mode": "project-custom",
                    "workflow_order": cwd_override.get("order"),
                    "project": cwd_override.get("project_root"),
                    "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                })
            if args.host in EMPTY_JSON_HOSTS:
                print("{}")
            return 0
        raw_stdin = sys.stdin.read()
        event_cwd = _extract_event_cwd(raw_stdin) if raw_stdin else None
        event_override = _project_workflow_override(event_cwd) if event_cwd else cwd_override
        if _openspace_disabled_by_override(event_override) or jev_prompt_hook_active(args.host, event_cwd):
            if _openspace_disabled_by_override(event_override):
                _append_workflow_event("openspace-skip", {
                    "host": args.host,
                    "outcome": "skipped",
                    "skipped": "project-workflow-disabled",
                    "flow_mode": "project-custom",
                    "workflow_order": event_override.get("order"),
                    "project": event_override.get("project_root"),
                    "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                })
            if args.host in EMPTY_JSON_HOSTS:
                print("{}")
            return 0
        prompt = prompt_from_stdin(raw_stdin, args.host).strip()
        # Slash commands belong to the host, not to skill routing.
        if not prompt or prompt.startswith("/"):
            if args.host in EMPTY_JSON_HOSTS:
                print("{}")
            return 0
        suggestions, _ = rank(prompt, load_index(skill_roots(event_override)), top_k())
        _append_workflow_event("openspace-route", {
            "host": args.host,
            "outcome": "ok",
            "customProject": bool(event_override),
            "flow_mode": "project-custom" if event_override else "global",
            "workflow_order": event_override.get("order") if event_override else ["openspace", "rtk", "semble", "jev", "memory"],
            "project": (event_override.get("project_root") if event_override else str(Path(os.getcwd()).resolve())),
            "routed": [item["skill"]["name"] for item in suggestions],
            "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        })
        if suggestions:
            sys.stdout.write(host_output(args.host, routing_note(suggestions)) + "\n")
        elif args.host in EMPTY_JSON_HOSTS:
            print("{}")
    except Exception as exc:  # never block the host's prompt
        if args.host in EMPTY_JSON_HOSTS:
            print("{}")
        if os.environ.get("OPENSPACE_ROUTE_DEBUG") == "1":
            print(f"openspace route: {type(exc).__name__}: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
