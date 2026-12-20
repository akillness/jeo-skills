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

> `.agent-skills/skills.json`에서 생성 · 600개 스킬 · 카테고리를 펼치면 스킬 목록이 보입니다.

### 🌐 웹 (83개)

하위 분류: `frontend` (16), `backend` (4), `design` (18), `api` (2), `auth` (1), `data` (14), `testing` (6), `accessibility` (1), `performance` (1), `graphics` (13), `capture` (7)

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
| `a7s-builder` |
| `ui-ux-pro-max` |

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

### 🎬 크리에이티브 미디어 (66개)

하위 분류: `image` (14), `video` (26), `motion` (8), `audio` (3), `presentation` (1), `diagram` (3), `design` (9), `capture` (0), `storytelling` (2)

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
| `remotion-best-practices` |
| `manim` |
| `motion-canvas` |

</details>

### ⌨️ CLI 도구 (61개)

하위 분류: `developer-cli` (14), `ai-cli` (26), `media-cli` (1), `automation-cli` (11), `search-cli` (8), `benchmark-cli` (1)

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
| `stardive` |
| `rustyard` |

</details>

### 🤖 AI 및 에이전트 (111개)

하위 분류: `orchestration` (35), `agent-frameworks` (28), `skill-authoring` (7), `evaluation` (10), `memory` (10), `planning-review` (13), `discovery` (6), `prompting` (2)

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
| `anydive` |
| `lowb` |
| `openbot` |

</details>

### 🧰 엔지니어링 (36개)

하위 분류: `code-quality` (16), `testing` (6), `architecture` (8), `documentation` (2), `code-navigation` (4)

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
| `rattle` |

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

