# Raw-to-Pro Prompt Translator (`prompt-translator` v1.1)

[![CI](./assets/badges/ci.svg)](./.github/workflows/ci.yml)
![Python 3.11+](./assets/badges/python.svg)
[![License: MIT](./assets/badges/license.svg)](./LICENSE)
![Zero Dependencies](./assets/badges/deps.svg)
![Evals 6/6 Passing](./assets/badges/evals.svg)
[![Agent Skill](./assets/badges/skill.svg)](./SKILL.md)

Global, role-agnostic AI Agent Skill and zero-dependency Python CLI that automatically translates rough brain-dumps into precise industry terminology—for **any user** and **any role** (`frontend`, `backend`, `fullstack`, `mobile`, `devops`, `ai-ml`, `product`, or custom roles).

## What It Does

1. **Dynamic Multi-Role Memory (`.prompt-translator/profile.json`)**: No fixed user or single role. As you work across roles in a project, it automatically remembers your active role(s) and custom term mappings (`.prompt-translator/custom-glossary.md`).
2. **Automatic Intercept -> Optimize -> Continue Loop**:
   - **Tier 0 (Bypass)**: Trivial edits, typos, or direct CLI commands execute immediately.
   - **Tier 1 (Standard)**: Translates casually phrased requests via lazy-loaded domain glossaries (`glossaries/*.md`), logs the pair, and continues automatically in `Auto-Execute` mode (or pauses in `Auto-Confirm` mode).
   - **Tier 2 (Complex)**: Translates ambiguous/multi-part architecture requests and asks up to 3 clarifying questions before building.
3. **Automatic Prompt History Log (`.prompt-translator/prompt-history.md`)**: Appends every **Given Prompt** and **Modified Prompt** (plus upgraded terms) to a local, git-ignored Markdown log.

## Install & Use

### Option 1: As an AI Agent Skill (Claude Code, Gemini CLI, Cursor, Codex)
```bash
npx skills add Chethankumar443/Prompt-Creation.
```
Or copy `SKILL.md`, `contracts/`, and `glossaries/` into your agent's local skills directory.

### Option 2: As a Local Python CLI (Python 3.11+, zero external dependencies)
```bash
pip install git+https://github.com/Chethankumar443/Prompt-Creation..git
# Or from a local clone:
pip install -e .
```

## Quickstart

```bash
# 1. Initialize non-destructive auto-loop block in AGENTS.md (or GEMINI.md)
prompt-translator init-role --role "frontend, backend" --mode Auto-Execute --target-file AGENTS.md --project .

# 2. Translate a raw prompt (auto-updates profile & logs Given -> Modified prompt to .prompt-translator/prompt-history.md)
prompt-translator translate --role auto --prompt "Add a smooth scroll reveal with frosted glass cards" --project .

# 3. Teach a custom phrasing -> industry term mapping
prompt-translator learn-term --raw "magic button" --pro "Primary Tactile CTA with Spring Micro-Interaction" --project .

# 4. Inspect your saved multi-role profile or prompt history log
prompt-translator profile --project .
prompt-translator history --project .

# 5. Run deterministic verification gate & 6-case golden eval suite from source
python scripts/verify.py
python evals/run_evals.py
```

## Real Measured Benchmarks (Windows 11, Python 3.13.17)

Measured live via `python scripts/verify.py` (`5/5` unit tests) and `python evals/run_evals.py` (`6/6` golden cases passing):

| Metric (v1.1 — Tier 1 Compiled Glossary Cache) | Measured Result |
| --- | --- |
| Golden Eval Pass Rate (`T1`–`T6`) | **6/6 PASS** |
| Tier 1 Translation Latency (500 runs, p50 / p95 / mean) | **0.2279 ms** / **0.4050 ms** / **0.2506 ms** |
| Tier 0 Bypass Latency | **0.0118 ms** |
| Non-Destructive Anchor Idempotency (`AGENTS.md`) | **1.8850 ms** (`0` byte loss) |

## Documentation

- `SKILL.md` — Agent skill instructions (root-level for `skills.sh` auto-discovery)
- `contracts/output-contract.md` — Canonical Output Contract v1.0
- `glossaries/` — Lazy-loaded domain glossaries (`frontend-motion`, `backend-systems`, `product-growth`, `ai-engineering`)
- `docs/PRD.md`, `docs/TRD.md`, `docs/ARCHITECTURE.md` — Full specifications

## License

MIT — see [LICENSE](LICENSE).
