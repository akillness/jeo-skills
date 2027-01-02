---
name: yuwen-publish-precheck
description: "国内自媒体发布前风险自审与保意修复：审口播稿、文章、图文笔记、字幕、封面文字能不能发抖音/小红书/微信视频号，给出具体位置、依据和可直接替换的改稿；被限流/删除/处罚后帮你复盘归因；你的行业敏感词、误报白名单和踩坑案例会沉淀成个人规则库，越用越准。Use when 用户说\"能不能发\"\"审一下稿子\"\"查违禁词/敏感词\"\"会不会限流/被限流了\"\"帮我改成能发的版本\"\"发布前检查\"\"被平台处罚/删除了\"\"帮我盯着这个词\"\"导入违禁词表\"。Not for 海外平台(X/YouTube)内容审核、起号涨粉策略、写稿创作本身。"
license: "CC-BY-NC-4.0"
metadata:
  source: "https://github.com/yuwen-cool/yuwen-publish-precheck"
  vendored: "false"
---

# Yuwen Publish Precheck

Clean-room operator guide for [yuwen-cool/yuwen-publish-precheck](https://github.com/yuwen-cool/yuwen-publish-precheck).

> **License & vendoring boundary:** Upstream `yuwen-publish-precheck` is licensed under **CC BY-NC 4.0** (non-commercial redistribution restriction; incompatible with MIT catalog bundling). This catalog entry vendors **zero** upstream scripts, rule lists, or case files.

## When to use

- 중국 자미디어(Douyin / Xiaohongshu / WeChat Channels) 게시 전 민감어·컴플라이언스 자가 점검 또는 제재 후 복기 워크플로를 안내할 때 사용합니다.
- 해외 플랫폼(X/YouTube) 콘텐츠 심의나 일반 글쓰기에는 사용하지 않습니다.

## Workflow

1. Run `python3 -B scripts/preflight.py --json` for offline environment checks.
2. Fetch `https://github.com/yuwen-cool/yuwen-publish-precheck` directly into a separate non-commercial workspace only if your usage complies with CC BY-NC 4.0.
3. Review rule files and draft revisions locally before publishing; treat automated flags as advisory only.

## Guardrails

- Do not vendor CC BY-NC 4.0 scripts or datasets into MIT-licensed repositories.
- Do not claim legal compliance guarantees or upload private drafts externally without explicit user consent.