## 🆕 v2026-12-20 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **`ui-ux-pro-max` 오퍼레이터 추가 + Karpathy 4원칙 레퍼런스 흡수 (총 600개 스킬)** | [`nextlevelbuilder/ui-ux-pro-max-skill`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)(`8509e35047841af7ea840330e6b583047bdbb724`, `v2.15.0`, CLI `ui-ux-pro-max-cli@2.5.0`, `MIT` 기본 오픈소스 버전·`uupm.cc` 유료 Premium 제외)에 소스 고정된 [`ui-ux-pro-max`](.agent-skills/ui-ux-pro-max/SKILL.md)(`web` / `design`)를 추가해 카탈로그를 599개(`8313de9e9` `openbot`)에서 600개로 확장하고 `web-design` 관계 그룹을 보강했습니다(`impeccable`, `design-system`, `web-design`, `3dviz-pro-max`, `bundles["ui-design-repositories"]` 유지). 8개 파일 SHA-256 해시(`references/source.json`), `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 동기화 문서, 회귀 테스트 `scripts/test_ui_ux_pro_max_and_karpathy.py`를 포함합니다. Karpathy 4원칙은 중복 스킬 없이 원문 비복제 요약으로 `.agent-skills/ponytail/references/karpathy-4-principles.md`([`multica-ai/andrej-karpathy-skills`](https://github.com/multica-ai/andrej-karpathy-skills) @ `2c606141936f1eeef17fa3043a72095b4765b9c2`, `forrestchang/andrej-karpathy-skills` 리다이렉트, `NOASSERTION` — 루트 `LICENSE` 없음·메타데이터 `MIT`)에 흡수하고 `ponytail/SKILL.md`에 1줄 포인터와 `ponytail`/`superpowers`/`agentic-skills` 우선순위 규칙을 추가했습니다. `Understand Anything`은 `graphify`·`codekb`와 중복되어 제외했습니다. |
| **`openbot` 엔터프라이즈 AI 코워커 워크스페이스 오퍼레이터 추가 (총 599개 스킬)** | [`CopilotKit/openbot`](https://github.com/CopilotKit/openbot)(`396ae50995f82e5919a21285ab37a74cd205fdfe`, `v1.3.1`, `MIT` 앱 템플릿·CopilotKit Intelligence 별도 라이선스)에 소스 고정된 [`openbot`](.agent-skills/openbot/SKILL.md)(`ai-agents` / `orchestration`)을 추가하고 `paperclip-agent-orchestration` 관계 그룹을 확장했습니다. 데스크톱/Docker Compose/Kubernetes Helm(`openbot-bundle`·`openbot`) 배포, AG-UI 멀티 프레임워크 하네스·MCP 연동, 기본 관리 에이전트 옵트아웃(`--set openbot.management.enabled=false`), 루프백/샌드박스 격리, 암호화 자격증명, 롤백 불가 PostgreSQL 업그레이드 백업 경계를 다루며 6개 파일 SHA-256 해시(`references/source.json`), `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 동기화 문서, 회귀 테스트 `scripts/test_openbot_skill.py`를 포함합니다. |
| **프로그래매틱 애니메이션·비디오 오퍼레이터 번들 (`programmatic-animation-video-operators`, 총 598개 스킬) + 레퍼런스 10종 보강** | 기존 `affectui`는 유지하고 로컬 비카탈로그 `~/.agents/skills/remotion` 충돌을 피하기 위해 `remotion-best-practices` 이름으로 소스 고정 오퍼레이터 스킬 3종을 추가했습니다: [`remotion-best-practices`](.agent-skills/remotion-best-practices/SKILL.md)(`creative-media` / `video`, [`remotion-dev/skills`](https://github.com/remotion-dev/skills) @ `5aa7ec5dea3e3f8dcb97345393b05a4f43648e1a`, `NOASSERTION` / 이중 Remotion 라이선스), [`manim`](.agent-skills/manim/SKILL.md)(`creative-media` / `motion`, [`ManimCommunity/manim`](https://github.com/ManimCommunity/manim) @ `637c86fd63af247eee6adde55fb9280a8e2ac422`, `MIT`), [`motion-canvas`](.agent-skills/motion-canvas/SKILL.md)(`creative-media` / `motion`, [`motion-canvas/motion-canvas`](https://github.com/motion-canvas/motion-canvas) @ `7b91435c301d530351dcf5ebb91dd139c002e405`, `MIT`). `programmatic-animation-engines` 관계 그룹 신설 및 `video-production` 확장, `motion-primitives`(`motion`, `anime`, `lottie-web`, `TweenJS`, `shifty`, `ola`, `optimize-web-animations` 교차 링크)·`threejs-fundamentals`(`two.js`, `konva`, `lume`, `game-vfx` 교차 링크)·`video-production`(`gifenc`)에 MIT 라이브러리 10종 레퍼런스를 보강하고 `scripts/test_animation_skills_option_a.py`·문서·`SKILL.toon` 프로젝션을 동기화했습니다. |

## 🆕 v2026-12-19 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **`rattle` 검증 언어·AnTT 증명 보조기 오퍼레이터 추가 (총 595개 스킬)** | [`anthropics/rattle`](https://github.com/anthropics/rattle)(`3237c1496bb7566637d2bacf51c67d8c984d4e56`, `Apache-2.0`, 리서치 프리뷰·보안 감사 미수행)에 소스 고정된 [`rattle`](.agent-skills/rattle/SKILL.md)(`engineering` / `code-quality`)을 추가하고 `formal-verification-and-proofs` 관계 그룹(`100x-engineer`, `rattle`)을 신설했습니다. 의존 타입 Rust 유사 시스템 언어(`rattle/`), 데카르트 큐비컬 타입 이론 증명 보조기(`antt/`), 형식 x86-64/Linux 모델(`x86-model/`) 운영 워크플로를 다루며, 업스트림 `skills/rattle/SKILL.md`·`skills/antt/SKILL.md` 포함 9개 파일 SHA-256 해시(`references/source.json`), `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 동기화 문서, 회귀 테스트 `scripts/test_rattle_skill.py`를 포함합니다. |
| **보이스 에이전트·Cloudflare 빌더·Rustyard 오퍼레이터 번들 (`voice-agents-builder-and-rustyard-operators`, 총 594개 스킬)** | 무코드/18+ 성인 제휴 유인 위장 저장소 5종(`stefaniaeth2/uncensored-ai-photo-video-generator`, `arkanapatrick/AI-Waifu-Generator`, `erlansandi76/AI-Futa-Manhwa-Generator`, `anbianpatrick/AI-Manga-Girl-Generator`, `julianpatrick73/Anime-AI-Image-Video-Generator`)을 보안·정책 기준으로 제외하고 검증된 소스 고정 오퍼레이터 스킬 5종을 추가했습니다: [`anydive`](.agent-skills/anydive/SKILL.md)(`jd-opensource/AnyDive`, Apache-2.0 — macOS/Windows/AndroidWorld CUA와 LIBERO/RoboDojo/ROSWorld RUA를 통합한 실시간 인터럽트 가능 음성 에이전트), [`a7s-builder`](.agent-skills/a7s-builder/SKILL.md)(`A7s-AI/a7s-builder`, MIT — `cf` CLI 기반 Cloudflare Workers/D1/R2/Containers 풀스택 AI SaaS 스타터·3개 결제 게이트웨이·Admin/외부 MCP·A7s Analytics), [`lowb`](.agent-skills/lowb/SKILL.md)(`xuliang2024/lowb`, `Lowb.cc Source Available License 1.0` / `NOASSERTION` — 비상업·개인/내부 연구 전용 AI 구독 시세·170+ API 중계소 30일 하트비트 비교 포털 및 구매 CLI), [`stardive`](.agent-skills/stardive/SKILL.md)(`DanielOu1208/stardive`, Apache-2.0 — iOS 27+ 온디바이스 Swift 음성 에이전트·Dynamic Island·3초 위험 액션 카운트다운·`iCTRL` 러너), [`rustyard`](.agent-skills/rustyard/SKILL.md)(`rustyardorg/rustyard`, MIT — 체크섬 검증 오픈소스 Rust 앱 스토어/패키지 매니저·로컬 stdio 및 원격 읽기 전용 MCP·오픈 REST API). 각 스킬은 `<=1536B` 정규 `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, 오프라인 `scripts/preflight.py`, 갱신된 관계 그룹(`computer-use-agents` 확장 및 `ai-api-pricing-and-discovery`·`rust-developer-ecosystem` 신규), 동기화 문서, 회귀 테스트 `scripts/test_voice_agents_builder_and_rustyard_operators.py`를 포함합니다. |

## 🆕 v2026-12-18 업데이트

| 변경 사항 | 상세 내용 |
|--------|---------|
| **jeo 워크플로우 훅 실동작 검증·보강** | 실동작 평가 결과 프롬프트마다 도는 워크플로우가 사실상 비활성이었습니다: 로컬 루프백 백엔드가 꺼지면 Jev 프롬프트 훅이 오프라인 1단계 결과까지 버려 아무것도 출력하지 않았고, OpenSpace 게이트는 실제 한국어/혼합 프롬프트 25개 중 0개(로그 10,134건 중 1.6%)에만 반응했으며, 모든 Claude 설정 홈에 rtk PreToolUse 훅이 없었는데도 `setup-workspace.py --verify`는 통과했습니다. 이제 [`jev/jev-harness.mjs`](jev/jev-harness.mjs)는 local-only 경로에서 오프라인 lexical 후보를 유지(`selection.degraded`, `JEV_DEGRADED_MIN_SCORE`=0.72 이상이면서 프롬프트가 이름을 언급한 최대 2개, 호스팅 폴백 없음)하고 `route-skills --local-only`를 제공하며, [`jev/jev-plugin.mjs`](jev/jev-plugin.mjs)는 이를 advisory로 표기하고 SKILL 본문 주입·캐시를 하지 않습니다. [`route_prompt.py`](.agent-skills/openspace/scripts/route_prompt.py)는 BM25 상위 10위 밖이라도 명시적으로 호출된 스킬(`use X`, `$X`, `X skill`, `X로`, 다단어 이름)을 검사하고, [`scripts/setup-workspace.py`](scripts/setup-workspace.py)는 `~/.claude`·모든 Orca 프로필 홈·`CLAUDE_CONFIG_DIR`에 rtk 훅을 등록(`--global-only` 포함, 스테이징 `--home`은 passwd 홈 기준으로 판단해 상속된 `CLAUDE_CONFIG_DIR`/`ORCA_USER_DATA_PATH`를 따라가지 않음)하며 `rtk init`이 훅 없이 0으로 끝나면 실패 처리하고, `--verify`에 `runtime` 섹션(Claude 홈별 훅, 훅의 실제 route 체인이 쓰는 `local` 백엔드 점검, `--strict`, 선택적 `--probe`)을 추가했습니다. 워크플로우 규칙은 빈 `$JEV_PROFILE` 대신 프로필 해석 순서를 안내하고, [`scripts/setup-host-context.py`](scripts/setup-host-context.py)는 CLAUDE.md `@` import를 따라가며 샌드박스 `--home`에서 상속된 `CLAUDE_CONFIG_DIR`를 무시합니다. [`jev/jev-setup.sh`](jev/jev-setup.sh)는 리소스 가드가 disable한 launchd 에이전트를 재활성화합니다. |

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

> 📜 이전 기록: [`changelog/ko/`](changelog/ko/) (월별 파일, 최신순).

<!-- WHATS-NEW:END -->

---

<div align="center">

jeo-skills가 도움이 되었다면 저장소에 ⭐를 눌러 주세요.

</div>
