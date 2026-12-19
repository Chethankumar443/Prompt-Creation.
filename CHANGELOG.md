# Changelog — prompt-translator (`Prompt-Creation.`)

## v1.1.0 (2026-12-19)

Upgrades **prompt-translator** into a global, multi-role adaptive skill that remembers your active roles and custom terms, logs every Given -> Modified prompt automatically, and accelerates Tier 1 translations with compiled glossary caching.

### What's New in v1.1.0
- **Dynamic Multi-Role Profile (`.prompt-translator/profile.json`)**: Zero hardcoded user or single role. Automatically tracks and merges any roles you work in (`frontend`, `backend`, `fullstack`, `mobile`, `devops`, `ai-ml`, `product`, or custom roles) and supports `--role auto`.
- **Custom Term Learning (`prompt-translator learn-term`)**: Saves project-specific raw phrase -> industry term mappings into `.prompt-translator/custom-glossary.md` for automatic reuse.
- **Automatic Prompt History Log (`.prompt-translator/prompt-history.md`)**: Append-only log recording timestamp, active role(s), triage tier, **Given Prompt**, **Modified Prompt**, and **Terms Upgraded** (viewable via `prompt-translator history`; git-ignored by default).
- **Tier 1 Compiled Glossary Cache**: Added `mtime_ns`-keyed compiled-regex glossary caching and pre-compiled triage patterns, cutting Tier 1 p50 latency by **22%** (`0.2918 ms` -> `0.2279 ms`).
- **GitHub Packaging**: Added MIT `LICENSE`, GitHub Actions CI (Python 3.11–3.13), and README badges.

### Verified Benchmarks (Windows 11, Python 3.13.17)
- **Unit Tests & Golden Evals (`T1`–`T6`):** 5/5 unit tests PASS, 6/6 golden evals PASS
- **Tier 1 Translation Latency (500 runs):** p50 `0.2279 ms` / p95 `0.4050 ms` / mean `0.2506 ms`
- **Tier 0 Bypass Latency:** `0.0118 ms`
- **Non-Destructive Anchor Idempotency:** `1.8850 ms` (`0` byte loss)

### Install
```bash
npx skills add Chethankumar443/Prompt-Creation.
pip install git+https://github.com/Chethankumar443/Prompt-Creation..git
```

## v1.0.0 (2026-12-19)
- Initial release with 3-tier triage (`Tier 0/1/2`), lazy-loaded domain glossaries (`frontend-motion`, `backend-systems`, `product-growth`, `ai-engineering`), Canonical Output Contract v1.0, and non-destructive role anchor injection.
