---
name: unity-skills
description: "Unity Technologies official agent skills for automated project creation, builds, package management, URP rendering, and editor workflow automation."
license: "Unity Companion License"
metadata:
  source: "https://github.com/Unity-Technologies/skills"
  vendored: "false"
---

# Unity Skills

Clean-room operator guide for [Unity-Technologies/skills](https://github.com/Unity-Technologies/skills). For full source-pinned audit and selective installation guidance on the same upstream repository, prefer [`unity-technologies-skills`](../unity-technologies-skills/SKILL.md).

> **License & vendoring boundary:** Upstream Unity Technologies skills are distributed under the **Unity Companion License** (restricted to Unity-dependent software, incompatible with MIT redistribution). This catalog entry vendors **zero** upstream files.

## When to use

- Automating Unity project setup, builds, UPM packages, URP rendering, XR, or Editor workflows via the official Unity Technologies skill pack.
- Routing Unity tasks toward `unity-technologies-skills`, `unity-cli`, or domain skills without bundling restricted files.

## Workflow

1. Run `python3 -B scripts/preflight.py --json` for offline checks without running Unity or installers.
2. Review [`unity-technologies-skills`](../unity-technologies-skills/SKILL.md) for the pinned upstream inventory and selective install procedure.
3. Obtain official skills directly from `https://github.com/Unity-Technologies/skills` only after confirming Unity Companion License compliance.
4. Require explicit approval before installing Editor modules, executing C#, mutating projects, or using cloud/billing services.

## Guardrails

- Do not vendor Unity Companion License files into MIT-licensed repositories.
- Avoid unpinned pipe-to-shell installers (`curl | bash`, `irm | iex`); verify release checksums or pinned commits first.
