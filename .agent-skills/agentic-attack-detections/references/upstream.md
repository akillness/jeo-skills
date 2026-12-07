# Upstream Provenance: `ThreatDefence/agentic-attack-detections`

- **Repository**: <https://github.com/ThreatDefence/agentic-attack-detections>
- **Pinned Commit**: `6bb1bad412b9527ada42c9ab5ae53747fc5be8a5` (`2026-12-06`)
- **License**: `MIT`
- **Primary Interface**: `workflow`

## Installation & Deployment Channels

- Official repository: `git clone https://github.com/ThreatDefence/agentic-attack-detections`
- Python validation dependencies (`tools/requirements.txt`): `pyyaml>=6`, `sigma-cli>=3.1,<4`, `pySigma>=1.0,<2`, `pySigma-backend-splunk<3`, `pySigma-backend-kusto<2`, `pySigma-backend-elasticsearch<2.2`, `yara-python>=4.5`, `stix2>=3.0`, `scapy>=2.6`, `botocore>=1.34`, `cfn-lint>=1.0`
- Microsoft Sentinel / Defender XDR: `deploy/sentinel/agentic-attack-detections.json` (creates disabled analytics, hunting queries, and `AGENTIC_IOCs` watchlist) and `frameworks/*/sentinel/hunting/*.kql`
- Suricata & Zeek: `frameworks/*/suricata/`, `behaviors/suricata/`, `zkg install https://github.com/ThreatDefence/agentic-attack-detections` (`server_nets` required)
- YARA, Sigma, Splunk, Elastic, WAF & TIP: `frameworks/*/yara/`, `tools/convert.py` -> `generated/`, `deploy/splunk/`, `generated/elastic_ndjson/`, `waf/` (Cloudflare, AWS WAF, Azure WAF), `feeds/stix2.1-bundle.json`, and `feeds/by-framework/`

## Key Architecture & Concepts

- **Framework Folders (`frameworks/`)**: Per-framework source-reviewed detections (KQL hunts, Sentinel analytics, Sigma, Suricata, YARA, Zeek intel/scripts, IOCs) for ARTEX, Cairn, PentAGI, HexStrike, CyberStrikeAI, Strix, Hermes Agent, Agent Zero, RedAmon, Xalgorix, Pentest Swarm AI, and 60+ additional agentic frameworks.
- **Cross-Framework Agentic Behaviors (`behaviors/`) & General Intrusion Rules (`general/`)**: Behavioral detections targeting autonomous AI-agent patterns regardless of framework/model, plus labeled general attacker steps.
- **Sourced IOCs (`iocs/indicators.csv`) & Exposure Tracking (`exposure/`)**: 1,800+ sourced indicators converted into STIX 2.1 and network/SIEM feeds, alongside a dated record of internet-exposed framework consoles (not a blocklist).
- **Local Validation & Generation**: `python3 tools/validate.py`, `python3 -m unittest discover -s tests/feeds`, `python3 tests/sigma/run_tests.py`, `python3 tests/waf/run_tests.py`, `python3 tools/convert.py`, `python3 tools/build_waf.py`, and `python3 tools/build_release.py`.
- **Safety Boundaries**: Keep `pySigma>=1.0,<2` (`pySigma 2.2` / `sigma-cli 4` strip multi-line description breaks); keep imported SIEM rules disabled until baselined; never set `agentic-attack-detections-hunting.rules`, `agentic-attack-detections-addresses.rules`, or `agentic-attack-detections-all.rules` to wholesale `drop`; verify indicator `review_by` dates before blocking cloud/hosting IPs.
