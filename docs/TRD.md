# TRD — Raw-to-Pro Prompt Translator & Architect Reviewer (`prompt-translator`)

## 1. Data Contract (`src/prompt_translator/models.py`)
- `TermUpgrade`: `casual_phrase`, `technical_term`, `domain`, `explanation`.
- `TranslatedSpec`: `active_role`, `raw_prompt`, `refined_specification`, `terms_upgraded`, `assumptions_and_constraints`, `verification_criteria`, `created_at`.
- `ArchitectReview`: `project_stack`, `detected_tools`, `clarity_score` (0–100), `verdict` (`APPROVE | CLARIFY | REDESIGN`), `strengths`, `risks_and_overengineering`, `clarifying_questions`, `recommended_approach`, `created_at`.

## 2. Core Modules
- `translator.py`: Extensible regex glossary (`GLOSSARY`), role-specific verification defaults (`ROLE_DEFAULTS`), idempotent `GEMINI.md` role-anchor writer (`init_role_anchor`), and Markdown/JSON spec formatters.
- `reviewer.py`: Repository stack & tooling scanner (`inspect_project`) + critical evaluator (`review_prompt`).
- `cli.py`: Standalone CLI (`python -m prompt_translator init-role|translate|review`).

## 3. Zero-Dependency & Isolation Constraint
Standard library only. Zero imports from `grok-framework` or `graphify-brain`.
