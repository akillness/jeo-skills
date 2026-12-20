---
name: router
description: Session bootstrap and navigation hub. Read at the start of every session before any task. Contains project state, routing table, and behavioural contract.
edges:
  - target: context/architecture.md
    condition: when working on system design, integrations, or understanding how components connect
  - target: context/stack.md
    condition: when working with specific technologies, libraries, or making tech decisions
  - target: context/conventions.md
    condition: when writing new code, reviewing code, or unsure about project patterns
  - target: context/decisions.md
    condition: when making architectural choices or understanding why something is built a certain way
  - target: context/setup.md
    condition: when setting up the dev environment or running the project for the first time
  - target: context/knowledge-pairings.md
    condition: when checking code-to-knowledge pairings, query history links, or active work memory
  - target: patterns/INDEX.md
    condition: when starting a task — check the pattern index for a matching pattern file
last_updated: 2026-12-20
---

# Session Bootstrap

If you haven't already read `AGENTS.md`, read it now — it contains the project identity, non-negotiables, and commands.

Then read this file fully before doing anything else in this session.

## Current Project State

**Working:**
  - 2026-12-20 `ui-ux-pro-max` 디자인 인텔리전스 오퍼레이터 추가 및 Karpathy 4원칙 `ponytail` 레퍼런스 흡수 (600 스킬 카탈로그; `8313de9e9` `openbot` 기준 599→600): `nextlevelbuilder/ui-ux-pro-max-skill` `8509e350`(`v2.15.0`, CLI `ui-ux-pro-max-cli@2.5.0`, `MIT` Basic·`uupm.cc` Premium 제외)를 `web/design` + `web-design` 관계 그룹에 추가(8개 파일 SHA-256, `bundles["ui-design-repositories"]` 및 `impeccable`/`design-system`/`web-design`/`3dviz-pro-max` 유지), `multica-ai/andrej-karpathy-skills` `2c606141`(`forrestchang` 리다이렉트, `NOASSERTION`·루트 `LICENSE` 없음) 4원칙을 원문 비복제 요약으로 `ponytail/references/karpathy-4-principles.md`에 흡수 + `ponytail/SKILL.md` 1줄 포인터 추가, `Understand Anything` 제외(`graphify`/`codekb` 중복), `scripts/test_ui_ux_pro_max_and_karpathy.py`·CI·문서 동기화.
  - 2026-12-20 `openbot` 엔터프라이즈 AI 코워커 워크스페이스 오퍼레이터 추가 (599 스킬 카탈로그): `CopilotKit/openbot` `396ae509`(`v1.3.1`, `MIT` 앱 템플릿·CopilotKit Intelligence 별도 라이선스)를 `ai-agents/orchestration` + `paperclip-agent-orchestration` 관계 그룹에 추가, 6개 파일 SHA-256·회귀 테스트 `scripts/test_openbot_skill.py`·CI·문서 동기화.
  - 2026-12-20 `programmatic-animation-video-operators` 번들 3종 추가 및 애니메이션/렌더러 레퍼런스 10종 보강 (598 스킬 카탈로그): `affectui` 유지, 로컬 비카탈로그 `~/.agents/skills/remotion` 충돌 회피를 위해 `remotion-best-practices`(`remotion-dev/skills` `5aa7ec5d`, `NOASSERTION` / 이중 Remotion License)로 명명하고 `manim`(`ManimCommunity/manim` `637c86fd`, `MIT`)·`motion-canvas`(`motion-canvas/motion-canvas` `7b91435c`, `MIT`)와 함께 `creative-media` + `programmatic-animation-engines`/`video-production` 관계 그룹에 추가. `motion-primitives`(6종: `motion`, `anime`, `lottie-web`, `TweenJS`, `shifty`, `ola`; `optimize-web-animations` 교차 링크)·`threejs-fundamentals`(3종: `two.js`, `konva`, `lume`; `game-vfx` 교차 링크)·`video-production`(1종: `gifenc`) 레퍼런스 보강, `scripts/test_animation_skills_option_a.py`·CI·문서 동기화.
  - 2026-12-19 Jeo 워크플로우 엔드투엔드 신뢰성 개선: `jev/routing-engine.mjs` 장문/한글 토큰 예산 압축 및 `400 exceed_context_size_error` 1회 재시도(라이브 `bge-reranker-v2-m3` `-c 4096/-np 8` 512 토큰 슬롯 오버플로우로 인한 `qev-0.8b` 4s+ 폴백 제거, plist `-c/-b/-ub 8192` 상향), `jeo-prompt-route.py`/`route_prompt.py` 깨진 명시 경로 네이티브 Jev 훅 바이너리 감지·`jev-fallback` 텔레메트리·호스트 타임아웃 예산 조정, `route-hooks.py` `JeoHooks.status()` 대체 Python 실행기 오탐 수정, `jeo-skill explore --check` 오프라인 `jevgrep` 인증 프리플라이트 및 미인증 시 로컬 폴백 안내, `setup-workspace.py` 링크드 git worktree `hooks` 경로·`runtime:jevgrep`/`runtime:native-jev-hook` 진단·규칙 보강, `skills-upgrade.sh` 기존 라우팅 훅 증분 갱신 추가.
  - 2026-12-19 `rattle` 검증 언어·AnTT 증명 보조기 오퍼레이터 추가 (595 스킬 카탈로그): `anthropics/rattle` `3237c149`(Apache-2.0, 리서치 프리뷰·보안 감사 미수행)를 `engineering/code-quality` + 신규 `formal-verification-and-proofs` 관계 그룹(`100x-engineer`, `rattle`)에 추가, 9개 파일 SHA-256·회귀 테스트 `scripts/test_rattle_skill.py`·CI·문서 동기화.
  - 2026-12-19 `voice-agents-builder-and-rustyard-operators` 번들 5종 추가 (594 스킬 카탈로그):
    - 신규 5종(`anydive`, `a7s-builder`, `lowb`, `stardive`, `rustyard`)을 `.agent-skills/skills.json` SSOT + `voice-agents-builder-and-rustyard-operators` 번들 + 관계 그룹(`computer-use-agents` 확장 및 `ai-api-pricing-and-discovery`·`rust-developer-ecosystem` 신규)에 추가(무코드/18+ 성인 제휴 유인 위장 저장소 5종 `stefaniaeth2/uncensored-ai-photo-video-generator`·`arkanapatrick/AI-Waifu-Generator`·`erlansandi76/AI-Futa-Manhwa-Generator`·`anbianpatrick/AI-Manga-Girl-Generator`·`julianpatrick73/Anime-AI-Image-Video-Generator` 제외), 회귀 테스트 `scripts/test_voice_agents_builder_and_rustyard_operators.py`·CI·문서 동기화.
  - 2026-12-17 `jev` `gemini-decision` 드라이버 추가(TypeSafe AI API 유지): `jev/jev-harness.mjs`·`jev/jev-plugin.mjs`·`jev/jev-setup.sh`에 Google Gemini Decisions API(`JEV_SYSTEMONE_DRIVER=gemini-decision`, 기본 `gemini-decision-2`, `x-goog-api-key`, `choiceCap=255`, `maxStateChars=400000`, `validated` attestation) 추가 및 `jev/gemini-decision.test.mjs`·`jev/plugin.test.mjs`·CI·문서 동기화.
  - 2026-12-17 `agentic-workers-top10-operators` 번들 7종 추가 (589 스킬 카탈로그):
    - 신규 7종(`auto-ontology`, `agent-desktop`, `openmausbot`, `agent-browser`, `security-audit-skill`, `google-skills`, `herdr`)을 `.agent-skills/skills.json` SSOT + `agentic-workers-top10-operators` 번들 + 관계 그룹(`ontology-and-code-graphs`, `computer-use-agents`, `agent-swarm-runtimes`, `browser-evidence`, `skill-discovery`, `coding-agent-worktree-orchestrators`)에 추가(기존 3종 `official-agent-skills`, `setup-matt-pocock-skills`, `donchitos-game-studios` 유지), 회귀 테스트 `scripts/test_agentic_workers_top10_operators.py`·CI·문서 동기화.
  - 2026-12-17 `llmfit` 스킬 `v1.1.26` 갱신 (`AlexsJones/llmfit` `acf19986`, MIT, 멀티노드 GPU 클러스터 계획·upstream cluster docs·`llmfit-web`/`llmfit-desktop`/`llmfit-python`·커뮤니티 벤치마크 반영).
  - 2026-12-16 `chrome-devtools-mcp` 스킬 `v1.16.0` 갱신 (`ChromeDevTools/chrome-devtools-mcp` `57eb74e3`, `BSD-3-Clause`, 공식 8개 번들 스킬·멀티 클라이언트 플러그인·Android 디버깅·8개 파일 SHA-256 반영).
  - 2026-12-16 `local-coding-and-video-previs-operators` 번들 3종 추가 (582 스킬 카탈로그):
    - 신규 3종(`awesome-free-fable`, `awesome-muse-prompts`, `cpp-motion-guide`)을 `.agent-skills/skills.json` SSOT + `local-coding-and-video-previs-operators` 번들 + 관계 그룹(`local-model-fit`, `video-production`)에 추가(무코드 Windows 설치 유도·탈옥 위장 저장소 6종 `solarlifesolarservices-web/topaz-video-ai-pipeline`·`mdkishere33/topaz-video-enhance-ai`·`mk456359k-ctrl/sora-ai-jailbreak`·`vishnuvardhan118/windsurf-ai-jailbreak`·`Shamshah123/invideo-ai-environment`·`totallynotame123-png/topaz-sharpen-ai-environment` 제외), 회귀 테스트 `scripts/test_local_coding_and_video_previs_operators.py`·CI·문서 동기화.
  - 2026-12-13 `trending-ai-agents-and-3d-operators` 번들 6종 추가 (579 스킬 카탈로그):
    - 신규 6종(`awesome-chatgpt-trading`, `ai-api-gateway-rankings`, `baku`, `worldaakit`, `banana3-3d-poster`, `mirabase`)을 `.agent-skills/skills.json` SSOT + `trending-ai-agents-and-3d-operators` 번들 + 관계 그룹(`generative-scene-studios`, `video-production`, `knowledge-and-agent-memory`)에 추가(기존 `all-uncensored-ai` 유지, 부적합 3종 `LightningTruss/Uncensored-AI-Generation`·`AbjurerGlide/canva-AI-2026-for-windows`·`51bodila/jailbreak-ai` 제외), 회귀 테스트 `scripts/test_trending_ai_agents_and_3d_operators.py`·CI·문서 동기화.
  - 2026-12-12 `strata` 로컬 LLM 엔진 오퍼레이터 추가 (573 스킬 카탈로그): `Niko1221/Strata` `7db50583`(MIT)를 `cli-tools/ai-cli` + `local-model-fit` 관계 그룹에 추가, 회귀 테스트 `scripts/test_strata_skill.py`·CI·문서 동기화.
  - 2026-12-11 `build-world` 3D 월드 빌딩 오퍼레이터 추가 (572 스킬 카탈로그):
    - 신규 [`build-world`](../.agent-skills/build-world/SKILL.md)(`thrixel/build-world` `0561cf20`, Apache-2.0)를 `.agent-skills/skills.json` SSOT + `gamedev-skill-collections`/`generative-scene-studios` 관계 그룹에 추가하고 회귀 테스트 `scripts/test_build_world_skill.py` 및 CI/문서 동기화 완료.
  - 2026-12-11 `multimodal-ai-and-creative-operators` 번들 8종 추가 (571 스킬 카탈로그):
    - 신규 8종(`all-uncensored-ai`, `banana3-25d-parallax`, `ai-vision-lab`, `open-recursion`, `experience-engine`, `awesome-free-ai-apis`, `vlx-decide`, `unrender`)을 `.agent-skills/skills.json` SSOT + `multimodal-ai-and-creative-operators` 번들 + 관계 그룹(`local-model-fit`, `video-production`, `gamedev-skill-collections`, `generative-scene-studios`)에 추가(무코드 Windows 바이너리 위장 저장소 `Onyxoacolander/ai-image-upscaler`, `Oiltheexemplify/ai-crypto-signals` 보안 차단 제외).
    - 각 스킬(`SKILL.md`, `<=1536B` `SKILL.toon`, SHA-256 `references/source.json`, `references/upstream.md`, `evals/evals.json`, 동일 바이트 `scripts/preflight.py`), 카탈로그 프로젝션(`skills.toon`, `README*.md`), `docs/attribution.md`, `setup-all-skills-prompt.md`, `docs/on-demand-runtimes.md`, `CHANGELOG.md`·`changelog/{en,ko}/2026-12.md`, CI 회귀 테스트(`scripts/test_multimodal_ai_and_creative_operators.py`) 동기화 완료.
  - 2026-12-10 `solo-ai-game-studio` 번들 13종 추가 (563 스킬 카탈로그):
    - 신규 13종(`godot`, `unity-mcp`, `godot-ai`, `unreal-engine-skills`, `pixelfx`, `ace-step`, `blender-gamedev-skills`, `playwright`, `phaser`, `rapier`, `universal-modder`, `ohmygame`, `dsh-game-studio`)을 `.agent-skills/skills.json` SSOT + `solo-ai-game-studio` 번들 + `browser-evidence`/`gamedev-skill-collections` 관계 그룹에 추가(기존 중복 6종 제외).
    - 각 스킬(`SKILL.md`, `<=1536B` `SKILL.toon`, SHA-256 `references/source.json`, `references/upstream.md`, `evals/evals.json`, 동일 바이트 `scripts/preflight.py`), 카탈로그 프로젝션(`skills.toon`, `README*.md`), `docs/attribution.md`, `setup-all-skills-prompt.md`, `docs/on-demand-runtimes.md`, `CHANGELOG.md`·`changelog/{en,ko}/2026-12.md`, CI 회귀 테스트(`scripts/test_solo_ai_game_studio_skills.py`) 동기화 및 격리 `HOME` 스모크 설치 검증 완료.
  - 2026-12-10 `agent-creative-and-re-operators` 번들 8종 추가 및 `game-anything` 핀 갱신 (550 스킬 카탈로그):
    - 신규 8종(`sleepytoken`, `langcore-live2d-studio`, `gembridge`, `threejs-cinematic-scenes`, `machinas-ugc-studio`, `gggateway`, `pixelcore`, `zword`)을 `.agent-skills/skills.json` SSOT + `reverse-engineering-tools` 관계 그룹(`zword`) + `agent-creative-and-re-operators` 번들에 추가하고 `game-anything`(`HKUDS/Game-Anything`) 커밋 핀을 `b426224c`로 갱신 완료.
    - 각 스킬(`SKILL.md`, `<=1536B` `SKILL.toon`, SHA-256 `references/source.json`, `references/upstream.md`, `evals/evals.json`, 동일 바이트 `scripts/preflight.py`), 카탈로그 프로젝션(`skills.toon`, `README*.md`), `docs/attribution.md`, `setup-all-skills-prompt.md`, `docs/on-demand-runtimes.md`, `CHANGELOG.md`·`changelog/{en,ko}/2026-12.md`, CI 회귀 테스트(`scripts/test_agent_creative_and_re_operators.py`) 동기화 및 격리 `HOME` 스모크 설치 검증 완료.
  - 2026-12-09 P0–P2 최적화 및 542 스킬 카탈로그 정렬:
    - P0-1 (`scripts/refresh-host-links.py`, `scripts/test_refresh_host_links.py`): run 단위 단일 quarantine 루트(`0o700`), `--prune-quarantine --quarantine-keep 1` 보존 정책, fail-closed 격리, `os.path.realpath` symlink 경계 검증 추가 및 기존 `5.3 GB -> 879 MB` 정리 완료.
    - P0-2 (`scripts/build-skill-routing-index.mjs`, `jev/{routing-engine,jev-harness,jev-plugin}.mjs`): 하드코딩된 스킬 분기·도메인 글로서리 제거, corpus-IDF BM25·CSLS hubness·부정절 임베딩·5턴 연속 추천 억제(`cache/streak-*.json`)·래퍼 에코 제거 적용, Jev LaunchAgent 4종(`:18017/:8017/:18018/:18019`) 복구 및 `986` 스킬 벡터 인덱스 재빌드 완료.
    - P1-3/4/5 (`.github/workflows/ci.yml`, `scripts/skills-upgrade.sh`, `docs/on-demand-runtimes.md`): 누락 CI 테스트 스위트 편입, `skills-upgrade.sh` `(size, mtime_ns, sha256)` 증분 동기화 및 `--force`·`--quarantine-keep 1`·조건부 라우팅 인덱스 갱신(`scripts/test_skills_upgrade.py`), `setup-all-skills-prompt.md` ↔ `docs/on-demand-runtimes.md` 분리 및 대형 `SKILL.md`(`game-perf`, `threejs-ability-casting`, `deep-dive`, `higgsfield-generate`, `last30days`) 슬리밍 완료.
    - P2-6 (`hooks/ctx/`, `scripts/setup-{host-context,workspace}.py`): `ctx refresh` 600초 글로벌 쿨다운·중복 `refresh` 스킵·`graphify` 대량 퇴출 가드, `pre-push` 및 `TaskCompleted` `--scope mex` 축소, `setup-workspace.py` `ALWAYS_STEPS`/`*/15` 주기·락 기반 `ctx refresh --scope zvec` 정렬, `.mex/` 드리프트 복구.
  - 2026-11-18 `.jeo/db/jeo.db` `../jeo-code` 단일 소유권 전환 + `second-brain` 기본 설치 + GitHub 스타 강제 기본 활성화:
    - `.jeo/db/jeo.db` 관리를 `../jeo-code`(`packages/jeo-mem`, `src/commands/jeox.ts` `jeo jeox`)로 단일화: `jeo-code/packages/jeo-mem`에 `--repo`/`--json`/`-g` glob 필터, `.py`/`.rs` 추출+import 해석, 멀티레포 LRU·`$HOME` 가드 MCP, 레거시 Python 테이블 자동 정리(`pruneLegacyForeignTables`)를 추가하고 `scripts/jeox.py`를 SQLite 의존 없는 얇은 `../jeo-code` 위임 심(shim)으로 전환했으며 `scripts/setup-workspace.py`·`scripts/setup-mcp-hosts.py`도 `jeo-code`만 직접 호출하도록 개편.
    - `.agent-skills/skills.json` `starter`/`cli-core` 번들에 `obsidian-second-brain` 추가, `jeo-skill.py` (`--setup`/`--with-hooks`) 및 `setup-all-skills-prompt.md`가 `JEO_SECOND_BRAIN_CONFIG` 미설정 시 `~/.jeo/second-brain-config.json`(`0600`, `~/vaults/jeo-second-brain`, 기존 `~/vaults/llm-wiki/` 비침해)을 기본 생성·설정하도록 변경.
    - `install.sh` 및 `setup-all-skills-prompt.md` Step 1/Step 7에서 대화형 `[y/N]` 프롬프트를 제거하고 `JEO_SKILLS_STAR` 기본값을 `true`로 강제 활성화 + `headroom` 7번째 기본 도구 및 `host-isolation` 스텝·테스트 정렬 완료.
  - 2026-11-18 `setup-all-skills-prompt.md` 심볼릭링크 호스트 호환성·Step 5C 원격 MCP/동의 게이트·CI 회귀 보강 (`444` 스킬 기준):
    - `setup-all-skills-prompt.md` Step 3/4A/4B/4C가 per-skill 심볼릭링크 호스트(`claude`, `pi`, `gjc`, `agy`, `antigravity`, `aside`, `cursor`, `opencode`)에서 중복 복사/충돌 없이 신규 스킬(`rust-anything` 등)을 안전하게 심볼릭링크 재조정하도록 보강, Step 5C `setup-mcp-hosts.py` 원격 `curl` 폴백·`JEO_SKILLS_APPROVE_MCP_HOSTS` 게이트 추가, 중복 `NVIDIA SkillEvaluator` 섹션 통합.
    - `.github/workflows/ci.yml`에 `jev/enhancements.test.mjs`, `test_workflow_log.py`, `test_setup_workspace.py`, `test_jeox_regressions.py`, `test_mcp_hosts.py`, `test_context7_preflight.py`, `test_rust_anything_preflight.py` 추가 및 `scripts/jeox.py` CLI docstring 보완.
  - 2026-11-18 `jev` + `harness2` 글로벌/프로젝트 워크플로우 격리 + 통합 플로우 로그(`flow-log`) + `setup.md` / `Context7` 다중 호스트 MCP 프로비저닝·검증 & 성능 최적화:
    - 글로벌 기본(`~/.agents/harness/workspace.json`, `~/.agents/rules/jeo-workflows.md`) vs 프로젝트별 격리(`.harness2/workspace.json` `workflow.custom: true` / `customWorkflow: true` / `--custom-workflow`, `--workflow-order`, `--jev-profile`, `--reset-project-workflow`) 구현(`scripts/setup-workspace.py`, `jev/jev-plugin.mjs`, `.agent-skills/openspace/scripts/route_prompt.py`) + 통합 플로우 텔레메트리(`.agent-skills/jeo-skill/scripts/workflow_log_cli.py` `jeo-skill flow-log`, `scripts/workflow-log.py` / `~/.local/bin/jeo-flow-log`, `~/.local/state/jeo-skill/workflow-events.jsonl`).
    - `scripts/setup-mcp-hosts.py` 및 [setup-all-skills-prompt.md](../setup-all-skills-prompt.md) Step 5C 추가: `@upstash/context7-mcp` 비대화형 로컬 설치(`~/.local/share/jeo-skill/context7-mcp`), 깨진 `ouroboros`/`scrapling`/상대경로 바이너리 및 Gemini `toolTimeout` 복구, Claude/Codex(Orca 프로필 포함)/Gemini/Antigravity(심볼릭링크 보존)/Cursor/OpenCode/Pi(`exposure: direct`)/GJC/JeoPi 등록(Aside 읽기 전용 감사) 및 라이브 JSON-RPC 핸드셰이크/Context7 검증.
    - 성능·링크·버그 수정: `scripts/jeox.py` FTS5 이중 삭제 손상(`database disk image is malformed`) 근본 수정(`SCHEMA_VERSION=2` rebuild + `edges.src_path` + `O(lines)` monotonic caller + `executemany` + `deque` + `mcp --repo` / `$HOME` 가드), `jev/jev-harness.mjs` v3 컴팩트 인덱스 캐시 + 중복 `tokenizeText` 제거 + `getCachedCatalogMeta` 공유 + `calibrateJudge` 4-way 병렬화, `route_prompt.py` `bisect_left` 이진 탐색, `.agent-skills/agent-substrate/SKILL.md` 데모 링크 5개 GitHub URL로 복구.
  - 2026-11-17 성능·메모리 최적화 (`jev/jev-harness.mjs`, `jev/com.jeo-skills.qev-server.plist`, `jev/jev-setup.sh`, `jev/plugins/*/shared/jev-controller.mjs`, `scripts/jeox.py`): `loadCatalog` aux 헤더 `tmpdir` 영속 캐시(`JEV_NO_CATALOG_CACHE=1` 우회), `qev` `-c 4096 --cache-reuse 256` KV 메모리 절감, `tool_result` 정규식 프리필터로 정상 출력 서브프로세스 생략, `jeox.py` WAL/mmap + `mtime` 스킵 고속 증분 빌드 반영.
