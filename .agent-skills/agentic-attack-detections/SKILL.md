---
name: agentic-attack-detections
description: >
  Operate ThreatDefence/agentic-attack-detections, an MIT-licensed blue-team library of detection rules, hunting queries, and 1,800+ sourced IOCs covering autonomous AI agent attack frameworks (ARTEX, Cairn, PentAGI, HexStrike, CyberStrikeAI, Strix, Hermes Agent, Agent Zero, and 60+ others) across Microsoft Sentinel/Defender XDR (KQL), Sigma, Suricata, Zeek, YARA, Splunk, Elastic, WAF (Cloudflare/AWS/Azure), and STIX 2.1. Use when hunting or detecting AI-driven intrusions, validating rules locally (tools/validate.py, suricata -r), converting Sigma rules (tools/convert.py), or importing disabled SIEM/IDS/TIP feeds with baseline testing. Do not use for offensive pentesting or exploit generation (route to artex or strix). Triggers on: agentic-attack-detections, ThreatDefence, AI agent attack detection, ARTEX detection, Sigma KQL Suricata Zeek YARA, agentic IOCs, STIX 2.1.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream validation tools use Python 3 with pySigma 1.x (<2) and optional Suricata, Zeek, YARA, Docker, and .NET/Kusto tooling.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/ThreatDefence/agentic-attack-detections
  upstream_commit: 6bb1bad412b9527ada42c9ab5ae53747fc5be8a5
  pinned_at: "2026-12-07"
---
# Agentic Attack Detections (`ThreatDefence/agentic-attack-detections`)

Source-pinned blue-team operator guide for `ThreatDefence/agentic-attack-detections` (MIT), providing verified detection-engineering workflows, inline IPS/SIEM safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate ThreatDefence/agentic-attack-detections, an MIT-licensed blue-team library of detection rules, hunting queries, and 1,800+ sourced IOCs covering autonomous AI agent attack frameworks (ARTEX, Cairn, PentAGI, HexStrike, CyberStrikeAI, Strix, Hermes Agent, Agent Zero, and 60+ others) across Microsoft Sentinel/Defender XDR (KQL), Sigma, Suricata, Zeek, YARA, Splunk, Elastic, WAF (Cloudflare/AWS/Azure), and STIX 2.1. Use when hunting or detecting AI-driven intrusions, validating rules locally (tools/validate.py, suricata -r), converting Sigma rules (tools/convert.py), or importing disabled SIEM/IDS/TIP feeds with baseline testing. Do not use for offensive pentesting or exploit generation (route to artex or strix). Triggers on: agentic-attack-detections, ThreatDefence, AI agent attack detection, ARTEX detection, Sigma KQL Suricata Zeek YARA, agentic IOCs, STIX 2.1.
- Boundary: Every rule is experimental until baselined on local telemetry. Import SIEM/Sentinel/Elastic rules **disabled** first; never enable wholesale inline IPS `drop` on `agentic-attack-detections-hunting.rules`, `agentic-attack-detections-addresses.rules`, or `agentic-attack-detections-all.rules`; check indicator `review_by` dates before blocking cloud/hosting IPs (which get reassigned). Gate `pip install`, live SIEM/WAF/IPS deploys, and Docker lab (`lab/lab.sh up`) with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Clone and inspect the pinned upstream repository (`ThreatDefence/agentic-attack-detections`) and optionally test offline Suricata alerting against the synthetic capture: `suricata -r frameworks/artex/tests/artex-sample.pcap -S frameworks/artex/suricata/artex.rules -l out -k none`**
3. **Validate rules and feeds locally before conversion or deployment: install `pip install -r tools/requirements.txt` (preserving `pySigma>=1.0,<2` and `sigma-cli>=3.1,<4`), then run `python3 tools/validate.py`, `python3 -m unittest discover -s tests/feeds`, and `python3 tests/sigma/run_tests.py`**
4. **Select the target platform deployment path and keep rules disabled until baselined:**
   - Microsoft Sentinel / Defender XDR: deploy `deploy/sentinel/agentic-attack-detections.json` (disabled analytics + `AGENTIC_IOCs` watchlist) or run `frameworks/*/sentinel/hunting/` KQL queries in each folder's `hunting-order.md` sequence.
   - Suricata / Zeek / YARA: load `frameworks/*/suricata/` + `behaviors/suricata/`, install Zeek package (`zkg install`) with `server_nets` configured, or scan layers/hosts with `frameworks/*/yara/`.
   - Sigma / Splunk / Elastic / WAF / TIP: convert with `python3 tools/convert.py` (`generated/`), import Elastic NDJSON / Splunk app / WAF rules (`waf/`), or ingest STIX 2.1 (`feeds/stix2.1-bundle.json`).
5. **Baseline alerts on local traffic and check `review_by` dates in `iocs/indicators.csv` before blocking cloud/hosting addresses or enabling `suricata-update` High-confidence drops (`re:msg:"TD [^"]*".*confidence High`)**
6. **Gate package installations (`pip install`), Docker lab startup (`lab/lab.sh up`), and production SIEM/WAF/IPS deployments with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
