# AGENTS.md — prompt-translator

## Mandatory Verification Gate
```powershell
python scripts/verify.py
```
Do not report work complete unless `python scripts/verify.py` exits with status `0`.

## Decision Rules (Step 4)
- Keep this project 100% standalone with zero imports from sibling folders.
- Keep zero external runtime dependencies (Python 3.11+ standard library only).
- Add new domain terms to `GLOSSARY` in `src/prompt_translator/translator.py` along with a unit test.