- 2026-11-17 JEO Trinity (`jeo-code` × `jeopi` × `jeo-skills`) `qev:8017` + 그래프 DB + OAuth/런타임 통합:
  - `jev/jev-harness.mjs` & `jev/jev-setup.sh`: `local_calibrated` 등급(`CALIBRATION_MIN_RATE=0.85`, `--golden --save-calibration`), `manage-memory` 중요 블록(`Constraint`/`Decision`/`memory`/`schema vN`) 드롭 보호, `route-skills --fast` (`JEV_FAST_ROUTE=true`, `gate::prose_suffices` 단일 게이트 + top-3 `fits`로 3576ms→555~1074ms 단축), `--migrate-qev`/`--auto-model`/`--install-daemon` 및 `com.jeo-skills.qev-server` launchd 데몬(`-np 1 --no-kv-unified`) 부트스트랩·14개 프로필 교정(`tpr=1, tnr=1`).
  - 공유 `.jeo/db/jeo.db` & `llm-wiki` 브리지: `jeopi/packages/mnemopi/src/db.ts` `defaultCodeDbPath()`를 `.jeo/db/jeo.db`로 통일(+ `.jeopi/db/jeo.db` 자동 이관), `jeopi`/`jeo-code`/`scripts/jeox.py` 인덱서에 `@wiki/...` 프로젝트 문서·백틱 심볼 `references` 엣지 브리지(temp workspace 격리 유지) 및 `qev:8017` Noul `rerank` 추가.
  - OAuth 풀 & 429 쿨다운 브리지 + `qev` 모델 라우팅: `jeo-code/src/auth/shared-pool-bridge.ts` + `jeo auth sync`, `jeopi/packages/ai/src/shared-cooldown-bridge.ts`로 mode `0600` `~/.agents/auth-pool/cooldowns.json` 양방향 429 공유; `jeo-code/src/agent/prompt-router.ts`에 fail-open `escalateToQev` 추가 및 `~/.jeo/config.json` `routing.enabled=true`.
  - 런타임 7유스케이스 배선: `jev/jev-plugin.mjs` (`JEV_PRETOOL_OP=gate-tool`, `PostToolUse`, `DecideAction`, `EvaluateRun`, `JEV_MODEL_ROUTING=auto`, `jeo-preprompt`, `jeo-posttool`), `jev/plugins/*/shared/jev-controller.mjs` 6개 바이트 동일 동기화(`tool_result`, `goal_updated`, `agent_end` 1-retry, 조건부 `jev_decide`), `jeo-code/src/agent/jev-tools.ts` + `task-tool.ts` 및 `~/.jeo/hooks.json` 등록.
