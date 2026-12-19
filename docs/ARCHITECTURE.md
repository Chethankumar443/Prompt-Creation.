# ARCHITECTURE.md — Prompt Translator

```text
prompt-translator/
├── AGENTS.md                   # Lean verification-first entry point
├── SKILL.md                    # Portable Raw-to-Pro + Architect Reviewer skill
├── PRD.md / TRD.md / MEMORY.md # Complete standalone documentation
├── src/prompt_translator/
│   ├── models.py               # Strict validated dataclasses
│   ├── translator.py           # Multi-domain vocabulary upgrader & GEMINI.md anchor
│   ├── reviewer.py             # Repo awareness scanner & Senior Architect reviewer
│   └── cli.py                  # Standalone CLI (`python -m prompt_translator`)
├── scripts/verify.py           # Compile + AST typing/hygiene + unittest + CLI smoke
└── tests/test_prompt_translator.py
```
