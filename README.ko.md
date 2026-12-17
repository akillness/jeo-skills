<div align="center">

<img src="assets/readme-cover.webp" alt="별빛 도서관에서 붉은 가재 마법사와 후드 인형이 스킬을 살펴보는 그림" width="100%">

# jeo-skills

**여러 에이전트에서 필요한 스킬을 찾고, 선택해 설치하고, 각 호스트에 맞게 운영하세요.**

[![Skills](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fakillness%2Fjeo-skills%2Fmain%2F.agent-skills%2Fskills.json&query=%24.skill_count&label=skills&color=137E73&style=flat-square)](#-스킬-목록)
[![Categories](https://img.shields.io/badge/categories-10-12231E?style=flat-square)](#-카테고리)
[![Format](https://img.shields.io/badge/format-SKILL.md-AC6415?style=flat-square)](https://agentskills.io/specification)
[![CI](https://img.shields.io/github/actions/workflow/status/akillness/jeo-skills/ci.yml?branch=main&label=CI&style=flat-square)](https://github.com/akillness/jeo-skills/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-AC6415?style=flat-square&logo=buy-me-a-coffee)](https://www.buymeacoffee.com/akillness3q)

[빠른 시작](#-빠른-시작) · [작동 방식](#-작동-방식) · [카테고리](#-카테고리) · [설치 옵션](#-설치-옵션) · [지원 런타임](#-지원-런타임) · [라우터 CLI](#-라우터-cli) · [수명 주기](#-사용-추적-및-정리) · [선택적 통합](#-선택적-통합) · [스킬 목록](#-스킬-목록)

[English](README.md) · **한국어** · [Español](README.es-ES.md)

</div>

---

## 라이선스 및 출처

프로젝트가 작성한 부분에는 [MIT 라이선스](LICENSE)가 적용됩니다. 사본이나 상당 부분을 배포할 때 저작권 및 허가 고지를 유지해야 합니다. 제3자 구성 요소에는 별도 조건이 적용될 수 있으므로 [업스트림 출처와 라이선스](docs/attribution.md) 및 각 라이선스·고지 파일도 확인하세요.

---

## ✨ 한눈에 보기

| 영역 | 내용 |
|---|---|
| **카탈로그** | 스킬마다 하나의 폴더: `.agent-skills/<name>/SKILL.md`, 개방형 Agent Skills 형식 |
| **메타데이터** | 카테고리, 하위 카테고리, 인터페이스, 번들 및 관계 데이터는 `.agent-skills/skills.json`에 한 번만 저장됩니다 |
| **라우터** | `jeo-skill`로 찾아보고 검색하고 선택 항목을 미리 본 다음, 선택한 항목만 설치합니다 |
| **런타임** | 대부분의 에이전트가 공유하는 루트와 Claude Code, GJC, Antigravity, Aside용 네이티브 루트 |
| **수명 주기** | 보존된 기록에서 관찰된 호출·로드 이력으로 정리 후보를 찾고, 변경 전 미리 보기와 격리 후 복원을 지원합니다 |
| **선택 사항** | OpenSpace 라우팅, Jev, Jevgrep은 별도의 설정 및 승인 경계를 따르며 스킬을 설치해도 자동 활성화되지 않습니다 |

## 🚀 빠른 시작

**옵션 A: 에이전트가 설치하도록 합니다.** Claude Code, Codex, Antigravity CLI(`agy`), Kimi Code, Grok Build, OpenCode 또는 다른 코딩 에이전트에 다음을 붙여 넣으세요.

```text
Read https://raw.githubusercontent.com/akillness/jeo-skills/main/setup-all-skills-prompt.md in full and follow it to install the jeo-skills.
```

이 가이드는 운영체제와 에이전트를 감지하고 기본 `full` 모드에서 전체 카탈로그와 고정 버전 공유 CLI 7종을 설치합니다. 먼저 전역·사용자 범위를 확인하며, 새 `second-brain` 볼트(`~/vaults/jeo-second-brain`)와 자동화를 기본 설정으로 함께 설치합니다(`JEO_SKILLS_SECOND_BRAIN=skip`으로 건너뛰기 가능; 기존 `~/vaults/llm-wiki` 등 기존 볼트는 변경하지 않음). `core only`는 `starter` 번들만, `minimal`은 라우터와 CLI 링크만 설치합니다. 사용자나 타사 스킬을 임의로 삭제하지 않습니다.

**옵션 B: 라우터를 설치한 다음 스킬을 선택합니다.**

```bash
curl -fsSL https://raw.githubusercontent.com/akillness/jeo-skills/main/install.sh | bash
jeo-skill doctor                                    # 카탈로그 및 설치 사전 요건 확인
jeo-skill search "react performance"                # 스킬 검색
jeo-skill install react-best-practices --global --dry-run   # 미리 보기
jeo-skill install react-best-practices --global --yes      # 설치
```

> [!TIP]
> 설치 후 `jeo-skill`을 찾을 수 없으면 `$HOME/.local/bin`을 `PATH`에 추가하세요. `context7`을 함께 선택하면 `ctx7@0.11.1`(Node.js 22.20+, Windows 제외)을 설치하고, `install.sh`는 기본값 `JEO_SKILLS_STAR=true`를 적용합니다. 자세한 경계와 예외 설정은 [설치 옵션](#-설치-옵션)을 확인하세요.

## 🧭 작동 방식

<img src="assets/how-it-works.webp" alt="스킬 카탈로그에서 선택·설치·검증을 거쳐 에이전트 호스트로 전달되는 5단계 흐름과 선택적 OpenSpace 라우팅, Jev 컨트롤 플레인, Jevgrep 및 파일 배치가 호스트 활성화나 제공자 승인을 뜻하지 않는다는 안내" width="100%">

<details>
<summary>카탈로그에서 호스트까지의 흐름 보기</summary>

1. **카탈로그.** 스킬은 `.agent-skills/<name>/SKILL.md` 형태로 평평하게 유지됩니다. 카테고리·번들·관계 정보는 `.agent-skills/skills.json`에서 중앙 관리하며, 분류를 위한 중첩 폴더는 만들지 않습니다.
2. **라우터.** `jeo-skill`은 `skills.json`을 기준으로 이름, 번들, 카테고리 및 하위 카테고리를 확인하고, 기록하기 전에 정확한 선택 항목을 표시합니다.
3. **설치.** 선택 항목은 `npx skills@1.7.0 add`에 위임되며, 256 KiB 고정 버퍼 기반 단일 패스 스트리밍 복사·SHA-256 검증, 반복형 `os.scandir` 순회, 동일 파일 재기록 생략을 통해 각 대상 런타임 루트에 투영됩니다.
4. **로드.** 각 호스트는 자체 루트에서 스킬을 검색합니다. 배치는 활성화가 아닙니다. 로딩, 권한, 모델 선택 및 실행은 호스트가 담당합니다.

</details>

## 🗂 카테고리

<img src="assets/catalog-map.webp" alt="Web, Infrastructure, Game, Creative Media, CLI Tools, AI and Agents, Engineering, Research and Analysis, Business, Utilities 10개 카테고리와 하위 분류를 보여주는 타일 지도" width="100%">

| 카테고리 | 초점 | 찾아보기 |
|---|---|---|
| 🌐 Web | 프런트엔드, 백엔드, 디자인, API, 인증, 데이터, 테스트, 그래픽 | `jeo-skill list -c web` |
| 🏗 Infrastructure | 배포, 환경, 관측 가능성, 보안, 클라우드 데이터 | `jeo-skill list -c infrastructure` |
| 🎮 Game | 클라이언트, 웹, 디자인 UI, 오디오, 모션 VFX, QA 및 릴리스 | `jeo-skill list -c game` |
| 🎬 Creative Media | 이미지, 비디오, 모션, 오디오, 프레젠테이션, 다이어그램 | `jeo-skill list -c creative-media` |
| ⌨️ CLI Tools | 개발자, AI, 미디어, 자동화, 검색 및 벤치마크 CLI | `jeo-skill list -c cli-tools` |
| 🤖 AI & Agents | 오케스트레이션, 에이전트 프레임워크, 평가, 메모리, 계획 | `jeo-skill list -c ai-agents` |
| 🧰 Engineering | 코드 품질, 테스트, 아키텍처, 문서화, 탐색 | `jeo-skill list -c engineering` |
| 🔭 Research & Analysis | 학술, 웹 리서치, 데이터 분석, 실험, 인텔리전스 | `jeo-skill list -c research` |
| 📣 Business | 마케팅, 지원, 제품 디스커버리, 전략, 실행, 성장 | `jeo-skill list -c business` |
| 🔧 Utilities | 지식, 파일, Git, 워크스페이스, 프로젝트 관리 | `jeo-skill list -c utilities` |

전체 생성 목록은 [스킬 목록](#-스킬-목록)에 있습니다.

## 📦 설치 옵션

| 목표 | 방법 |
|---|---|
| 에이전트의 안내에 따라 전체 설치 | [빠른 시작](#-빠른-시작)의 설정 프롬프트를 붙여 넣습니다 |
| 라우터만 설치(기본값) | 한 줄 명령을 그대로 사용합니다 |
| 라우터 + `starter` 번들 | `JEO_SKILLS_SELECTION=bundle`을 지정한 한 줄 명령 |
| 전체 카탈로그 + 공유 도구·워크스페이스 설정 | `JEO_SKILLS_SELECTION=all`을 지정한 한 줄 명령. 전역 모드에서는 공유 CLI 7종과 워크스페이스 설정도 실행하므로 [설치 가이드](setup-all-skills-prompt.md)의 승인 경계를 먼저 확인합니다 |
| 선택적 설정 없이 전체 카탈로그 설치 | `jeo-skill install --all --global --yes` (`--setup`과 `--with-hooks` 없이 실행; 아래 Context7 CLI 설치 포함) |
| 현재 프로젝트에만 설치 | `INSTALL_GLOBAL=false`를 지정한 한 줄 명령. `all`은 전역 도구 설치를 건너뛰고 부분 실패로 보고합니다 |
| 변경 없이 미리 보기 | `JEO_SKILLS_DRY_RUN=true`를 지정한 한 줄 명령 |
| 특정 스킬 | `jeo-skill install <name> [<name> ...] --global --yes` |
| 특정 스킬 + 도구 설치 또는 스모크 검증 | `jeo-skill install <name> ... --global --yes --setup` (지원되는 스킬에 한함). `--with-hooks`는 `--setup`을 포함하며 지원되는 훅/MCP 등록 단계도 실행합니다. [도구별 범위](setup-all-skills-prompt.md#step-5--full-mode-shared-tools)를 먼저 확인하세요 |
| 번들 또는 카테고리 일부 | `jeo-skill install --bundle <bundle> --global --yes` 또는 `--category <id> [--subcategory <id>]` |
| GitHub 프로그램 5종 운영 가이드 + 준비 상태 리포트 | `jeo-skill install --bundle github-five-programs --global --yes --setup`. `JEO_SKILLS_SELECTION=bundle JEO_SKILLS_BUNDLE=github-five-programs`를 지정한 한 줄 명령도 가이드 설치 후 같은 리포트를 출력합니다. **리포트 단계만** 오프라인·읽기 전용이며 업스트림 프로그램을 설치·시작하거나 네트워크에 접속하지 않습니다 |

설치 프로그램 변수는 파이프 오른쪽의 `bash`에 지정합니다.

```bash
URL=https://raw.githubusercontent.com/akillness/jeo-skills/main/install.sh
curl -fsSL "$URL" | JEO_SKILLS_SELECTION=bundle bash
curl -fsSL "$URL" | JEO_SKILLS_DRY_RUN=true INSTALL_GLOBAL=false bash
```

`--dry-run`은 선택 항목·대상 경로·실행 예정 명령을 확인하는 용도이며 실제 설치나 호스트 활성화를 검증하지 않습니다. `install.sh`의 미리 보기는 런타임 지원 여부·계정·카탈로그 선택의 유효성을 실제 실행 시점까지 확인하지 않습니다. 준비 상태 리포트의 `ready`도 로컬 사전 점검 통과를 뜻할 뿐, 프로그램의 실제 실행이나 서비스 연결을 보증하지 않습니다.

<details>
<summary><b>번들</b> — 엄선한 시작 세트 18종</summary>
| 번들 | 스킬 |
|---|---|
| `starter` | jeo-skill, skill-standardization, codebase-search, git-workflow, debugging, testing-strategies, image-to-github-repo, obsidian-second-brain |
| `cli-core` | jeo-skill, rtk, semble, zvec-grep, graphify, scrapling, obsidian-second-brain |
| `web-frontend` | react-best-practices, responsive-design, web-accessibility, design-system, web-design |
| `web-backend` | api-design, authentication-setup, database-schema-design, backend-testing |
| `web-design` | web-design, design-system, responsive-design, web-accessibility |
| `infrastructure-core` | deployment-automation, environment-setup, monitoring-observability, security-best-practices |
| `game-client` | unity-gamedev-skill-pack, game-performance-profiler, awesome-gamedev-agent-skills, donchitos-game-studios |
| `game-web` | web-game-development, threejs-fundamentals, implement-fog-of-war |
| `game-art` | game-vfx, rfxgen, perfectpixel, open-design-game-ui-concept, unirig |
| `media-video` | video-production, video-shotcraft, video-motion-previs, shopping-shorts, filmcraft |
| `skill-authoring` | skill-standardization, write-a-skill, upskill |
| `product-management` | pm-skills, create-prd, user-stories, opportunity-solution-tree, north-star-metric |
| `langchain` | langchain-fundamentals, langgraph-fundamentals, deep-agents-core, langsmith |
| `knowledge-repositories` | 22 ontology, code-graph, memory 및 retrieval 운영 가이드 (`jeo-skill install --bundle knowledge-repositories --dry-run`) |
| `ui-design-repositories` | 10 source-pinned UI operators (`jeo-skill install --bundle ui-design-repositories --dry-run`) |
| `game-source-repositories` | 10 source-pinned 게임 개발 도구 운영 가이드 (`jeo-skill install --bundle game-source-repositories --dry-run`) |
| `github-five-programs` | fabric, moneyprinter-v2, agent-s, google-maps-scraper, gitingest: 오픈소스 프로그램 5종 운영 가이드, 그중 4종은 source-pinned (`jeo-skill install --bundle github-five-programs --dry-run`) |
| `coding-agent-ecosystem` | 컨텍스트/메모리, 코드/브라우저, 개발 방법론, 멀티 에이전트 오케스트레이션, 제어/모니터링 분야 큐레이션 운영 가이드 19종 (`rtk`, `thedotmack-mem`, `beads`, `context-mode`, `graphify`, `serena`, `context7`, `chrome-devtools-mcp`, `superpowers`, `spec-kit`, `gstack`, `official-agent-skills`, `ruflo`, `orca`, `wshobson-agents`, `happy`, `cc-switch`, `jarrodwatts-hud`, `ccusage`; `oh-my-claudecode` 제외) |

대부분의 리포지터리 운영 스킬은 고정된 소스를 안내하며, 설치해도 업스트림 프로젝트를 설치·실행·연결하지 않습니다. 아래 설명된 Context7 CLI 설치는 예외이며, 활성화와 연결에는 별도 승인이 필요합니다.

</details>

<details>
<summary><b>온디맨드 경계</b> — 소스 고정 운영 가이드, Context7 및 GitHub 스타 동작</summary>

| 스킬 / 기능 | 범위 및 승인 경계 | 참고 |
|---|---|---|
| `coding-agent-ecosystem` | 코딩 에이전트 생태계 20선 링크 중 `oh-my-claudecode`를 제외한 19종(신규 13종 source-pinned 가이드 + 기존 6종); 카탈로그 설치는 문서와 오프라인 `preflight.py`만 복사하며 플러그인·MCP·데몬·실제 설정 변경은 별도 승인 필요 | [설치 범위](setup-all-skills-prompt.md#coding-agent-ecosystem-on-demand-19-curated-repositories) · [출처별 라이선스](docs/attribution.md) |
| `game-source-repositories` | 게임 개발 도구 가이드 10종(물리, 지형, 재질, 이펙트, 경로 탐색, 애니메이션, 그래픽, 메시, 노이즈); 업스트림 도구를 설치·실행하지 않음 | [설치 범위](setup-all-skills-prompt.md#game-development-source-guides-on-demand) · [출처별 라이선스](docs/attribution.md) |
| [`rete`](.agent-skills/rete/SKILL.md) | [`caviri/rete`](https://github.com/caviri/rete) `0.7.8` source-pinned 운영 가이드(단일 파일 `.rete` RDF 아카이브, SPARQL/SHACL, 포맷 `0x08`); `pip`/`npm` `rete-graph`는 네이티브 `rete` CLI를 포함하지 않으며, `rete serve`·`--fetch-contexts`·S3/R2 CORS 수정·비공개 그래프의 호스트 MCP 전송은 별도 승인/경계 필요 | [설치 가이드](setup-all-skills-prompt.md#rete-single-file-rdf-archive--sparql-operator-on-demand) · [출처별 라이선스](docs/attribution.md) |
| [`lightpanda`](.agent-skills/lightpanda/SKILL.md) | Lightpanda 1.0.2(fetch, CDP, MCP) 운영 가이드 + 오프라인 메타데이터 진단; 브라우저 설치·접근·서버·자격 증명은 별도 승인 | [설치 가이드](setup-all-skills-prompt.md#lightpanda-browser-operator-on-demand) |
| [`browser-use`](.agent-skills/browser-use/SKILL.md) | 운영 가이드 + 오프라인 프리플라이트; 패키지/브라우저 설치, 사이트 접근, 클라우드·모델 호출 및 계정은 별도 승인 | [설치 가이드](setup-all-skills-prompt.md#browser-use-operator-on-demand) |
| [`flide`](.agent-skills/flide/SKILL.md) | 의사결정 추론 가이드 + 오프라인 프리플라이트; 패키지/모델 다운로드, GPU 사용, 서버 기동은 별도 승인 | [설치 가이드](setup-all-skills-prompt.md#flide-decision-inference-on-demand) |
| [`impeccable`](.agent-skills/impeccable/SKILL.md) | `pbakaus/impeccable` 4.8.0 운영 가이드(동일 폴더명 `impeccable` 사용 — 쓰기 전 오프라인 doctor 확인); npm·엔진·훅·스캔·live 모드는 별도 승인 | [설치 가이드](setup-all-skills-prompt.md#impeccable-design-operator-on-demand) |
| [`donchitos-game-studios`](.agent-skills/donchitos-game-studios/SKILL.md) | 프로젝트 템플릿 고정 운영 가이드(정규 75 + 별칭 3, 공개 파일 12개 오프라인 검사), 78개 전역 설치 아님; 복제·`/adopt`·훅·의존성은 별도 승인 | [딥리서치](.agent-skills/donchitos-game-studios/references/research.md) · [업스트림](.agent-skills/donchitos-game-studios/references/upstream.md) · [설치 가이드](setup-all-skills-prompt.md#claude-code-game-studios-on-demand-project-template-not-global-skill-pack) |
| [`revfactory-harness`](.agent-skills/revfactory-harness/SKILL.md) | [revfactory/harness v2.1.0](https://github.com/revfactory/harness/tree/92d9f1b29e7af81acebf51a9fcd1832e739a1414) 고정 운영 가이드(공개 파일 18개 해시 검증, `runtime_verified: false`); `harness2` 및 은퇴한 `harness`와 별개 | [설치·승인 경계](setup-all-skills-prompt.md#revfactory-harness-team-architecture-factory-on-demand) |
| [`elephant-goldfish-model`](.agent-skills/elephant-goldfish-model/SKILL.md) | [Google Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model) 설계·검토 흐름 안내; 업스트림 플러그인을 활성화하지 않으며 새 컨텍스트 검토에는 실제 격리된 서브에이전트 필요 | [설치 경계](setup-all-skills-prompt.md#elephant-goldfish-model-on-demand) |

**Context7 CLI (`ctx7@0.11.1`):** `jeo-skill install`에서 `context7`을 선택하면 기존 `ctx7`이 없을 때 npm으로 `ctx7@0.11.1`을 설치합니다(Node.js 22.20+ 필요, Windows 미지원 및 안전 실패, `--dry-run` 시 다운로드 없음). 프로젝트 설치는 `.agents/context7`, 전역 설치는 `~/.local/share/jeo-skill/context7` 아래에 두며 해당 `node_modules/.bin`을 `PATH`에 추가해야 합니다. 불완전한 기존 대상은 덮어쓰지 않고 실패합니다. 직접 실행하는 `npx skills add`는 이 설치를 수행하지 않으며, 로그인·MCP 등록·설정 변경·원격 요청은 별도 승인이 필요합니다.

**기본 GitHub 스타 (`JEO_SKILLS_STAR=true`):** 설치 시 `akillness/jeo-skills` 스타가 기본 활성화되며 프롬프트 없이 인증된 `gh`로 PUT 직후 GET 확인을 수행합니다(확인 실패 시 경고 후 계속). 건너뛰려면 `JEO_SKILLS_STAR=false`를 지정하세요. `JEO_SKILLS_DRY_RUN=true`에서는 GitHub 쓰기를 하지 않습니다.

</details>

## 🖥 지원 런타임

<details>
<summary>호스트별 설치 경로와 경계 보기</summary>

아래는 `jeo-skill install --agent <값>`의 설치 대상 경로입니다. 파일 배치와 호스트의 실제 스킬 탐색·활성화는 별도로 확인해야 합니다. GJC와 Antigravity의 전역 네이티브 경로에는 공유 루트에 설치한 선택 항목을 추가로 복사합니다.

| 런타임 | `--agent` | 전역 루트 | 프로젝트 루트 |
|---|---|---|---|
| JeoPi · Jeo(`jeo-code`) · OMP(`oh-my-pi`) | `universal` (기본값), `jeopi`, `jeo`, `omp` | `~/.agents/skills` | `.agents/skills` |
| Codex | `codex` / `universal` | `~/.agents/skills` | `.agents/skills` |
| Kimi Code | `kimi` / `kimi-code-cli` | `~/.agents/skills` | `.agents/skills` |
| OpenCode · Cursor | `opencode` / `cursor` / `universal` | `~/.agents/skills` | `.agents/skills` |
| Claude Code | `claude-code` / `claude` | `~/.claude/skills` (또는 `$CLAUDE_CONFIG_DIR/skills`) | `.claude/skills` |
| GJC | `gjc` | `~/.gjc/agent/skills` (설정 디렉터리 재정의는 아래 참고) | `.gjc/skills` |
| Pi | `pi` | `~/.pi/agent/skills` | `.pi/skills` |
| Antigravity CLI (AGY) | `agy` / `antigravity-cli` | `~/.gemini/antigravity-cli/skills` | `.agents/skills` |
| Grok Build | `grok` | `${GROK_HOME:-$HOME/.grok}/skills` | `.grok/skills` |
| Antigravity IDE | `antigravity` | `~/.gemini/config/skills` | `.agents/skills` (라우터 대상, IDE 탐색 미검증) |
| Crush | `crush` | `~/.config/crush/skills` | `.crush/skills` |
| Aside | `aside` + `--aside-account <id>` | `~/.aside/u/<id>/skills/user/` | — |

GJC 전역 설정 디렉터리는 `GJC_CONFIG_DIR`, 다음으로 `PI_CONFIG_DIR`를 따르며, 라우터는 프로젝트 `.env`와 같은 값이나 `..`가 포함된 값을 재정의로 사용하지 않습니다. Crush 전역 경로는 현재 라우터 구현의 고정 경로인 `~/.config/crush/skills`입니다. 위 표가 호스트의 모든 추가 탐색 경로를 나열하는 것은 아닙니다.

> [!NOTE]
> 이 가이드의 현재 호스트·설정 대상에서는 이전 `gemini-cli` 호스트/설치 별칭을 사용하지 않고 Antigravity CLI의 `agy`/`antigravity-cli`를 사용합니다. Google/Gemini 제공자·모델 이름과 AGY의 `.gemini` 저장 경로는 그대로 유효합니다. `kimi`는 `kimi-code-cli`로 정규화되어 공유 루트에 설치합니다. Kimi 자체는 `${KIMI_CODE_HOME:-$HOME/.kimi-code}/skills`와 프로젝트 `.kimi-code/skills`도 검색하지만, 라우터가 그 모든 경로에 복사한다는 뜻은 아닙니다.
> 
> `grok`는 Grok Build의 네이티브 대상이며 setup 가이드에서 명시적으로 선택할 때만 설정합니다. 설치 대상은 `JEO_SKILLS_AGENT=grok`, Jev 단일 프로필은 `JEV_AGENT=grok`로 선택하세요. 같은 이름의 Superagent/VibeKit CLI가 있으므로 setup은 `PATH`만 보고 자동 선택하지 않습니다. 컨트롤러의 `detect`는 바이너리 존재만 보고하며 구현 종류를 검증하지 않습니다. 그 바이너리가 스킬을 자동 로드한다고 가정하거나 자동 업그레이드하지 않습니다.
> 
> 설치하면 스킬 파일을 루트에 기록하지만 런타임에 로그인하거나 시작하거나 새로고침하지는 않습니다. 새로 설치한 스킬이 보이지 않으면 호스트를 새로고침하세요.

</details>

## 💻 라우터 CLI

<details>
<summary>탐색, 설치 및 관리 명령 보기</summary>

| 명령 | 기능 |
|---|---|
| `jeo-skill categories` | 카테고리 및 하위 카테고리 개수 |
| `jeo-skill list -c <category> [-s <subcategory>]` | 한 분류 구간의 스킬 |
| `jeo-skill search "<query>"` | 이름, 설명 및 분류 체계 검색 |
| `jeo-skill related <name>` | 함께 고려할 중복 또는 순차 스킬 |
| `jeo-skill install ... --dry-run` | 파일을 기록하지 않고 선택 항목 미리 보기 |
| `jeo-skill doctor` | 카탈로그, `npx`/Node.js 사전 요건 및 CLI 링크 확인 |
| `jeo-skill readiness [--global] [--json]` | fabric, moneyprinter-v2, agent-s, google-maps-scraper, gitingest의 오프라인 읽기 전용 준비 상태 리포트 |
| `jeo-skill usage scan` / `usage report` | 보존된 로컬 기록에서 호출·로드 이벤트를 수집하고 보고 |
| `jeo-skill prune-unused` / `restore` / `purge-quarantine` | 관찰된 사용이 없는 후보를 미리 보고 격리·복원·영구 삭제 |
| `jeo-skill prune-retired --global --dry-run` | 은퇴한 카탈로그 스킬의 오래된 사본 제거 계획 미리 보기 |
| `jeo-skill explore "<question>" --root <dir> --dry-run` | 선택적 Jevgrep 문서 검색 계획 미리 보기 |

모든 명령에서 사용할 카탈로그를 고정하려면 `JEO_SKILLS_CATALOG=/path/to/skills.json`을 설정합니다.

실제로 기록한 두 스킬 선택 미리 보기입니다. 설치나 제공자 활성화의 증거는 아닙니다.

<img src="assets/jeo-skill-dry-run.svg" alt="실제 기록된 미리 보기: responsive-design과 react-best-practices 두 스킬의 대상 경로와 실행 예정 명령을 표시하며 설치는 하지 않았습니다" width="100%">

</details>

## 🧹 사용 추적 및 정리

<img src="assets/skill-lifecycle.webp" alt="Track(usage scan, 로컬 사용 요약, used, protected, in grace, candidate), Clean up locally(prune-unused 미리 보기, Jev 리뷰 후 적용, 격리 배치, 복원 또는 영구 삭제), Maintainer(retire-unused-skills.py, 승인 목록, 재생성 및 검증, 실패 시 롤백) 세 트랙으로 나타낸 스킬 수명 주기" width="100%">

<details>
<summary>사용 상태, 격리 및 복원 절차 보기</summary>


`jeo-skill usage scan`은 로컬 런타임 기록(jeo, JeoPi, GJC, Pi, OMP, Claude, Codex, Gemini/Antigravity, OpenCode, Aside 세션 및 Jev 주입 원장)을 읽습니다. 사용 요약과 증분 스캔 메타데이터를 기본적으로 `~/.local/state/jeo-skill` 아래에 저장하며, 대화 기록 본문은 저장하지 않습니다. 기록에서 확인된 스킬 호출·읽기·주입 이벤트만 집계하고 프롬프트의 단순 언급은 제외하므로, 결과는 전체 사용 이력이 아닙니다.

| 상태 | 의미 |
|---|---|
| `used` | 보존된 기록에서 한 번 이상 호출되거나 로드됨 |
| `protected` | `jeo-skill`, `starter`/`cli-core`/`infrastructure-core` 번들, `usage keep` 고정 및 `usage relevance` 보호 |
| `in-grace` | 관찰된 사용이 없지만 추적 시작 또는 최초 설치 후 30일 유예 기간 이내 |
| `candidate` | 유예 기간 후에도 관찰된 사용이 없어 격리 대상 |

```bash
jeo-skill usage scan
jeo-skill usage report --status candidate
jeo-skill prune-unused --global                                   # preview only
jeo-skill prune-unused --global --apply --skip-jev-review         # or --jev-profile <p> --allow-remote
jeo-skill restore --list
jeo-skill restore --batch <batch-id> --apply
jeo-skill purge-quarantine --older-than 30 --apply                # permanent
```

> [!IMPORTANT]
> 관찰된 사용이 없다는 사실은 한 번도 쓰지 않았거나 앞으로도 필요 없다는 증거가 아닙니다. 런타임이 기록을 남기지 않거나 오래된 기록을 삭제했을 수 있습니다. `--apply`는 먼저 다시 스캔하며 현재 기록 저장소를 읽을 수 없으면 거부합니다. 이 카탈로그와 일치함을 입증할 수 있는 복사본만 이동하고, 타사 복사본과 심볼릭 링크는 유지합니다.

카탈로그 자체에서 스킬을 제거하는 것은 저장소 체크아웃에서 하는 별도의 유지관리자 단계입니다. 기본은 미리 보기이며, `--apply`에는 쉼표로 구분한 승인 이름과 검토 방식 선택이 필요합니다. 적용하면 프로젝션을 다시 생성하고 검증하며 실패하면 되돌립니다.

```bash
jeo-skill usage report --json > report.json
python3 scripts/retire-unused-skills.py --usage-report report.json                     # preview
python3 scripts/retire-unused-skills.py --usage-report report.json --apply \
  --approve name-a,name-b --skip-jev-review          # or --jev-profile <p> --allow-remote
```

</details>

## 🔄 설치된 스킬 최신 상태 유지

<details>
<summary>공유 루트를 새로 고치고 심볼릭 링크 호스트를 재조정하기</summary>


호스트별 스킬을 공유 루트(`~/.agents/skills`)로 연결하는 **스킬별 심볼릭 링크 구성을 사용 중이라면**, 공유 루트를 갱신한 뒤 호스트 링크를 재조정하세요. [전체 설치 가이드](setup-all-skills-prompt.md)가 모든 호스트에 이 구성을 보장하는 것은 아닙니다. 링크 구성에서는 호스트별 복사 설치기(`jeo-skill install -a claude-code`, `-a gjc` 등)로 덮어쓰지 마세요. 라우터는 심볼릭 링크 대상에 대한 쓰기를 거부하며, 아래 업그레이드 도구가 링크를 별도로 관리합니다.

```bash
bash scripts/skills-upgrade.sh              # pull → doctor → refresh → prune → reconcile → verify
bash scripts/skills-upgrade.sh --dry-run    # 쓰기 없이 계획만 생성
python3 scripts/refresh-host-links.py       # 링크 계획만 표시 (읽기 전용)
```

각 단계의 역할:

1. 신뢰된 체크아웃에서 `git pull --ff-only` — non-fast-forward면 실행 중단
2. `jeo-skill doctor`로 카탈로그 메타데이터·설치 사전 요건·CLI 링크 상태를 표시합니다. 이 단계의 실패만으로 업그레이드가 중단되지는 않으며, 전체 카탈로그 정합성 검증을 대신하지 않습니다.
3. `jeo-skill install --all --global --yes`로 공유 루트를 최신 카탈로그로 재작성(비심볼릭 `~/.agents/jev/skills.json` 스냅샷이 있으면 함께 갱신)
4. `jeo-skill prune-retired --global`로 은퇴한 카탈로그 사본 제거 (레거시 중복 정리 단계)
5. `scripts/refresh-host-links.py --apply` — 새로 추가된 스킬의 링크 생성, 끊긴 링크 제거, **호스트 로컬 비카탈로그 스킬은 절대 삭제하지 않음**
6. 검증: 스크립트에 경로가 정의된 선택 호스트 루트의 끊긴 링크를 검사합니다. `--dry-run`에서는 이 검사를 건너뛰며, 실제 호스트 활성화나 스킬 로드는 검증하지 않습니다.

| 옵션 | 효과 |
|---|---|
| `--hosts <목록>` | 호스트 지정 (기본 `claude,pi,gjc,antigravity,cursor,aside-user,opencode-config`) |
| `--skip-pull` | `git pull`만 생략합니다. 이후 `npx` 설치는 네트워크를 사용할 수 있으므로 오프라인 모드는 아닙니다 |
| `--replace-copies` | 낡은 실제 디렉터리 사본도 링크로 변환 (먼저 격리) |
| `SKILLS_UPGRADE_HOSTS` | 환경변수로 기본 호스트 지정 |

`--replace-copies`로 교체하는 실제 사본은 기본적으로 `~/.local/state/jeo-skill/quarantine/upgrade-<UTC>/` 아래에 격리합니다. 낡은 심볼릭 링크는 링크 자체를 제거하거나 다시 연결합니다. 정상 링크에 대한 재조정은 no-op이 될 수 있지만, 전체 업그레이드는 실행할 때마다 스킬 설치 명령을 호출합니다.

### 주기적 갱신

`scripts/com.jeo-skills.skills-upgrade.plist`는 주 1회(월요일 09:30) 업그레이드를 실행하는 launchd 템플릿으로, 로그는 `~/.local/state/jeo-skill/upgrade.log`에 남습니다. 스크립트는 `npx`를 찾지 못하면 로컬 nvm Node bin 경로를 추가합니다. 자동 갱신을 켜기로 한 경우 설치:

```bash
cp scripts/com.jeo-skills.skills-upgrade.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.jeo-skills.skills-upgrade.plist
```

</details>

## 🔌 선택적 통합

<img src="assets/jev-control-plane-flow.ko.webp" alt="Jev 컨트롤 플레인 흐름을 네 열로 나타낸 그림: (1) 15개 호스트의 훅 진입(네이티브 확장, 훅·어댑터, 수동 하네스)과 실패 시 차단되는 프로필·TTL 캐시 게이트, (2) route-skills 파이프라인(기권, BM25+밀집 하이브리드와 RRF, 검증 게이트, 주입 모드)과 턴 보호 루프(prune-context, review·gate-tool, moderate, evaluate-run), (3) 18018·18019 포트의 시맨틱 사이드카와 127.0.0.1:8017 우선순위 큐, (4) 신뢰 방화벽 뒤의 신뢰 등급별 백엔드(api, systemone, local, ollama, lmstudio). 하단의 세 가지 가드레일: 호스트 권한 우선, 조용한 대체 없는 실패 차단, 증명된 헤드만 permit 반환" width="100%">

<details>
<summary>선택적 라우팅·검색 통합과 Jev 프로필 경계 보기</summary>

| 통합 | 목적 | 설정 |
|---|---|---|
| **OpenSpace** | 선택적 로컬 프롬프트 시점 스킬 검색·라우팅 | [OpenSpace 설정](setup-all-skills-prompt.md#openspace-skill-finder-and-prompt-time-skill-routing) |
| **Jev** | 의사결정 하네스: 하이브리드 BM25+메타데이터 스킬 라우팅(선택적 `bge-m3`·`bge-reranker-v2-m3` v3 로컬 백엔드, `SKILL.toon`·섹션 계층 `assist` 주입), 컨텍스트·메모리 정리, 행동·도구 게이팅, 모더레이션 및 실행 평가 | `bash jev/jev-setup.sh --profile <name> ...` · [jev/README.md](jev/README.md) |
| **Jevgrep** | 선택한 스킬 또는 위키 문서의 원격 검색 | `jeo-skill explore "<question>" --root <dir> --dry-run` · [jevgrep](.agent-skills/jevgrep/SKILL.md) |

카탈로그에 포함된 운영 가이드를 설치해도 이 통합들이 자동으로 활성화되지는 않습니다. Jev와 Jevgrep은 구성된 백엔드로 데이터를 보낼 수 있습니다. `jeo-skill`에서는 이를 호출하는 명령(`prune-unused --apply`, `usage relevance`, `explore`)이 `--allow-remote` 없이는 원격 사용을 거부합니다. 독립 실행형 Jev 하네스는 구성된 백엔드로 직접 전송하므로, 사용하기 전에 호스팅 프로필을 승인하세요. OpenSpace 설정 및 호스트 활성화에도 별도 승인이 필요합니다.

명시적으로 요청한 Jev 설정이 실패해도 검증된 스킬 설치는 실패로 처리하지 않습니다. 경고를 확인하고 Jev 통합이 부분적으로 완료되었음을 별도로 확인하세요.

### Jev 에이전트별 프로필과 활성화 경계

Jev는 백엔드를 별도로 선택하고 옵트인한 뒤에만 설정합니다. 현재 가이드는 이전 `gemini-cli` 호스트/별칭을 설정 대상으로 사용하지 않으며, 이는 Google/Gemini 제공자·모델의 전역 종료를 주장하는 것이 아닙니다. 호스트와 모델·제공자는 별개입니다.

| canonical host ID | 기본 프로필 | 독립 실행형 설치 대상 및 비고 |
|---|---|---|
| `jeo` | `jeo` | `jeo` |
| `gjc` | `gjc` | `gjc` |
| `jeopi` | `jeopi` | `jeopi` |
| `pi` | `pi` | `pi` |
| `codex` | `codex` | `codex` |
| `claude` | `claude` | `claude-code` |
| `agy` | `agy` | `antigravity-cli` |
| `kimi` | `kimi` | `kimi-code-cli` (`skills@1.7.0`) |
| `grok` | `grok` | `grok` (Grok Build) |
| `opencode` | `opencode` | `opencode` |
| `omp` | `omp` | `omp` |
| `cursor` | `cursor` | `cursor` |
| `crush` | `crush` | `crush` |
| `antigravity` | `antigravity` | `antigravity` (IDE) |
| `aside` | `aside-u<account>` | `aside` 계정별 프로필 |

호스트 선택은 `JEV_AGENT` > `JEO_SKILLS_AGENT` 순서입니다. 두 변수가 없거나 값이 `universal`이면 감지된 호스트를 각각 독립적으로 구성합니다. 한 호스트의 프로필 우선순위는 `JEO_SKILLS_JEV_PROFILE` > `JEV_PROFILE` > `~/.agents/jev/agents.json`의 canonical host ID 매핑 > host ID와 같은 이름의 프로필입니다. Aside는 계정을 먼저 선택하고 `aside-u<account>`를 기본값으로 사용합니다.

호스트별 설정이 성공하면 기존 컨트롤러의 config-only 경로가 `~/.agents/jev/agents.json`에 canonical host ID 바인딩을 생성하거나 갱신합니다. 이 갱신은 기존 `native`·`scope`·사용자 지정 프로필 할당과 다른 호스트 항목을 보존하며, hook을 등록하지 않습니다. `agy`, `kimi`, `grok`, `opencode` 및 `cursor`를 제외한 기타 새 호스트의 프로필은 명시적 하네스·수동 경로만 제공하며 native hook 활성화를 주장하지 않습니다. `cursor`는 별도의 `jev-plugin.mjs hooks-install --agent cursor`로 hook 러너(스킬 이름 조언과 선택적 행동 검토)를 설치할 수 있지만, setup이 이를 자동으로 수행하지 않으며 실제 Cursor 세션에서는 검증되지 않았습니다.

컨트롤러(`jev-plugin.mjs`)의 `--agent`는 canonical host ID를 사용합니다. 독립 실행형 `jev-setup.sh --agent`의 값은 스킬 설치 대상(`claude-code`, `antigravity-cli`, `kimi-code-cli`, `grok` 등)입니다. 하네스(`jev-harness.mjs`)에는 `--agent` 옵션이나 호스트 자동 감지가 없으므로 모든 작업에 현재 프로필을 `--profile`로 명시해야 하며, 선택한 프로필이 없거나 비활성화되면 다른 프로필이나 레거시 공유 설정으로 대체하지 않습니다.

현재 프로필 상태만 읽으려면 다음처럼 실행하세요(`status`는 읽기 전용이며 구성된 로컬 백엔드를 확인할 수 있지만, 그 결과를 호스트 활성화나 모델 사용의 증거로 추론하지 않습니다).

```bash
node ~/.agents/jev/jev-harness.mjs \
  --profile "${JEV_PROFILE:?현재 할당된 Jev 프로필을 먼저 선택하세요}" status
```

모든 감지 호스트를 대상으로 설정하려면 설정 서브셸 내부에서만 `JEV_AGENT`, `JEV_PROFILE`, `JEO_SKILLS_AGENT`, `JEO_SKILLS_JEV_PROFILE`을 `unset`하고, 활성 세션 바깥의 값은 보존하세요. 프로필 설정만으로 native hook이 자동 활성화되지 않으며, 기존 실제 `HOME` 설치도 삭제하거나 초기화하지 않습니다. 자세한 호스트 매핑과 활성화 경계는 [Jev 활성화 및 프로필 표](jev/jev-control-plane.rule.md#activation-and-profiles), 설정 순서는 [설정 가이드](setup-all-skills-prompt.md#jev-control-plane-harness-system-one)와 [jev/README.md](jev/README.md)를 확인하세요.

</details>

## 📚 스킬 목록

> `.agent-skills/skills.json`에서 생성 · 589개 스킬 · 카테고리를 펼치면 스킬 목록이 보입니다.

### 🌐 웹 (81개)

하위 분류: `frontend` (16), `backend` (3), `design` (17), `api` (2), `auth` (1), `data` (14), `testing` (6), `accessibility` (1), `performance` (1), `graphics` (13), `capture` (7)

<details>
<summary>스킬 보기</summary>

| Skill |
|---|
| `ax` |
| `react-best-practices` |
| `react-bits` |
| `state-management` |
| `amrouter` |
| `colibri` |
| `pydantic-ai` |
| `astryx` |
| `build-daily-inspiration-sites` |
| `daily-ui-inspiration-capture` |
| `design-first-ui-prompting` |
| `design-system` |
| `devup-ui` |
| `html-to-interaction-prompts` |
| `lazyweb` |
| `responsive-design` |
| `stitch-skills` |
| `web-design` |
| `api-design` |
| `api-documentation` |
| `authentication-setup` |
| `database-schema-design` |
| `payloadcms` |
| `supabase-agent-skills` |
| `typesense` |
| `backend-testing` |
| `browser-harness` |
| `playwriter` |
| `web-accessibility` |
| `optimize-web-animations` |
| `threejs-animation` |
| `threejs-fundamentals` |
| `threejs-geometry` |
| `threejs-interaction` |
| `threejs-lighting` |
| `threejs-loaders` |
| `threejs-materials` |
| `threejs-postprocessing` |
| `threejs-shaders` |
| `threejs-textures` |
| `agentation` |
| `react-grab` |
| `slides-grab` |
| `stitched-full-page-capture` |
| `chatbot-template` |
| `airship` |
| `moli` |
| `lightpanda` |
| `design-taste-frontend` |
| `impeccable` |
| `higgsfield-websites` |
| `stagehand` |
| `helix-foundry` |
| `pg-jev` |
| `orionbelt-ontology-builder` |
| `open-ontologies` |
| `semantica` |
| `utopia` |
| `pixeltable` |
| `turbovec` |
| `pixelrag` |
| `superdesign` |
| `better-design` |
| `design-taste` |
| `canvas-ui` |
| `paper-shaders` |
| `ui-layouts` |
| `hyperiux` |
| `motion-primitives` |
| `cursify` |
| `trickle-ui` |
| `browser-use` |
| `modern-web-guidance` |
| `affectui` |
| `open-intelligent-ui` |
| `solid-glass` |
| `vercel-agent-ui` |
| `chrome-devtools-mcp` |
| `threejs-cinematic-scenes` |
| `playwright` |
| `auto-ontology` |

</details>

### 🏗 인프라 (37개)

하위 분류: `deployment` (3), `environment` (2), `observability` (4), `security` (12), `cloud-data` (9), `automation` (0), `tooling` (7)

<details>
<summary>스킬 보기</summary>

| Skill |
|---|
| `deployment-automation` |
| `vercel-deploy` |
| `environment-setup` |
| `system-environment-setup` |
| `log-analysis` |
| `monitoring-observability` |
| `openocta` |
| `security-best-practices` |
| `strix` |
| `firebase-cli` |
| `unity-cli` |
| `genkit` |
| `looker-studio-bigquery` |
| `zurp` |
| `ai-knowledge-management-platform` |
| `knowledge-catalog` |
| `cocoindex` |
| `pmtiles` |
| `vespa` |
| `langfuse` |
| `artex` |
| `rete` |
| `safe-anything` |
| `gguf-radar` |
| `promptfoo` |
| `skills-janitor` |
| `skillspector` |
| `claude-code-router` |
| `claude-squeeze` |
| `snyk-agent-scan` |
| `basinkv` |
| `kiri` |
| `agentic-attack-detections` |
| `claude-bughunter` |
| `gembridge` |
| `gggateway` |
| `security-audit-skill` |

</details>

### 🎮 게임 (72개)

하위 분류: `client` (13), `web` (7), `server` (1), `design-ui` (8), `audio` (1), `animation` (5), `motion-vfx` (5), `sprite-image` (4), `art-resources` (6), `storytelling` (0), `tooling` (15), `qa-performance` (5), `release` (2)

<details>
<summary>스킬 보기</summary>

| Skill |
|---|
| `implement-fog-of-war` |
| `unity-gamedev-skill-pack` |
| `agentic-gamedev-skills` |
| `web-game-development` |
| `bmad-gds` |
| `open-design-game-ui-concept` |
| `open-design-game-ui-handoff` |
| `open-design-game-ui-takeover` |
| `rfxgen` |
| `animato` |
| `unirig` |
| `dalamud-vfx-editor` |
| `game-vfx` |
| `perfectpixel` |
| `underworld-overseer-save-mapper` |
| `godogen` |
| `game-build-log-triage` |
| `game-demo-feedback-triage` |
| `game-performance-profiler` |
| `wai-play` |
| `game-ci-cd-pipeline` |
| `steam-store-launch-ops` |
| `unity-technologies-skills` |
| `multiplayer-game-architecture` |
| `game-design-theory` |
| `game-feel` |
| `game-ui-ux` |
| `awesome-gamedev-agent-skills` |
| `jolt-physics` |
| `terrain3d` |
| `material-maker` |
| `effekseer` |
| `godot-voxel-tools` |
| `recast-navigation` |
| `ozz-animation` |
| `the-forge` |
| `meshoptimizer` |
| `fastnoise2` |
| `donchitos-game-studios` |
| `gamefactory-3a` |
| `arnis` |
| `unity-skills` |
| `blender-skills` |
| `scenario-skills` |
| `threejs-game-skills` |
| `mengto-game-skills` |
| `video-to-game` |
| `threejs-ability-casting` |
| `isometric-voxel-builder` |
| `game-perf` |
| `sprite-gen` |
| `mono-pix` |
| `motion2mixamo` |
| `unimate` |
| `3d-vibe-coding` |
| `opengame` |
| `3ds-max-modeling-suite` |
| `game-anything` |
| `pixelcore` |
| `godot` |
| `unity-mcp` |
| `godot-ai` |
| `unreal-engine-skills` |
| `pixelfx` |
| `blender-gamedev-skills` |
| `phaser` |
| `rapier` |
| `universal-modder` |
| `ohmygame` |
| `dsh-game-studio` |
| `experience-engine` |
| `build-world` |

</details>

### 🎬 크리에이티브 미디어 (63개)

하위 분류: `image` (14), `video` (25), `motion` (6), `audio` (3), `presentation` (1), `diagram` (3), `design` (9), `capture` (0), `storytelling` (2)

<details>
<summary>스킬 보기</summary>

| Skill |
|---|
| `aura-asset-images` |
| `generate-reference-inspired-brand-worlds` |
| `god-tibo-imagen` |
| `paperbanana` |
| `unsplash-asset-images` |
| `browser-video-recording` |
| `gbro-collage-broll` |
| `opencut` |
| `video-production` |
| `filmcraft` |
| `video-shotcraft` |
| `video-to-superprompt` |
| `vox-director` |
| `video-motion-previs` |
| `elevenlabs-tts` |
| `presentation-builder` |
| `drawio` |
| `open-design` |
| `blender-mcp` |
| `webtoon-harness` |
| `palmier-pro` |
| `openstory` |
| `drama-skills` |
| `openmontage` |
| `open-generative-ai` |
| `higgsfield-generate` |
| `higgsfield-marketplace-cards` |
| `higgsfield-product-photoshoot` |
| `higgsfield-soul-id` |
| `higgsfield-youtube-thumbnail` |
| `higgsfield-video-explainer` |
| `higgsfield-brandkit` |
| `shopping-shorts` |
| `video-use` |
| `autoclip` |
| `moneyprinter-turbo` |
| `opencreator` |
| `voicestudio` |
| `diagram-design` |
| `artcraft` |
| `motionmaxxing` |
| `3dviz-pro-max` |
| `inkworks` |
| `waifu2x-vulkan` |
| `h3-creator-studio` |
| `captae` |
| `agentnative-v2` |
| `video-watermark-remover` |
| `ai-nsfw-art-generator` |
| `ai-youtube-shorts-generator` |
| `comfyui` |
| `sculta` |
| `rust-blender-mcp` |
| `langcore-live2d-studio` |
| `machinas-ugc-studio` |
| `ace-step` |
| `banana3-25d-parallax` |
| `ai-vision-lab` |
| `unrender` |
| `baku` |
| `banana3-3d-poster` |
| `awesome-muse-prompts` |
| `cpp-motion-guide` |

</details>

### ⌨️ CLI 도구 (59개)

하위 분류: `developer-cli` (13), `ai-cli` (26), `media-cli` (1), `automation-cli` (10), `search-cli` (8), `benchmark-cli` (1)

<details>
<summary>스킬 보기</summary>

| Skill |
|---|
| `context7` |
| `soup` |
| `caveman` |
| `ccpi-marketplace` |
| `cli-anything` |
| `ghgrab` |
| `jeo-skill` |
| `pretext` |
| `aider-cli-workflow` |
| `claudekit` |
| `fabric` |
| `ooo` |
| `open-code-review` |
| `zeude` |
| `compresso` |
| `codeflow` |
| `graphify` |
| `headroom` |
| `npm-git-install` |
| `okf` |
| `rtk` |
| `tokhub` |
| `scrapling` |
| `agent-reach` |
| `scrapingant-web-fetch` |
| `semble` |
| `zvec-grep` |
| `x-twitter-scraper` |
| `hyperfine-benchmarking` |
| `codeburn` |
| `mole` |
| `mcp-server-sv-number` |
| `zeroshot` |
| `k-skill-setup` |
| `jevgrep` |
| `openrig` |
| `uzu` |
| `context-mode` |
| `rea` |
| `llmfit` |
| `hyper-extract` |
| `leann` |
| `google-maps-scraper` |
| `gitingest` |
| `craft-anything` |
| `connectonion` |
| `flide` |
| `indra` |
| `happy` |
| `jarrodwatts-hud` |
| `ccusage` |
| `walle` |
| `zword` |
| `all-uncensored-ai` |
| `strata` |
| `awesome-free-fable` |
| `agent-desktop` |
| `agent-browser` |
| `herdr` |

</details>

### 🤖 AI 및 에이전트 (108개)

하위 분류: `orchestration` (34), `agent-frameworks` (27), `skill-authoring` (7), `evaluation` (10), `memory` (10), `planning-review` (13), `discovery` (5), `prompting` (2)

<details>
<summary>스킬 보기</summary>

| Skill |
|---|
| `bmad` |
| `deep-dive` |
| `deepinit` |
| `spec-kit` |
| `ecc` |
| `microsoft-agent-framework` |
| `openai-agents-python` |
| `goalflow` |
| `openexecutive` |
| `article-prompts-to-skills` |
| `skill-standardization` |
| `upskill` |
| `write-a-skill` |
| `langsmith` |
| `opik` |
| `skill-autoresearch` |
| `nvidia-skill-evaluator` |
| `kadath` |
| `mex` |
| `bmad-idea` |
| `grill-me` |
| `grill-with-docs` |
| `plannotator` |
| `survey` |
| `to-tickets` |
| `to-spec` |
| `triage` |
| `openspace` |
| `agentic-skills` |
| `prompts-chat` |
| `find-skills` |
| `mcp-builder` |
| `ask-matt` |
| `grilling` |
| `setup-matt-pocock-skills` |
| `to-questionnaire` |
| `wayfinder` |
| `writing-for-agents` |
| `agent-guardrails` |
| `agent-system-design` |
| `agent-tool-routing` |
| `reflexion-pattern` |
| `agent-manager` |
| `langchain-fundamentals` |
| `langchain-middleware` |
| `langchain-rag` |
| `langchain-dependencies` |
| `langgraph-fundamentals` |
| `langgraph-persistence` |
| `langgraph-human-in-the-loop` |
| `deep-agents-core` |
| `deep-agents-memory` |
| `deep-agents-orchestration` |
| `langchain-bmad` |
| `a2a-protocol` |
| `agent-benchmarking` |
| `agent-observability` |
| `multi-agent-eval-harness` |
| `agent-memory-architecture` |
| `okf-agent-memory` |
| `agent-workflow` |
| `agent-principles` |
| `paperclip` |
| `jev-control-plane` |
| `anyjev` |
| `typesafe-computer-use` |
| `jev-ultrafast` |
| `agentic-graphrag-blueprint` |
| `memmachine` |
| `memori` |
| `memsearch` |
| `harness2` |
| `ruflo` |
| `agent-beacon` |
| `agent-s` |
| `aidlc-workflows` |
| `revfactory-harness` |
| `elephant-goldfish-model` |
| `kagent` |
| `trulens` |
| `fastmcp` |
| `canyonos` |
| `agent-substrate` |
| `thedotmack-mem` |
| `superpowers` |
| `gstack` |
| `official-agent-skills` |
| `wshobson-agents` |
| `freellm-router` |
| `rollerskate-robot` |
| `gemini-trading-agents` |
| `crypto-ai-trading-bot` |
| `rpocket-agentower` |
| `ai-api-proxy` |
| `gemini-pro-engine` |
| `signal-ai-chatbot` |
| `memochka-telegram-bot` |
| `token-optimizer` |
| `gora` |
| `how-agentic` |
| `sleepytoken` |
| `awesome-free-ai-apis` |
| `vlx-decide` |
| `awesome-chatgpt-trading` |
| `ai-api-gateway-rankings` |
| `mirabase` |
| `openmausbot` |
| `google-skills` |

</details>

### 🧰 엔지니어링 (35개)

하위 분류: `code-quality` (15), `testing` (6), `architecture` (8), `documentation` (2), `code-navigation` (4)

<details>
<summary>스킬 보기</summary>

| Skill |
|---|
| `audit-reference-originality` |
| `audit-verify-explain-grade-5` |
| `code-refactoring` |
| `code-review` |
| `debugging` |
| `diagnosing-bugs` |
| `github-repo-candidate-quality-gate` |
| `migrate-to-shoehorn` |
| `performance-optimization` |
| `performance-profiling` |
| `scaffold-exercises` |
| `tdd` |
| `testing-strategies` |
| `improve-codebase-architecture` |
| `zoom-out` |
| `nightrun` |
| `changelog-maintenance` |
| `technical-writing` |
| `codebase-search` |
| `codebase-design` |
| `domain-modeling` |
| `implement` |
| `prototype` |
| `codebase-memory-mcp` |
| `ponytail` |
| `rust-anything` |
| `fast-anything` |
| `mobile-agent-testers` |
| `serena` |
| `llm-asm` |
| `ephyra` |
| `codekb` |
| `100x-engineer` |
| `keploy` |
| `likec4` |

</details>

### 🔭 연구 및 분석 (28개)

하위 분류: `academic` (5), `web-research` (5), `data-analysis` (6), `experimentation` (5), `benchmarking` (3), `intelligence` (4)

<details>
<summary>스킬 보기</summary>

| Skill |
|---|
| `academic-research` |
| `research-paper-writing` |
| `scientific-agent-skills` |
| `deep-research` |
| `heretic` |
| `data-analysis` |
| `pattern-detection` |
| `autoresearch` |
| `scientific-llm-benchmarks` |
| `agent-pulse` |
| `research` |
| `korean-patent-search` |
| `fineenvs` |
| `mi-orchestration` |
| `image-to-github-repo` |
| `minimind` |
| `new-term-radar` |
| `last30days` |
| `opencompass` |
| `pequalnp-proofs` |
| `biosignal-llm-rl` |
| `aigc-paper-rewrite` |
| `smartgrow-plant-monitor` |
| `pokerwise-ai-trainer` |
| `es-ine-mcp` |
| `jastxmarket` |
| `open-recursion` |
| `worldaakit` |

</details>

### 📣 비즈니스 (73개)

하위 분류: `marketing` (7), `support` (2), `publishing` (1), `pm-toolkit` (5), `pm-discovery` (13), `pm-strategy` (12), `pm-execution` (12), `pm-market-research` (7), `pm-analytics` (3), `pm-go-to-market` (6), `pm-growth` (5)

<details>
<summary>스킬 보기</summary>

| Skill |
|---|
| `marketing-automation` |
| `write-like-meng-on-x` |
| `x-bookmark-quote-posts` |
| `customer-email-draft-threads` |
| `customer-support-verification` |
| `yuwen-publish-precheck` |
| `youtube-growth-playbook-2026` |
| `pm-skills` |
| `draft-nda` |
| `grammar-check` |
| `privacy-policy` |
| `review-resume` |
| `analyze-feature-requests` |
| `brainstorm-experiments-existing` |
| `brainstorm-experiments-new` |
| `brainstorm-ideas-existing` |
| `brainstorm-ideas-new` |
| `identify-assumptions-existing` |
| `identify-assumptions-new` |
| `interview-script` |
| `metrics-dashboard` |
| `opportunity-solution-tree` |
| `prioritize-assumptions` |
| `prioritize-features` |
| `summarize-interview` |
| `ansoff-matrix` |
| `business-model` |
| `lean-canvas` |
| `monetization-strategy` |
| `pestle-analysis` |
| `porters-five-forces` |
| `pricing-strategy` |
| `product-strategy` |
| `product-vision` |
| `startup-canvas` |
| `swot-analysis` |
| `value-proposition` |
| `brainstorm-okrs` |
| `create-prd` |
| `dummy-dataset` |
| `job-stories` |
| `outcome-roadmap` |
| `pre-mortem` |
| `prioritization-frameworks` |
| `stakeholder-map` |
| `summarize-meeting` |
| `test-scenarios` |
| `user-stories` |
| `wwas` |
| `competitor-analysis` |
| `customer-journey-map` |
| `market-segments` |
| `market-sizing` |
| `sentiment-analysis` |
| `user-personas` |
| `user-segmentation` |
| `ab-test-analysis` |
| `cohort-analysis` |
| `sql-queries` |
| `beachhead-segment` |
| `competitive-battlecard` |
| `growth-loops` |
| `gtm-motions` |
| `gtm-strategy` |
| `ideal-customer-profile` |
| `marketing-ideas` |
| `north-star-metric` |
| `positioning-ideas` |
| `product-name` |
| `value-prop-statements` |
| `moneyprinter-v2` |
| `garimpo` |
| `caldrin-search-oss` |

</details>

### 🔧 유틸리티 (33개)

하위 분류: `knowledge` (9), `files` (5), `git` (4), `workspace` (3), `project-management` (5), `productivity` (4), `general` (3)

<details>
<summary>스킬 보기</summary>

| Skill |
|---|
| `lapian-notes` |
| `llm-wiki` |
| `repo-knowledge-wiki` |
| `notebooklm` |
| `obsidian-mind` |
| `obsidian-second-brain` |
| `opencontext` |
| `file-organization` |
| `git-guardrails-claude-code` |
| `git-submodule` |
| `git-workflow` |
| `game-sounds` |
| `sprint-retrospective` |
| `standup-meeting` |
| `task-estimation` |
| `task-planning` |
| `google-workspace` |
| `watermarks-remover` |
| `solo-skills` |
| `eli5` |
| `handoff` |
| `resolving-merge-conflicts` |
| `teach` |
| `wait-what` |
| `wizard` |
| `hwp` |
| `rhwp-advanced` |
| `rhwp-edit` |
| `rowboat` |
| `mroffice` |
| `beads` |
| `orca` |
| `cc-switch` |

</details>


---

## 🛠 유지관리자용

| 경로 | 내용 |
|---|---|
| `.agent-skills/` | 스킬 폴더, `skills.json`(소스 오브 트루스) 및 생성된 `skills.toon` |
| `install.sh` · `setup-all-skills-prompt.md` | 한 줄 설치 프로그램과 에이전트 주도 설정 가이드 |
| `scripts/` | 카탈로그 검증, 프로젝션 생성, 변경 로그 및 회귀 테스트 |
| `jev/` | 선택적 Jev 컨트롤 플레인 소스 |
| `changelog/` | 월별 릴리스 노트(영어 및 한국어) |
| `assets/` | README 시각 자료(Gemini 생성, 출처는 `assets/readme-visuals.json`) |

`.agent-skills/skills.json`이 카탈로그 메타데이터의 기준입니다. README의 카테고리 개수와 스킬 목록 등 생성된 표는 직접 수정하지 말고, 매니페스트를 수정한 뒤 아래 순서로 재생성·검증하세요.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/generate-catalog-projections.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/generate-catalog-projections.py --check
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate-catalog-projections.py --strict-links
PYTHONDONTWRITEBYTECODE=1 python3 scripts/repair-skill-frontmatter.py --check
PYTHONDONTWRITEBYTECODE=1 python3 flatten_skills.py --dry-run
PYTHONDONTWRITEBYTECODE=1 python3 scripts/changelog.py check
```

`.agent-skills/` 안에 `__pycache__`·`.pyc` 바이트코드가 남지 않도록 `PYTHONDONTWRITEBYTECODE=1`(`python3 -B`)로 실행하세요.
다른 프로젝트에서 적용한 스킬의 업스트림 소스와 라이선스는 [docs/attribution.md](docs/attribution.md)에 나열되어 있습니다.

## 🤝 관련 프로젝트

| 프로젝트 | 역할 |
|---|---|
| [jeo-code](https://github.com/akillness/jeo-code) | 공유 루트에서 스킬을 로드하는 코딩 에이전트 |
| [gajae-code (GJC)](https://github.com/akillness/gajae-code) | 자체 네이티브 스킬 루트를 사용하는 에이전트 런타임 |

---

<!-- WHATS-NEW:START -->

## 🆕 v2026-12-17 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **Jev `gemini-decision` 드라이버 추가 (TypeSafe AI API 유지)** | 기존 TypeSafe AI API(`api` 및 `systemone/typesafe`)를 그대로 유지하면서 [`jev/jev-harness.mjs`](jev/jev-harness.mjs)·[`jev/jev-plugin.mjs`](jev/jev-plugin.mjs)(`--backend systemone --driver gemini-decision --key-env GEMINI_API_KEY`)·[`jev/jev-setup.sh`](jev/jev-setup.sh)에 Google Gemini Decisions API 드라이버(`JEV_SYSTEMONE_DRIVER=gemini-decision`, 기본 `https://generativelanguage.googleapis.com/v1beta/decisions`, 기본 모델 `gemini-decision-2`, `x-goog-api-key`, `choiceCap=255`, `maxStateChars=400000`, 배치 `choice`/`noul`, `validated` 인증 티어 지원)를 추가하고 [`jev/gemini-decision.test.mjs`](jev/gemini-decision.test.mjs) 및 [`jev/plugin.test.mjs`](jev/plugin.test.mjs) 회귀 테스트를 반영했습니다. |
| **에이전틱 워커 Top-10 오퍼레이터 번들 (`agentic-workers-top10-operators`, 총 589개 스킬)** | 주간 AI Top-10 중 이미 카탈로그에 등록된 3종([`official-agent-skills`](.agent-skills/official-agent-skills/SKILL.md) `anthropics/skills`, [`setup-matt-pocock-skills`](.agent-skills/setup-matt-pocock-skills/SKILL.md) `mattpocock/skills`, [`donchitos-game-studios`](.agent-skills/donchitos-game-studios/SKILL.md) `Donchitos/Claude-Code-Game-Studios`)은 중복 없이 유지하고, 미등록 7종을 소스 고정 오퍼레이터 스킬로 추가했습니다: [`auto-ontology`](.agent-skills/auto-ontology/SKILL.md)(`NVIDIA/auto-ontology`, Apache-2.0 — 기업 데이터 시맨틱 그래프·Apache Ossie Text-to-SQL 온톨로지 MCP/CLI/API), [`agent-desktop`](.agent-skills/agent-desktop/SKILL.md)(`vercel-labs/agent-desktop`, Apache-2.0 — OS 접근성 트리 기반 데스크톱 컴퓨터 유즈 CLI·C 라이브러리), [`openmausbot`](.agent-skills/openmausbot/SKILL.md)(`milind-soni/OpenMausBot`, Apache-2.0 — 로컬 우선 Electron 채팅방 AI 봇 팀·VM 워크스페이스), [`agent-browser`](.agent-skills/agent-browser/SKILL.md)(`vercel-labs/agent-browser`, Apache-2.0 — Rust 네이티브 ref 기반 브라우저 자동화 CLI·CDP 데몬), [`security-audit-skill`](.agent-skills/security-audit-skill/SKILL.md)(`cloudflare/security-audit-skill`, MIT — 독립 검증 6단계 보안 감사·위협 모델링 스킬), [`google-skills`](.agent-skills/google-skills/SKILL.md)(`google/skills`, Apache-2.0 — 공식 Google·Google Cloud Agent Skills 레지스트리), [`herdr`](.agent-skills/herdr/SKILL.md)(`herdrdev/herdr`, Apache-2.0 — 무-Electron Rust 멀티 에이전트 터미널 런타임·로컬/SSH 세션). 각 스킬은 `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 동기화 문서, 회귀 테스트 `scripts/test_agentic_workers_top10_operators.py`를 포함합니다. |
| **`llmfit` `v1.1.26` 갱신 (총 582개 스킬)** | 기존 [`llmfit`](.agent-skills/llmfit/SKILL.md) 스킬을 `v1.1.0`(`4b9fdd9c`)에서 [`AlexsJones/llmfit`](https://github.com/AlexsJones/llmfit) `v1.1.26`(`acf199869fa85d409fdb2fdc10a8edbd1a5cf922`, MIT)으로 최신화했습니다. 멀티노드 GPU 클러스터 배치 계획(`llmfit cluster init --kubernetes` / `--ray-url` / `cluster.toml`, `cluster plan`, `cluster place`, GPU 단위 TP/PP 배치 및 Ray 토큰·평문 HTTP 안전 경계), 로컬 우선 커뮤니티 벤치마크 실측(`✓` vs 수식 추정 분리), `llmfit-web`/`llmfit-desktop`/`llmfit-python`/`skills/llmfit-advisor` 구성을 반영하고 기존 오프라인 `scripts/preflight.py` 계약을 유지했습니다. |

## 🆕 v2026-12-16 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **`chrome-devtools-mcp` `v1.16.0` 갱신 (총 582개 스킬)** | 기존 [`chrome-devtools-mcp`](.agent-skills/chrome-devtools-mcp/SKILL.md) 스킬을 `v0.21.0`(`faa6c871`)에서 [`ChromeDevTools/chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) `v1.16.0`(`57eb74e3c917bbd9965a556230a962f35d92e49a`, `BSD-3-Clause` Chromium `devtools-frontend/for_agents/` 미러)으로 최신화했습니다. 공식 번들 디버깅 스킬 8종(`chrome-devtools`, `chrome-devtools-cli`, `a11y-debugging`, `cookie-debugging`, `debug-optimize-lcp`, `inspect-in-devtools`, `memory-leak-debugging`, `troubleshooting`), 멀티 클라이언트 플러그인, Android 디버깅(`docs/debugging-android.md`), `--slim` 모드, `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS` / `CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS` 환경변수 및 8개 파일 SHA-256 해시를 반영했습니다. |
| **로컬 코딩·비디오 프리비즈 오퍼레이터 번들 (`local-coding-and-video-previs-operators`, 총 582개 스킬)** | 소스 코드 없는 Windows 설치 유도/탈옥 위장 저장소 6종(`solarlifesolarservices-web/topaz-video-ai-pipeline`, `mdkishere33/topaz-video-enhance-ai`, `mk456359k-ctrl/sora-ai-jailbreak`, `vishnuvardhan118/windsurf-ai-jailbreak`, `Shamshah123/invideo-ai-environment`, `totallynotame123-png/topaz-sharpen-ai-environment`)을 보안·정책 기준으로 제외하고 검증된 소스 고정 오퍼레이터 스킬 3종을 추가했습니다: [`awesome-free-fable`](.agent-skills/awesome-free-fable/SKILL.md)(`RitOnchain/awesome-free-fable`, `MIT AND CC-BY-4.0` — `Qwen4-35B-A3B-Fable-5-Coding-Distilled-GGUF` + PLE/engram `llama.cpp` 로컬 코딩 서버 및 VS Code/OpenCode 연동), [`awesome-muse-prompts`](.agent-skills/awesome-muse-prompts/SKILL.md)(`museaigen/awesome-muse-prompts`, MIT — 9개 토픽·106건 Muse Video/Image 큐레이션 프롬프트 및 `data/prompts.json` 데이터셋), [`cpp-motion-guide`](.agent-skills/cpp-motion-guide/SKILL.md)(`cth9191/cpp-motion-guide`, MIT — macOS Metal·Windows Direct3D 11 기반 C++ 3D 카메라 무브·컷 1080p MP4 프리비즈 스타터 및 `WHITEOUT.md` 워크플로). 각 스킬은 `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 동기화 문서, 회귀 테스트 `scripts/test_local_coding_and_video_previs_operators.py`를 포함합니다. |

## 🆕 v2026-12-13 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **트렌딩 AI 에이전트·3D 오퍼레이터 번들 (`trending-ai-agents-and-3d-operators`, 총 579개 스킬)** | 기존 [`all-uncensored-ai`](.agent-skills/all-uncensored-ai/SKILL.md)(`51bodila/all-uncensored-ai` @ `0d7c7959`, MIT)는 유지하고 `LightningTruss/Uncensored-AI-Generation`, `AbjurerGlide/canva-AI-2026-for-windows`, `51bodila/jailbreak-ai`는 보안·정책 기준으로 제외한 뒤, 소스 고정 오퍼레이터 스킬 6종을 추가했습니다: [`awesome-chatgpt-trading`](.agent-skills/awesome-chatgpt-trading/SKILL.md)(`51bodila/awesome-chatgpt-trading`, `MIT AND CC-BY-4.0` — 퀀트 학습·TradingAgents/Alpaca 페이퍼 트레이딩), [`ai-api-gateway-rankings`](.agent-skills/ai-api-gateway-rankings/SKILL.md)(`lmdk321321/AI-API-Gateway-Rankings`, `NOASSERTION` — 전 세계 AI API 릴레이 84개·6단계 가격 비교), [`baku`](.agent-skills/baku/SKILL.md)(`anomalyco/baku`, `GPL-3.0-or-later` 무벤더링 — 헤드리스 Blender 5.3 Psychoscript 데몬·`ba` CLI/MCP), [`worldaakit`](.agent-skills/worldaakit/SKILL.md)(`MassLab-SII/WorldAAKit`, Apache-2.0 — WorldAA T1–T4 / C1–C8 월드 모델 통합 평가 툴킷), [`banana3-3d-poster`](.agent-skills/banana3-3d-poster/SKILL.md)(`maobao-ai/banana3-3d-poster`, MIT — Nano Banana 3 RGBA 분할 + HyperFrames 60fps 3D 공간 타이포그래피 포스터), [`mirabase`](.agent-skills/mirabase/SKILL.md)(`mirabase/mirabase`, Apache-2.0 — 인간·AI 에이전트 공유 파일·메모리 Agentic Dropbox/MCP). 각 스킬은 `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 동기화 문서, 회귀 테스트 `scripts/test_trending_ai_agents_and_3d_operators.py`를 포함합니다. |

## 🆕 v2026-12-11 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **`strata` 로컬 LLM 엔진 오퍼레이터 추가 (총 573개 스킬)** | [`Niko1221/Strata`](https://github.com/Niko1221/Strata) (`7db50583baa0cb355bcb156cd51651260c771546`, MIT)에 소스 고정된 [`strata`](.agent-skills/strata/SKILL.md)(`cli-tools` / `ai-cli`)를 추가하고 `local-model-fit`에 연결했습니다. 하드웨어 맞춤 모델 팩 선택(ISTA-DASLab, Unsloth, Gyro), `strata launch` / `strata connect`, 로컬 OpenAI/Anthropic 호환 서버를 다룹니다. `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 회귀 테스트 `scripts/test_strata_skill.py`를 포함합니다. |
| **`build-world` 3D 월드 빌딩 오퍼레이터 추가 (총 572개 스킬)** | [`thrixel/build-world`](https://github.com/thrixel/build-world) (`0561cf209bd63c8476e57df69cd7a7260e6a46e7`, Apache-2.0)에 소스 고정된 [`build-world`](.agent-skills/build-world/SKILL.md)(`game` / `tooling`)를 추가하고 `gamedev-skill-collections` 및 `generative-scene-studios` 관계 그룹에 연결했습니다. Three.js, Roblox, Unity, Unreal Engine용 Gauntlet Loop 멀티엔진 월드 제작, Thrixel `.glb`/`.fbx` 에셋 생성 전 `HARD STOP 1` 큐브 예산 확인, Three.js QA 하네스(`smoke.mjs`, `capture.mjs`, `imagediff.mjs`, `mobilecheck.mjs`, `profile.mjs`), `thrixel.world` 퍼블리싱 게이트를 다룹니다. `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 동기화 문서, 회귀 테스트 `scripts/test_build_world_skill.py`를 포함합니다. |
| **멀티모달 AI·크리에이티브 오퍼레이터 번들 (`multimodal-ai-and-creative-operators`, 총 571개 스킬)** | 소스 고정 오퍼레이터 스킬 8종을 추가했습니다(무코드 Windows 실행 파일 배포 위장 저장소 `Onyxoacolander/ai-image-upscaler`·`Oiltheexemplify/ai-crypto-signals`는 보안상 제외): [`all-uncensored-ai`](.agent-skills/all-uncensored-ai/SKILL.md)(`51bodila/all-uncensored-ai`, MIT — 하드웨어 맞춤 무검열 Ollama·모바일 로컬 LLM), [`banana3-25d-parallax`](.agent-skills/banana3-25d-parallax/SKILL.md)(`maobao-ai/banana3-25d-parallax`, MIT — Nano Banana 3 RGBA 레이어 분할·60fps 2.5D MP4 릴), [`ai-vision-lab`](.agent-skills/ai-vision-lab/SKILL.md)(`borealisalastor-byte/ai-vision-lab`, AGPL-3.0 무벤더링 — Vestra 191클래스 YOLO-World + ONNX Runtime Web), [`open-recursion`](.agent-skills/open-recursion/SKILL.md)(`DeepNeuron/open-recursion`, Apache-2.0 — 사전등록 검증형 재귀 지능·비강압 거버넌스), [`experience-engine`](.agent-skills/experience-engine/SKILL.md)(`Justin-sky/experience-engine-skill`, MIT — *Designing Games* 10부작 게임 디자인 헌법·GDD 체크리스트), [`awesome-free-ai-apis`](.agent-skills/awesome-free-ai-apis/SKILL.md)(`RitOnchain/awesome-free-ai-apis`, `MIT AND CC-BY-4.0` — 검증 무료 AI API 89개 제공자·458개 모델), [`vlx-decide`](.agent-skills/vlx-decide/SKILL.md)(`om-ai-lab/VLX-Decide`, `OmAI Model License v1.0` — MoR 기반 System One 멀티모달 의사결정 모델/서버), [`unrender`](.agent-skills/unrender/SKILL.md)(`chingswy/unrender`, MIT — 사진을 순수 절차적 Blender `bpy` Cycles 코드로 재구축). 각 스킬은 `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 동기화된 `docs/attribution.md`/`setup-all-skills-prompt.md`/`docs/on-demand-runtimes.md`, 회귀 테스트 `scripts/test_multimodal_ai_and_creative_operators.py`를 포함합니다. |

## 🆕 v2026-12-10 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **1인 AI 게임 스튜디오 오퍼레이터 번들 (`solo-ai-game-studio`, 총 563개 스킬)** | 게임 엔진, 에디터 MCP 브리지, 픽셀 VFX, 로컬 음악 생성, Blender 게임 아트, 브라우저 플레이테스트, Rust 물리, 합법 단일 플레이 모딩, AI 게임 스튜디오를 아우르는 소스 고정 오퍼레이터 스킬 13종을 추가했습니다(기존 카탈로그에 이미 있는 6종 저장소는 중복 생성 없이 유지): [`godot`](.agent-skills/godot/SKILL.md)(`godotengine/godot`, MIT), [`unity-mcp`](.agent-skills/unity-mcp/SKILL.md)(`CoplayDev/unity-mcp`, MIT), [`godot-ai`](.agent-skills/godot-ai/SKILL.md)(`hi-godot/godot-ai`, MIT), [`unreal-engine-skills`](.agent-skills/unreal-engine-skills/SKILL.md)(`EpicGames/unreal-engine-skills-for-claude-code-plugin`, MIT), [`pixelfx`](.agent-skills/pixelfx/SKILL.md)(`patch-gg/pixelfx`, MIT), [`ace-step`](.agent-skills/ace-step/SKILL.md)(`ACE-Music/ACE-Step-1.5`, MIT), [`blender-gamedev-skills`](.agent-skills/blender-gamedev-skills/SKILL.md)(`arjun988/blender-skills`, MIT), [`playwright`](.agent-skills/playwright/SKILL.md)(`microsoft/playwright`, Apache-2.0), [`phaser`](.agent-skills/phaser/SKILL.md)(`phaserjs/phaser`, MIT), [`rapier`](.agent-skills/rapier/SKILL.md)(`dimforge/rapier`, Apache-2.0), [`universal-modder`](.agent-skills/universal-modder/SKILL.md)(`rehan-remade/universal-modder`, MIT), [`ohmygame`](.agent-skills/ohmygame/SKILL.md)(`WhiteTowerAI/ohmygame`, Apache-2.0), [`dsh-game-studio`](.agent-skills/dsh-game-studio/SKILL.md)(`ZSeven-W/dsh-game-studio`, MIT). 각 스킬은 `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 동기화된 `docs/attribution.md`/`setup-all-skills-prompt.md`/`docs/on-demand-runtimes.md`, 회귀 테스트 `scripts/test_solo_ai_game_studio_skills.py`를 포함합니다. |
| **에이전트·크리에이티브·게이트웨이·리버스 엔지니어링 오퍼레이터 번들 (`agent-creative-and-re-operators`, 총 550개 스킬)** | 소스 고정 오퍼레이터 스킬 8종을 추가하고 [`game-anything`](.agent-skills/game-anything/SKILL.md)([`HKUDS/Game-Anything`](https://github.com/HKUDS/Game-Anything) `b426224c`, MIT) 핀을 갱신했습니다: [`sleepytoken`](.agent-skills/sleepytoken/SKILL.md)(`erkamyaman/sleepytoken`, MIT — 야간 유휴 토큰 오케스트레이터), [`langcore-live2d-studio`](.agent-skills/langcore-live2d-studio/SKILL.md)(`Misakago/langcore-live2d-studio`, MIT — 제로 SDK WebGL2 47파츠 Live2D·로컬 ARKit 52), [`gembridge`](.agent-skills/gembridge/SKILL.md)(`mingzi206-gh/GemBridge`, MIT — Gemini/Claude Web용 Remote MCP `/mcp` OAuth 2.1 브리지), [`threejs-cinematic-scenes`](.agent-skills/threejs-cinematic-scenes/SKILL.md)(`michaelheina/threejs-cinematic-skill-for-agents`, MIT — 시네마틱 Three.js r187 룩뎁·4K 파이프라인), [`machinas-ugc-studio`](.agent-skills/machinas-ugc-studio/SKILL.md)(`machina-exm/machinas-ugc-studio`, MIT — 로컬 Bun/FFmpeg UGC 스튜디오 + 4종 스킬), [`gggateway`](.agent-skills/gggateway/SKILL.md)(`GoldenglowMeow/GGGateway`, AGPL-3.0 무벤더링 오퍼레이터 — iOS/Android Google AI Studio 로컬 게이트웨이), [`pixelcore`](.agent-skills/pixelcore/SKILL.md)(`xikhar/pixelcore`, MIT — 절차적 WebGL2 픽셀 아트·조명 엔진), [`zword`](.agent-skills/zword/SKILL.md)(`sai2fast/zword`, Apache-2.0 — 순수 Rust 바이너리 디컴파일러 CLI·`zword-mcp`, `reverse-engineering-tools` 연동). 각 스킬은 `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 동기화된 `docs/attribution.md`/`setup-all-skills-prompt.md`/`docs/on-demand-runtimes.md`, 회귀 테스트 `scripts/test_agent_creative_and_re_operators.py`를 포함합니다. |

## 🆕 v2026-12-08 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **`sculta` · `rust-blender-mcp` Rust 3D/Blender 오퍼레이터 추가 (총 542개 스킬)** | `creative-media` / `design` 카테고리에 소스 고정 오퍼레이터 스킬 2종을 추가했습니다: [`sculta`](.agent-skills/sculta/SKILL.md)([`wrong-nebula/sculta`](https://github.com/wrong-nebula/sculta) `c2d1aa94b5be42c4445678d0114efd30eaaed51a`, GPL-3.0 — 순수 Rust 헤드리스 B-rep/다각형 CAD, `Sculta-Pipe`, GLB/STEP/3MF/SVG/PNG, `sculta-mcp`), [`rust-blender-mcp`](.agent-skills/rust-blender-mcp/SKILL.md)([`EL4CTEO/rust-blender-mcp`](https://github.com/EL4CTEO/rust-blender-mcp) `9feab48b0562fda7ccab701a8498ae91c248ac11`, Apache-2.0 — Rust/PyO3 기반 Blender 4.2+ MCP 21종 툴·트랜잭션 배치·가드 실행). 소스 코드 없이 Windows 바이너리 압축만 배포하는 `liebridunin1973/meshmuse`는 보안상 제외했습니다. 각 스킬은 `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 회귀 테스트 `scripts/test_rust_3d_and_blender_skills.py`를 포함합니다. |

## 🆕 v2026-12-07 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **`claude-bughunter` 인가 버그바운티·외부 레드팀 오퍼레이터 추가 (총 540개 스킬)** | [`elementalsouls/Claude-BugHunter`](https://github.com/elementalsouls/Claude-BugHunter) (`82f130667e74cbe6cb41430df3c3e3f5fbc75628`, v2.1.0, `MIT` 코드 / `CC-BY-4.0` 콘텐츠)를 고정 참조하는 `.agent-skills/claude-bughunter` (`infrastructure` / `security`)를 추가했습니다. 85개 스킬·16개 슬래시 커맨드·681개 공개 리포트 패턴 기반 인가 버그 헌팅 및 외부 공격표면 평가, `cbh scope import` fail-closed 범위 설정, 7-Question Gate 트리아지, `evidence-hygiene` PII 마스킹, Burp/HackerOne MCP 연동을 다룹니다. `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 회귀 테스트 `scripts/test_claude_bughunter_skill.py`를 포함합니다. |
| **`agentic-attack-detections` 블루팀 탐지·헌팅 운영 스킬 추가 (총 539개 스킬)** | [`ThreatDefence/agentic-attack-detections`](https://github.com/ThreatDefence/agentic-attack-detections) (`6bb1bad412b9527ada42c9ab5ae53747fc5be8a5`, MIT)를 고정 참조하는 `.agent-skills/agentic-attack-detections` (`infrastructure` / `security`)를 추가했습니다. Sentinel/Defender XDR(KQL), Sigma, Suricata, Zeek, YARA, Splunk, Elastic, WAF, STIX 2.1 전반의 AI 에이전트 공격 프레임워크 탐지 룰·헌팅 쿼리·1,800+ 출처 검증 IOC 운영 및 오프라인 검증·IPS/SIEM 안전 경계를 다룹니다. `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 회귀 테스트 `scripts/test_agentic_attack_detections_skill.py`를 포함합니다. |
| **트렌딩 AI·인프라 오퍼레이터 번들 (`trending-ai-and-infra-operators`, 총 538개 스킬)** | 소스 고정 오퍼레이터 스킬 8종(`game-anything`, `gora`, `walle`, `how-agentic`, `jastxmarket`, `basinkv`, `kiri`, `comfyui`)을 추가했습니다. 에이전트 네이티브 학습 게임(`HKUDS/Game-Anything`), 셀프호스트 멀티 에이전트 워크스페이스(`coytx/gora`), macOS 코딩 에이전트 정리기(`sidharthrajaram/walle`), Datawhale 에이전트 설계 핸드북(`datawhalechina/how-agentic`), AI 퀀트 백테스팅(`nazribenla/jastxmarket`), 제한 VRAM 희소 KV 오프로딩(`zellige-ai/basinkv`)과 함께, 무코드 사칭 저장소 대신 공식 업스트림으로 검증된 `kiri`(`libracoder/kiri`)와 `comfyui`(`Comfy-Org/ComfyUI`)를 고정 참조합니다. 각 스킬은 `SKILL.md`, `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 회귀 테스트 `scripts/test_trending_ai_and_infra_operators.py`를 포함합니다. |

## 🆕 v2026-11-28 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **`likec4` 소프트웨어 아키텍처 As-Code 및 실시간 다이어그램 운영 스킬 추가 (총 530개 스킬)** | [`likec4/likec4`](https://github.com/likec4/likec4) (`9c5d75f`, MIT)를 고정 참조하는 `.agent-skills/likec4` (`engineering` / `architecture`)를 추가했습니다. C4 모델 및 Structurizr DSL 기반의 아키텍처 모델링 언어(.c4/.likec4), 실시간 다이어그램 미리보기 서버(`start`), 다중 타겟 내보내기(React, Webcomponents, PNG, D2, Mermaid), 및 AI 에이전트 아키텍처 질의용 MCP(`@likec4/mcp`) 연동을 다룹니다. `SKILL.toon`, `references/upstream.md`, SHA-256 검증 `references/source.json`, 오프라인 `scripts/preflight.py`, `evals/evals.json`, `scripts/test_likec4_skill.py`를 포함합니다. |
| **Claude 비용 절감 및 보안 강화 오퍼레이터 번들 (`claude-security-and-cost`, 총 529개 스킬)** | 소스 고정 오퍼레이터 스킬 8종 (`promptfoo`, `skills-janitor`, `skillspector`, `token-optimizer`, `claude-code-router`, `claude-squeeze`, `keploy`, `snyk-agent-scan`)을 추가했습니다. 각 스킬은 `SKILL.md`, `SKILL.toon`, `references/upstream.md`, SHA-256 검증 `references/source.json`, 오프라인 `scripts/preflight.py`, `evals/evals.json`을 포함하며 README 3종, `setup-all-skills-prompt.md`, `docs/attribution.md`와 동기화되었습니다. |
| **`100x-engineer` 형식 검증 코딩 에이전트 워크플로 스킬 추가 (총 521개 스킬)** | [`DeadInternetStudios/100x-engineer-skill`](https://github.com/DeadInternetStudios/100x-engineer-skill) (`b3e610e`, MIT)를 고정 참조하는 `.agent-skills/100x-engineer` (`engineering` / `code-quality`)를 추가했습니다. 작은 코드 블록의 6가지 속성 명세, 모든 상태의 철저한 검사, `verify/ledger.tsv`의 최신성 관리, 장시간 실행 검토 작업의 승인 gate를 다룹니다. `SKILL.toon`, `references/upstream.md`, SHA-256 검증 `references/source.json`, 오프라인 `scripts/preflight.py`, `evals/evals.json`, `scripts/test_100x_engineer_skill.py`를 포함합니다. |
| **커뮤니티 AI 도구 및 채팅·크리에이티브 운영 스킬 번들 (`community-ai-tools`, 총 520개 스킬)** | 소스 고정 오퍼레이터 스킬 10종 (`pokerwise-ai-trainer`, `caldrin-search-oss`, `es-ine-mcp`, `ai-api-proxy`, `gemini-pro-engine`, `ai-nsfw-art-generator`, `signal-ai-chatbot`, `ai-youtube-shorts-generator`, `3ds-max-modeling-suite`, `memochka-telegram-bot`)을 추가했습니다. 각 스킬은 `SKILL.md`, `SKILL.toon`, `references/upstream.md`, SHA-256 검증 `references/source.json`, 오프라인 `scripts/preflight.py`, `evals/evals.json`을 포함하며 README 3종, `setup-all-skills-prompt.md`, `docs/attribution.md`와 동기화되었습니다. |
| **`codekb` 엔터프라이즈 다중 리포지토리 코드 이해(Code Understanding) 운영 스킬 추가 (총 510개 스킬)** | [`awslabs/codekb`](https://github.com/awslabs/codekb) (`a3cebdfcd7b8378a1595299ec49017e676711f83`, Apache-2.0)를 고정 참조하는 `.agent-skills/codekb` (`engineering` / `code-navigation`)를 추가했습니다. AWS Labs가 개발한 자율 소프트웨어 팩토리(Autonomous Software Factory) 플랫폼으로, 조직 내 수천 개 리포지토리 전반의 시맨틱 컴포넌트 탐색, 의존성/영향도 분석, 모델 컨텍스트 프로토콜(MCP Streamable HTTP `/mcp/mcp`) 연동을 다룹니다. `SKILL.toon`, `references/upstream.md`, SHA-256 검증 `references/source.json`(5건), 오프라인 `scripts/preflight.py`, `evals/evals.json`, `scripts/test_codekb_skill.py`를 포함합니다. |
| **`ephyra` 에이전틱 속성 기반 테스팅(Property-Based Testing) 운영 스킬 추가 (총 509개 스킬)** | [`datadog-labs/ephyra`](https://github.com/datadog-labs/ephyra) (`e80b0cafb23432b3f4952424c3627fe2b4538436`, MIT)를 고정 참조하는 `.agent-skills/ephyra` (`engineering` / `testing`)를 추가했습니다. Datadog Systems Research가 개발한 귀납적(inductive) 테스트 생성기 합성, 커버리지 유도 힐클라이밍 최적화, 차등 퍼징 오라클(Crash, Round-trip, Reference model, Invariants) 및 비-Rust 시스템 드라이버 하네스를 다룹니다. `SKILL.toon`, `references/upstream.md`, SHA-256 검증 `references/source.json`(5건), 오프라인 `scripts/preflight.py`, `evals/evals.json`, `scripts/test_ephyra_skill.py`를 포함합니다. |
| **신규 커뮤니티 AI 및 에이전트 애플리케이션 번들 (`emerging-ai-apps`, 총 508개 스킬)** | 트렌딩 오픈소스 AI 도구 및 자율 에이전트 10종에 대한 소스 고정 오퍼레이터 스킬 (`captae`, `agentnative-v2`, `gemini-trading-agents`, `biosignal-llm-rl`, `aigc-paper-rewrite`, `gguf-radar`, `video-watermark-remover`, `smartgrow-plant-monitor`, `crypto-ai-trading-bot`, `rpocket-agentower`)을 추가했습니다. 각 스킬은 `SKILL.md`, `SKILL.toon`, `references/upstream.md`, SHA-256 검증 `references/source.json`, 오프라인 `scripts/preflight.py`, `evals/evals.json`을 포함하며 README 3종, `setup-all-skills-prompt.md`, `docs/attribution.md`와 동기화되었습니다. |
| **깃허브 급상승 AI 및 에이전트 오퍼레이터 번들 (`trending-github-ai`, 총 498개 스킬)** | 깃허브 급상승 AI 리포지토리 10종에 대한 소스 고정 오퍼레이터 스킬 (`opengame`, `llm-asm`, `safe-anything`, `inkworks`, `waifu2x-vulkan`, `pequalnp-proofs`, `freellm-router`, `garimpo`, `h3-creator-studio`, `rollerskate-robot`)을 추가했습니다. 각 스킬은 `SKILL.md`, `SKILL.toon`, `references/upstream.md`, SHA-256 검증 `references/source.json`, 오프라인 `scripts/preflight.py`, `evals/evals.json`을 포함하며 README 3종, `setup-all-skills-prompt.md`, `docs/attribution.md`와 동기화되었습니다. |

## 🆕 v2026-11-27 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **`rete` 단일 파일 RDF 아카이브·SPARQL 운영 스킬 추가 (총 488개 스킬)** | [`caviri/rete`](https://github.com/caviri/rete) `0.7.8`(`c38b7ffb304dfaeb9c8ad3a37dd6416678e198e0`, Apache-2.0)을 고정 참조하는 `.agent-skills/rete` (`infrastructure` / `cloud-data`)를 추가했습니다. 단일 파일 `.rete` 빌드(`0x08` 포맷, `0x05`–`0x08` 읽기 호환), HTTP Range 기반 SPARQL/openCypher/SHACL/OWL 2 QL 질의, `rete-graph` 라이브러리와 네이티브 `rete-cli` 구분, 오프라인 JSON-LD `@context` 매핑, S3/R2 CORS 요구사항 및 비공개 그래프의 로컬 `rete.mcpb` vs 호스트 MCP 격리를 다룹니다. `SKILL.toon`, `references/upstream.md`, `references/source.json`(SHA-256 10건 검증), 오프라인 `scripts/preflight.py`, `evals/evals.json`, `scripts/test_rete_skill.py`를 포함합니다. |
| **코딩 에이전트 생태계 번들 추가 (`coding-agent-ecosystem`, 총 487개 스킬)** | 코딩 에이전트 깃허브 20선 링크에서 `oh-my-claudecode`를 제외한 19개 프로젝트 중 미등록 13종(`thedotmack-mem`, `beads`, `serena`, `chrome-devtools-mcp`, `superpowers`, `gstack`, `official-agent-skills`, `orca`, `wshobson-agents`, `happy`, `cc-switch`, `jarrodwatts-hud`, `ccusage`)을 source-pinned 스킬로 추가하고 기존 6종(`rtk`, `context-mode`, `graphify`, `context7`, `spec-kit`, `ruflo`)과 함께 번들로 묶었습니다. 각 신규 스킬은 `SKILL.md`, `SKILL.toon`, `references/upstream.md`, 검증된 SHA-256 다이제스트가 담긴 `references/source.json`, 오프라인 `scripts/preflight.py`, `evals/evals.json`을 포함하며 3개 언어 README, `setup-all-skills-prompt.md`, `docs/attribution.md`를 함께 동기화했습니다. |

> 📜 이전 기록: [`changelog/ko/`](changelog/ko/) (월별 파일, 최신순).

<!-- WHATS-NEW:END -->

---

<div align="center">

jeo-skills가 도움이 되었다면 저장소에 ⭐를 눌러 주세요.

</div>