- 2026-11-16 NVIDIA SkillEvaluator catalog security remediation: audited all 440 skills in `.agent-skills/` via `skillevaluator security-scan` (`0.8.0` / `SkillSpector 2.13.3`) across parallel subagent batches (`RemediateBatch01–10`, `PolishBatchA–C`, `LiveScan1–4`) plus `agy` (`gemini-4-carbon-high`) and Jev (`jev-harness.mjs`). Measured BEFORE -> AFTER (`skillevaluator-security.json`, 440/440): passed 221 -> 366, failed 192 -> 63, incomplete 27 -> 11; zero-CRITICAL/HIGH skills 248 -> 377/440 (85.7%); CRITICAL findings 4 -> 0, HIGH 956 -> 290, MEDIUM 1296 -> 647, LOW 61 -> 12, with LP1/E2/AE1/LP3/SC8/SC9 cleared. Post-audit review repaired `agent-manager/scripts/install.sh` (`fi`), `agent-manager/evals/evals.json`, `lightpanda/evals/evals.json`, and `animato/SKILL.md` + `animato_agent.py`. Kept 32 shared `scripts/preflight.py` helpers byte-identical (`sha256` `ddf0bc5f5f98b758`), synced manifest descriptions, regenerated projections, and updated READMEs + changelogs + `setup-all-skills-prompt.md`.
- 2026-11-16 full install: 440/440 catalog skills synced in shared root `~/.agents/skills` (`missing=0`, `diff_skill_md=0`, `~/.local/bin/jeo-skill` byte-identical to repo) via `scripts/skills-upgrade.sh --skip-pull --replace-copies`; non-catalog skills preserved.
- Host roots `claude`, `pi`, `gjc`, `antigravity`, `cursor`, `aside-user`, `opencode-config` are per-skill symlinked to `~/.agents/skills` with `broken_links=0` across all 7 roots.
- 2026-11-17 Jev metadata-aware routing, SSOT indexing, OpenSpace prior/fallback, 3-tier assist & README sync (`4c3da180` + `220ff7fb` + `eddf38b4`+): upgraded `jev/jev-harness.mjs`, `jev/jev-plugin.mjs`, `.agent-skills/openspace/scripts/route_prompt.py`, `scripts/setup-workspace.py`, `scripts/skills-upgrade.sh`, `README*.md`, `jev/README.md`, and `changelog/{en,ko}/2026-11.md` / `CHANGELOG.md` with `.agent-skills/skills.json` (`relationship_groups`, 440 skills) SSOT + `SKILL.md` auxiliary frontmatter indexing, `SKILL.toon` / fenced-code-aware excerpting, `budgetCandidates`, bilingual KO/EN BM25+IDF prefiltering unified with OpenSpace BM25 prior (`OPENSPACE_PRIOR_WEIGHT=3.0`) & outage fallback, enriched `route-skills` `topK` output, 3-tier hierarchical `assist` injection, and all 7 System One CLI commands (`decide-action`/`gate-tool` tier-gating preserved). Synced to `~/.agents/jev/`.
- `scripts/skills-upgrade.sh` (pull → doctor → shared-root refresh → prune-retired → link reconcile → verify) runs end-to-end with PASS; `scripts/refresh-host-links.py` is idempotent (re-run = empty plan); cron-safe PATH fallback for npx
- Weekly launchd job `com.jeo-skills.skills-upgrade` installed (Monday 09:30, logs in `~/.local/state/jeo-skill/upgrade.log`)
- Catalog projections validate; root `.gitignore` covers everything by default
- 2026-11-13 main-only consolidation: source catalog is 432 skills after preserving the local `agenticskills` removal on latest `origin/main`. Deleted nine local and three origin branches after a complete-history bundle backup under `~/.local/state/jeo-skills/backups/main-only-20261113-165751/`; only `main` remains. Six temporary worktree directories were already absent, so only their stale registrations were pruned; their former uncommitted edits are not in the backup. Existing local notes and asset drafts remain uncommitted. English, Korean and Spanish READMEs now distinguish installation, setup, observed usage and runtime activation; generated projections, strict scoped links, frontmatter, flat layout, router doctor and install previews passed.
- 2026-11-13: added `nvidia-skill-evaluator` at upstream `12b387f7a62b5f3e0de9eff392a3f6b7e952f2c2`; source catalog 432 skills. Standards, catalog projections, 15 focused offline tests, 12 selected-source hashes and isolated-HOME five-file installation passed. The initial real-manifest smoke caught raw-versus-blob URL drift; a shipped-manifest regression now guards that boundary. This is operator/support verification, not an evaluator, scanner, provider or Tier 3 runtime claim.
- 2026-11-13: added `donchitos-game-studios`, a pinned operator for the Donchitos game-project template; catalog 433. The [research](../.agent-skills/donchitos-game-studios/references/research.md) separates 75 canonical workflows and three aliases from 78 independent packages. Eighteen offline tests, 12 selected hashes, guide standards and isolated-HOME ten-file installation passed. Quality-check is 92.8 with publication incomplete; no engine/browser/agent/scanner runtime or paired lift is claimed. See [quality-check interpretation](patterns/skill-quality-triage.md) before bulk edits.
- 2026-11-10: published `revfactory-harness` v1.0.0 to remote `main` at `a3eb7dd2`, bringing the source catalog to 427 skills. Upstream `revfactory/harness` v2.1.0 is pinned at `92d9f1b29e7af81acebf51a9fcd1832e739a1414`; the existing `harness2` and retired `harness` mapping are preserved. New offline suite: 33/33; standards, catalog, scoped links, and a real isolated-HOME installation passed. No user-root installation, Claude plugin activation, or paid run was performed. The original checkout remains on the user's `feat/craft-anything-skill` branch; implementation used `/tmp/jeo-skills-revfactory-harness`.

