# Easing Curves Cheatsheet for Game Feel

Offline reference for motion timing curves used across anticipation, impact, UI pop, and camera settle.

## Source & License Note

- Visual reference: <https://easings.net>
- Inspect each curve interactively on `easings.net` when comparing shapes. Check the upstream repository's MIT/copyright notices if copying site code snippets directly.
- The equations below are standard clean-room mathematical easing functions defined over normalized progress `t ∈ [0, 1]`.

## Offline Formula & Cubic-Bezier Cheatsheet

All functions map `f(0) = 0` and `f(1) = 1`. Overshoot curves (`Back`, `Elastic`) intentionally cross below `0` or above `1` — clamp opacity or alpha properties separately so shaders/UI never receive invalid negative values.

| Gameplay Role | Curve Name | CSS `cubic-bezier(x1, y1, x2, y2)` | Normalized Formula `f(t)` (`t ∈ [0, 1]`) | Notes |
| --- | --- | --- | --- | --- |
| Attack wind-up / charge | `easeInQuad` | `cubic-bezier(0.11, 0, 0.5, 0)` | `t * t` | Gentle acceleration into strike or dash. |
| Attack wind-up / heavy anticipation | `easeInCubic` | `cubic-bezier(0.32, 0, 0.67, 0)` | `t * t * t` | Longer coil before sudden release. |
| Anticipation pullback | `easeInBack` | `cubic-bezier(0.36, 0, 0.66, -0.56)` | `c3 * t^3 - c1 * t^2` (`c1 = 1.70158`, `c3 = c1 + 1`) | Pulls slightly backward before moving forward. |
| Hit impact / recoil snap | `easeOutExpo` | `cubic-bezier(0.16, 1, 0.3, 1)` | `t == 1 ? 1 : 1 - 2^(-10 * t)` | Instant punch at frame 1 with crisp tail; avoid long lingering ends. |
| Hit impact / knockback burst | `easeOutQuint` | `cubic-bezier(0.22, 1, 0.36, 1)` | `1 - (1 - t)^5` | Fast initial displacement without `2^(-10t)` discontinuity at `t = 1`. |
| General crisp settle | `easeOutCubic` | `cubic-bezier(0.33, 1, 0.68, 1)` | `1 - (1 - t)^3` | Reliable baseline for knockback, tooltips, and HUD slides. |
| UI pop / card enter | `easeOutBack` | `cubic-bezier(0.34, 1.56, 0.64, 1)` | `1 + c3 * (t - 1)^3 + c1 * (t - 1)^2` (`c1 = 1.70158`, `c3 = c1 + 1`) | Slight overshoot then snap; good for pickups and badges. |
| Pickup spring / playful emphasis | `easeOutElastic` | *Non-bezier (piecewise damped sine)* | `t == 0 ? 0 : t == 1 ? 1 : 2^(-10 * t) * sin((t * 10 - 0.75) * (2 * pi / 3)) + 1` | Use sparingly; too busy for repeated combat hits. |
| Heavy drop / landing thud | `easeOutBounce` | *Non-bezier (piecewise parabolic)* | `n1 = 7.5625, d1 = 2.75`; piecewise: `t < 1/d1 ? n1*t^2`, `t < 2/d1 ? n1*(t-1.5/d1)^2+0.75`, `t < 2.5/d1 ? n1*(t-2.25/d1)^2+0.9375`, else `n1*(t-2.625/d1)^2+0.984375` | Matches rigid drops on ground/UI slots; verify rest state lands at `1`. |
| Camera settle / pan | `easeInOutCubic` | `cubic-bezier(0.65, 0, 0.35, 1)` | `t < 0.5 ? 4 * t^3 : 1 - (-2 * t + 2)^3 / 2` | Smooth start and arrival for cut/focus transitions. |
| Smooth follow / ambient drift | `easeInOutSine` | `cubic-bezier(0.37, 0, 0.63, 1)` | `-(cos(pi * t) - 1) / 2` | Lowest-jerk symmetric ease; gentle for UI panels and floating idle loops. |
| Decisive camera / menu settle | `easeOutQuart` | `cubic-bezier(0.25, 1, 0.5, 1)` | `1 - (1 - t)^4` | Snappier than cubic without feeling abrupt. |

## Tuning & Reduced-Motion Swap Rules

- Treat an easing change as **one controlled causal variable** in `game-feel-contract.json`; compare baseline vs variant on the same mechanic, frame rate, and device before stacking shake, flash, or hit-stop.
- **Reduced-motion pairing**: Whenever using `easeInBack`, `easeOutBack`, `easeOutElastic`, `easeOutBounce`, or large fast `easeOutExpo` camera/UI jumps, pair them with a reduced-motion alternative:
  - Replace overshoot/spring/bounce with monotonic `easeOutQuad` (`1 - (1 - t)^2`) or a short opacity cross-fade.
  - Keep total event duration, input responsiveness, and authoritative gameplay timing unchanged so reduced motion never alters difficulty or delays control recovery.
- **Clamping & rest state**: Force exact rest values (`pos = target`, `scale = 1`, `alpha = 1`) once `t >= 1` so animations never drift or stall across variable frame deltas.
- **Frame-rate independence**: Drive `t` from elapsed simulation/presentation time divided by duration (clamped to `[0, 1]`), never from naive per-frame `value += (target - value) * k` without `dt` compensation.
