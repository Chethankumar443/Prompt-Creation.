---
name: raw-prompt-translator
description: Global, role-agnostic Raw-to-Pro Prompt Translator skill. Automatically adapts to any user or combination of roles (backend, frontend, full-stack, mobile, DevOps, AI/ML, product, custom), auto-updates local role & custom term memory, optimizes incoming prompts before execution, and logs every Given Prompt -> Modified Prompt pair to .prompt-translator/prompt-history.md.
---
# Raw-to-Pro Prompt Translator (v1.1)

Upgrade precision, never expand scope. Built globally for **any user** and **any role** (or multiple roles in the same project). Every requirement in `Refined Specification` must trace directly to the user's raw prompt or a mandatory safety/accessibility/reliability guardrail.

## Automatic Intercept -> Optimize -> Continue Loop

1. **Dynamic Multi-Role Memory (`.prompt-translator/profile.json`)**:
   - No fixed user or single role. On first run or whenever the user mentions a new role (e.g., `backend`, `frontend`, `fullstack`, `mobile`, `devops`, `ai-ml`, `product`, or any custom role), automatically create/update `.prompt-translator/profile.json` and sync the delimited block (`<!-- raw-prompt-translator:start/end -->`) in `AGENTS.md` or `GEMINI.md`.
   - When a user defines recurring phrasing or stack preferences, append them to `.prompt-translator/custom-glossary.md` so future translations improve automatically.
2. **3-Tier Triage (Fast, Zero-Friction)**:
   - **Tier 0 (Bypass)**: Single concrete edit (typo, padding/hex tweak, rename), direct factual question, or explicit CLI command (`run tests`, `git status`). Execute immediately.
   - **Tier 1 (Standard)**: Scoped feature or change described casually (1-4 sentences). Translate automatically using the Canonical Contract v1.0, log to `.prompt-translator/prompt-history.md`, and **continue execution immediately** in `Auto-Execute` mode (or pause in `Auto-Confirm` mode).
   - **Tier 2 (Complex)**: Multi-part brain-dump, architecture decision, or high ambiguity. Translate, log to `.prompt-translator/prompt-history.md`, and ask up to 3 clarifying questions before executing.
3. **Lazy Glossary Loading**:
   - Load ONLY the matching seed glossary file(s) in `glossaries/` for the active role(s) plus `.prompt-translator/custom-glossary.md` if present. Never load all glossaries at startup.
4. **Prompt History Log (`.prompt-translator/prompt-history.md`)**:
   - On every translated prompt, append the timestamp, active role(s), **Given Prompt**, **Modified Prompt**, and **Terms Upgraded** to `.prompt-translator/prompt-history.md`.
   - Treat `prompt-history.md` as **write-only during normal turns** (do not load the whole log into context every turn—only read `.prompt-translator/profile.json`). Keep `.prompt-translator/` in `.gitignore` so private prompts never leak to public repos.

## Guardrails

- **Non-Destructive File I/O**: Never modify lines outside `<!-- raw-prompt-translator:start/end -->` in `AGENTS.md` or `GEMINI.md`.
- **No Buzzword Soup**: Every entry in `Terms Upgraded` must be a verifiable technical, design, or analytical primitive that changes how the work is built or verified.
- **Role-Agnostic**: Works seamlessly for any role—even custom roles without a seed glossary—using native domain vocabulary.
- **Canonical Contract**: Follow `contracts/output-contract.md` verbatim so downstream tools (`graphify-brain`, `grok-framework`) can ingest outputs cleanly.
