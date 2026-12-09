# Deep Dive Templates and Examples

Reference templates and examples for [SKILL.md](../SKILL.md). See [runtime-adapters.md](runtime-adapters.md) for adapter-specific paths and commands.

## Trace Output Template

Save the synthesized trace output to the active adapter's spec directory (`deep-dive-trace-{slug}.md`):
- OMC: `.omc/specs/deep-dive-trace-{slug}.md`
- OMX: `.omx/specs/deep-dive-trace-{slug}.md`
- OMA: `.agents/specs/deep-dive-trace-{slug}.md`

```markdown
# Deep Dive Trace: {slug}

## Observed Result
[What was actually observed / the problem statement]

## Ranked Hypotheses
| Rank | Hypothesis | Confidence | Evidence Strength | Why it leads |
|------|------------|------------|-------------------|--------------|
| 1 | ... | High/Medium/Low | Strong/Moderate/Weak | ... |
| 2 | ... | ... | ... | ... |
| 3 | ... | ... | ... | ... |

## Evidence Summary by Hypothesis
- **Hypothesis 1**: ...
- **Hypothesis 2**: ...
- **Hypothesis 3**: ...

## Evidence Against / Missing Evidence
- **Hypothesis 1**: ...
- **Hypothesis 2**: ...
- **Hypothesis 3**: ...

## Per-Lane Critical Unknowns
- **Lane 1 ({hypothesis_1})**: {critical_unknown_1}
- **Lane 2 ({hypothesis_2})**: {critical_unknown_2}
- **Lane 3 ({hypothesis_3})**: {critical_unknown_3}

## Rebuttal Round
- Best rebuttal to leader: ...
- Why leader held / failed: ...

## Convergence / Separation Notes
- ...

## Most Likely Explanation
[Current best explanation — may be "insufficient evidence" if all lanes are low-confidence]

## Critical Unknown
[Single most important missing fact keeping uncertainty open, synthesized from per-lane unknowns]

## Recommended Discriminating Probe
[Single next probe that would collapse uncertainty fastest]
```

## OMC 3-Stage Pipeline (Recommended Path)

```text
Stage 1: Deep Dive               Stage 2: Ralplan                Stage 3: Autopilot
┌─────────────────────┐    ┌───────────────────────────┐    ┌──────────────────────┐
│ Trace (3 lanes)     │    │ Planner creates plan      │    │ Phase 2: Execution   │
│ Interview (Socratic)│───>│ Architect reviews         │───>│ Phase 3: QA cycling  │
│ 3-point injection   │    │ Critic validates          │    │ Phase 4: Validation  │
│ Spec crystallization│    │ Loop until consensus      │    │ Phase 5: Cleanup     │
│ Gate: ≤<resolvedThresholdPercent> ambiguity│    │ ADR + RALPLAN-DR summary  │    │                      │
└─────────────────────┘    └───────────────────────────┘    └──────────────────────┘
Output: spec.md            Output: consensus-plan.md        Output: working code
```

## Examples

### Good

- **Bug investigation**: User reports an intermittent production failure. Phase 1 proposes code-path, config/runtime, and measurement lanes. Phase 3 finds config/runtime is strongest and extracts one critical unknown from each lane. Phase 4 starts by quoting the trace synthesis, asks those unknowns first, then continues the normal deep-interview loop until the ambiguity gate passes. Phase 5 hands the saved `spec_path` to the active runtime bridge.
- **Feature exploration (low-confidence trace)**: Trace is low-confidence because the user is exploring a broad improvement. Phase 4 does not inject a speculative root cause into `initial_idea`, but still uses the trace synthesis as bounded context and asks all per-lane unknowns first.

### Bad

- **Skipping lane confirmation**:
  ```text
  User: /deep-dive "Fix the login bug"
  [Phase 1] Generated hypotheses.
  [Phase 3] Immediately starts trace without showing hypotheses to user.
  ```
  *Why bad:* Skipped Phase 2. The user might know that the bug is definitely not config-related, wasting a trace lane on the wrong hypothesis.

- **Duplicating deep-interview protocol inline**:
  ```text
  [Phase 4] Defines ambiguity weights: Goal 40%, Constraints 30%, Criteria 30%
  Defines challenge agents: Contrarian at round 4, Simplifier at round 6...
  ```
  *Why bad:* Duplicates deep-interview's behavioral contract. These values should be inherited by referencing `deep-interview` `SKILL.md` Phases 2-4, not copied. Copying causes drift when `deep-interview` updates.
