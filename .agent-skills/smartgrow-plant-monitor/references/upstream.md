# Upstream Provenance: `LucasValimPereira/smartgrow-ai-plant-monitor`

- **Repository**: <https://github.com/LucasValimPereira/smartgrow-ai-plant-monitor>
- **Pinned Commit**: `fb917104cca24a636cddd67d105b5556a56030b8` (`2026-11-28`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/LucasValimPereira/smartgrow-ai-plant-monitor`
- Check out pinned revision: `git checkout fb917104cca24a636cddd67d105b5556a56030b8`
- Required tools: python3

## Key Architecture & Concepts

- **Core Capability**: Operate LucasValimPereira/smartgrow-ai-plant-monitor, an AI-based desktop monitoring and computer vision system for tracking plant growth, leaf health, and environmental conditions. Use when analyzing time-lapse plant photography, detecting chlorosis or wilting symptoms, and logging growth metrics. Do not use for automated pesticide dispensing or industrial greenhouse HVAC control. Triggers on: smartgrow, plant monitor, ai plant health, leaf disease detection, LucasValimPereira.
- **Environment Prerequisites**: Python 3.10+, OpenCV, computer vision desktop sensors. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
