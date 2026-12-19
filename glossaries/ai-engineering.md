# Seed Glossary: AI Engineering (`ai-engineering`)

Lazy-loaded only when the active role matches `ai`, `ml`, `ai-ml`, or `llm`.

| Raw Phrase Pattern | Technical Term | Mandatory Guardrail |
| --- | --- | --- |
| search my docs\|chat with pdf\|look up files | Retrieval-Augmented Generation (RAG) with Grounded Citations | Verify chunk recall and prohibit unsupported claims |
| knows when i stop talking\|voice pause\|interrupt ai | Voice Activity Detection (VAD) + Barge-In Turn-Taking | Enforce end-to-end audio latency budget (<500ms target) |
| always return valid json\|strict format | Structured Outputs / JSON Schema Validation | Validate against schema before downstream consumption |
| test if the ai got worse\|check quality | Golden Evaluation Harness (Regression Eval Suite) | Grade deterministic pass/fail criteria on every prompt change |
