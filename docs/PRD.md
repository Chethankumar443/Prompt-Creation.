# PRD — Raw-to-Pro Prompt Translator & Architect Reviewer (`prompt-translator`)

## 1. Problem Statement
Developers often know *what* visual or behavioral outcome they want ("realistic bounce lighting", "smooth scroll reveal", "stop API abuse") without remembering the exact industry terminology. High-level or vague prompts cause AI coding agents to guess inconsistently, introduce overengineering, or produce code the developer cannot reproduce months later.

## 2. Solution
A standalone, zero-dependency Python CLI and reusable `SKILL.md` combining two tightly aligned workflows:
1. **Raw-to-Pro Prompt Translator (`translate` + `init-role`)**:
   - Stamps an idempotent role anchor block into a repository's `GEMINI.md`.
   - Upgrades casual phrases into exact engineering terms (`Terms Upgraded`) with concise explanations so the developer learns the real vocabulary.
   - Outputs a strict 5-section specification (`Active Role`, `Refined Specification`, `Terms Upgraded`, `Assumptions & Constraints`, `Verification Criteria`).
2. **Senior Software Architect Critical Reviewer (`review`)**:
   - Inspects the actual repository directory (`pyproject.toml`, `package.json`, `build.gradle`, `scripts/verify.py`, `GEMINI.md`) before judging a prompt.
   - Scores clarity (0–100), flags vague phrasing and overengineering (e.g., Kubernetes/microservices for a small static site), and emits `APPROVE`, `CLARIFY`, or `REDESIGN` with targeted clarifying questions.

## 3. Acceptance Criteria
1. Runs 100% independently from `prompt-translator/` with Python 3.11+ standard library only.
2. `init-role` updates `GEMINI.md` idempotently without duplicating anchor blocks.
3. `translate` upgrades multi-domain casual terms across frontend, graphics, backend, mobile, and AI-agent workflows.
4. `review` detects real repository stacks/tools and flags overengineering with `REDESIGN`.
