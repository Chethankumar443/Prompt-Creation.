# Canonical Output Contract (v1.0)

Forward-compatibility bridge between **Project 1 (`prompt-translator`)**, **Project 2 (Architect OS)**, and **Project 3 (`graphify-brain`)**.

## 1. Human-Readable Markdown Contract (Tier 1 & Tier 2)

```markdown
### Translated Prompt
- **Contract Version:** 1.0
- **Active Role:** {{role}}
- **Triage Tier:** {{Tier 1 - Standard | Tier 2 - Complex}}
- **Objective:** {{1-sentence crisp summary}}

**Refined Specification:**
{{Execution-ready specification using exact domain terminology}}

**Terms Upgraded:**
- "{{raw_phrase}}" -> `{{technical_term}}`

**Assumptions & Constraints:**
- {{Explicit assumption or domain guardrail}}

**Verification Criteria:**
- {{Observable, testable condition proving success}}
```

*(Tier 2 adds a `**Clarifying Questions:**` section with at most 3 targeted questions and always pauses for confirmation.)*

## 2. Structured JSON Schema (1-to-1 Mapping)

```json
{
  "contract_version": "1.0",
  "id": "uuid-v4",
  "timestamp": "ISO-8601",
  "role": "string",
  "domain_tags": ["string"],
  "triage_tier": "Tier 1 - Standard | Tier 2 - Complex",
  "execution_mode": "Auto-Confirm | Auto-Execute",
  "raw_prompt": "string",
  "objective": "string",
  "refined_spec": "string",
  "terms_upgraded": [
    { "raw": "string", "pro": "string" }
  ],
  "assumptions": ["string"],
  "verification_criteria": ["string"],
  "clarifying_questions": ["string"],
  "status": "draft | confirmed | verified"
}
```
