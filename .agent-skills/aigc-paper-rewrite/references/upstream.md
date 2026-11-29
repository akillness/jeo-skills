# Upstream Provenance: `vanh83ec-sys/aigc-paper-rewrite`

- **Repository**: <https://github.com/vanh83ec-sys/aigc-paper-rewrite>
- **Pinned Commit**: `017cdc12cbf5c80845fc88c6ebe031691bcf56b7` (`2026-11-24`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/vanh83ec-sys/aigc-paper-rewrite`
- Check out pinned revision: `git checkout 017cdc12cbf5c80845fc88c6ebe031691bcf56b7`
- Required tools: python3

## Key Architecture & Concepts

- **Core Capability**: Operate vanh83ec-sys/aigc-paper-rewrite, an academic paper semantic polishing and AIGC detector score optimization toolkit for research articles. Use when identifying high-perplexity paragraphs, performing semantic restructuring to reduce automated AI detection signatures, and polishing academic prose across Chinese/English academic standards. Do not use for academic fraud or plagiarized text fabrication. Triggers on: aigc paper rewrite, paper rewrite, reduce ai detection, academic polishing, vanh83ec-sys.
- **Environment Prerequisites**: Python 3.10+, NLP tokenizers, academic document parsers. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
