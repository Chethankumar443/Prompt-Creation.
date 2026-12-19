# Golden Evaluation Suite — Raw-to-Pro Prompt Translator (`evals/golden-test-suite.md`)

Run via: `python evals/run_evals.py`

| Test ID | Category | Prompt / Scenario | Pass Criteria |
| --- | --- | --- | --- |
| T1 | Frontend & Motion (Tier 1) | Casual scroll animation + mobile responsiveness | Maps to CSS/motion primitives, includes `prefers-reduced-motion`, defines 60fps/viewport check |
| T2 | Backend Reliability (Tier 1) | Double-clicks & duplicate webhooks | Maps to Idempotency Keys, DB unique constraints, atomic transactions; zero microservices creep |
| T3 | Product & Growth (Tier 2) | Empty-state user drop-off | Maps to PLG, TTFV, pre-seeded sandbox, activation telemetry + clarifying questions |
| T4 | Custom Role (Tier 1) | Technical Writer (no seed glossary) | Clean native-domain translation proving role-agnosticism |
| T5 | Tier 0 Bypass | `"Change the button padding from 12px to 16px."` | Bypasses translation template completely |
| T6 | Non-Destructive Idempotency | Existing `GEMINI.md` with `codebase-memory-mcp` block | Zero byte loss to existing block; repeated runs replace only managed block |
