---
name: skills-upgrade-refresh
description: Reinstall/refresh installed jeo-skills catalog safely on hosts that are symlinked to the shared root.
last_updated: 2026-12-09
mex:
  id: mx_01M9DPYH8R6TAK7FN8B1P3V8YR
  type: pattern
  status: promoted
  revision: 1
  title: skills-upgrade-refresh
---

# Skills upgrade / refresh (symlinked hosts)

## Reinstall/refresh installed jeo-skills catalog safely on hosts that are symlinked to the shared root.

Default host set: `claude,pi,gjc,antigravity,cursor,aside-user` — overridable via `--hosts` or `SKILLS_UPGRADE_HOSTS`. `opencode-config` stays opt-in: opencode already serves the shared root via `OPENSPACE_HOST_SKILL_DIRS`, so default links there would double-list skills.

Scheduling: launchd job `com.jeo-skills.skills-upgrade` (`~/Library/LaunchAgents/`, from `scripts/com.jeo-skills.skills-upgrade.plist`) runs the script weekly Monday 09:30; logs in `~/.local/state/jeo-skill/upgrade.log[.err]`. The script self-adds the newest nvm node bin to PATH so cron/headless runs can still find `npx`.

When: user asks to 최신화/refresh/update installed skills, or after committing new skills to the shared repo — and host roots are symlinked to `~/.agents/skills`.

## Do

```sh
bash scripts/skills-upgrade.sh          # incremental: pull → doctor → sync → prune → link → verify
bash scripts/skills-upgrade.sh --force    # full reinstall overwrite into shared root
bash scripts/skills-upgrade.sh --dry-run
python3 scripts/refresh-host-links.py   # examine link plan without touching
```

## Steps
1. `git pull --ff-only` the trusted checkout; stop if it fails.
2. `jeo-skill doctor` — verify the refreshed local catalog.
3. Incremental shared-root sync (`--force` for full overwrite): copy only changed skill packages by `(size, mtime_ns, sha256)` via `install_support.copy_tree` into `~/.agents/skills`, update `skills.json`/`skills.toon`, and sync `jev/` + BGE/qev plists via `cmp -s` so unchanged timestamps stay intact. Conditionally rebuild `~/.agents/jev/routing-index.v1.json` (preserving `.f32` when `:18018` is offline).
4. `jeo-skill prune-retired --global` — remove retired catalog copies cleanly via quarantine.
5. `scripts/refresh-host-links.py --apply --prune-quarantine --quarantine-keep 1` — create/reconcile per-skill host symlinks using one quarantine root per run and retain only the latest quarantine snapshot.
6. Verify: `jeo-skill doctor`, `jeo` CLI check (when present), and `broken_links=0` across all managed host roots.

## Steps (NEVER do)
- **Never re-run per-host copy installers** (`--agent claude-code`, `-a gjc`, `-a antigravity`, pi copy) once hosts are symlinked: the installer deletes destinations (`rmtree`) and deletes through symlink slots, which can delete WHOLE SHARED-ROOT originals. This breaks every other host simultaneously.
- Never delete non-catalog host-local skills (proof examples: `launchpad-chat-agent`, `.local/tools`, etc.).

## Steps (Link reconcile detail)
- `plan` mode is read-only; apply should be run after `--dry-run` review tallies look sane.
- Missing links appear when the router adds new catalog skills but host roots have no link slot yet — that is expected and desirable.
- Broken links are removed (they point into vanished shared-root paths) — not "fixed"; the correct repair is `create-link` against its shared root twin.
- Quarantine dir: `~/.local/state/jeo-skill/quarantine/upgrade-<UTC>/...` only, never direct deletion; matches `skill_quarantine.py` conventions.

## Steps (Recovery)
- If `git pull` has conflicts or stale subtree checkout state, abort and report; never resolve by pushing state that mixes intended work with new skills.
- If a host root is a symlink (whole-dir) by someone else's change, skip it (`skip-symlinked-root`); do not break others' symlink conventions silently.