**Not yet built:**
- No `update`/`sync` command inside the `jeo-skill` router CLI itself (upgrade flow lives in `scripts/skills-upgrade.sh`)

**Known issues:**
- CRITICAL: after symlink conversion, never re-run per-host copy targets (`jeo-skill install -a claude-code` / gjc / antigravity) — installer rmtree can follow symlink slots and delete shared-root originals. Shared-root refresh + `refresh-host-links.py` only.
- Stale-opencode and stale-cursor copy cleanup matters: catalog-matched stale copies reappear if someone re-runs per-host copy installs (see `refresh-host-links.py --replace-copies` to quarantine + convert)
- `opencode-config` host intentionally not in default link set (openspace already serves shared root; adding links would double-list skills)
- Version numbers and statuses are point-in-time claims; re-verify before relying on them. Details belong in `context/` files.

## Routing Table

Load the relevant file based on the current task. Always load `context/architecture.md` first if not already in context this session.

| Task type | Load |
|-----------|------|
| Understanding how the system works | `context/architecture.md` |
| Working with a specific technology | `context/stack.md` |
| Writing or reviewing code | `context/conventions.md` |
| Making a design decision | `context/decisions.md` |
| Setting up or running the project | `context/setup.md` |
| Refreshing/upgrading symlinked host skills | [skills-upgrade-refresh.md](patterns/skills-upgrade-refresh.md) |
| Adding source-pinned operator skills | [source-pinned-skills.md](patterns/source-pinned-skills.md) |
| Evaluating skill quality findings | [skill-quality-triage.md](patterns/skill-quality-triage.md) |
| Any specific task | Check `patterns/INDEX.md` for a matching pattern |

## Behavioural Contract

For every task, follow this loop:

1. **CONTEXT** — Load the relevant context file(s) from the routing table above. Check `patterns/INDEX.md` for a matching pattern. If one exists, follow it.
2. **BUILD** — Do the work. If a pattern exists, follow its Steps. If you are about to deviate from an established pattern, say so before writing any code — state the deviation and why.
3. **VERIFY** — Load `context/conventions.md` and run the Verify Checklist item by item. State each item and whether the output passes. Do not summarise — enumerate explicitly.
4. **DEBUG** — If verification fails or something breaks, check `patterns/INDEX.md` for a debug pattern. Follow it. Fix the issue and re-run VERIFY.
5. **GROW** — After meaningful work, run this binary checklist:
   - **Ground:** What changed in reality? Name the changed behavior, system, command, dependency, or workflow.
   - **Record:** If project state changed, update the "Current Project State" section above. If documented facts changed, update the relevant `context/` file surgically. Record a new behavioral claim about specific code as its own entity (`mex-agent wiki apply` with a `create-entry` operation), grounded to every symbol whose change could make it false and naming the identifiers and literals it depends on.
   - **Connect:** Link section entities to their enclosing knowledge with `refines` using existing ids. Preview missing structural links with `mex-agent wiki link-sections`, then apply explicitly. Review semantic relationships from evidence; do not connect records just because they share keywords or code groundings.
   - **Orient:** If this task can recur and no pattern exists, create one in `patterns/` using `patterns/README.md`, then add it to `patterns/INDEX.md`. If a pattern exists but you learned a gotcha, update it.
   - **Write:** Bump `last_updated` in every scaffold file you changed. Read `mex-agent logging --json` before optional `mex-agent log` notes: `significant` records material rationale, `checkpoints` batches useful notes at task/session boundaries, and `manual` avoids unsolicited notes. Honor explicit user log requests in every mode; mandatory workflow Activity and recovery audits remain required.
