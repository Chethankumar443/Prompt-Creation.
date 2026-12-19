"""Senior Software Architect critical reviewer & repository awareness scanner."""

from __future__ import annotations

import json
import re
from pathlib import Path

from prompt_translator.models import ArchitectReview

OVERENGINEERING_PATTERNS: tuple[tuple[str, str], ...] = (
    (
        r"\b(kubernetes|k8s|microservices|kafka|service mesh)\b",
        "Heavy distributed infrastructure requested; verify whether a modular monolith or local CLI solves the problem with far less overhead.",
    ),
    (
        r"\b(blockchain|web3|smart contract)\b",
        "Blockchain adds high operational complexity; confirm if a signed SHA-256 hash or Git history suffices.",
    ),
    (
        r"\b(rewrite everything|from scratch|replace all)\b",
        "Full rewrite requested; check whether incremental refactoring preserves existing tests and lowers risk.",
    ),
)

VAGUE_PATTERNS: tuple[str, ...] = (
    r"\b(make it nice|make it cool|something good|do the needful|fix it|make it better)\b",
    r"\b(etc\.?|and stuff|whatever works|somehow)\b",
)


def inspect_project(project_dir: Path) -> tuple[list[str], list[str]]:
    """Inspect a project directory to detect stack and verification tools."""
    stack: list[str] = []
    tools: list[str] = []

    if (project_dir / "pyproject.toml").exists() or (project_dir / "requirements.txt").exists() or (project_dir / "src").is_dir():
        stack.append("Python")
    if (project_dir / "package.json").exists():
        stack.append("Node.js/JavaScript")
        try:
            pkg = json.loads((project_dir / "package.json").read_text(encoding="utf-8"))
            deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
            for dep, label in (("typescript", "TypeScript"), ("react", "React"), ("astro", "Astro"), ("tailwindcss", "Tailwind CSS")):
                if dep in deps:
                    stack.append(label)
            for key in ("test", "lint", "typecheck", "build"):
                if key in pkg.get("scripts", {}):
                    tools.append(f"npm run {key}")
        except (OSError, json.JSONDecodeError):
            pass

    if (project_dir / "build.gradle").exists() or (project_dir / "build.gradle.kts").exists():
        stack.append("Android/Gradle")
        tools.append("./gradlew test")
    if (project_dir / "scripts" / "verify.py").exists():
        tools.append("python scripts/verify.py")
    if (project_dir / "tests").is_dir():
        tools.append("python -m unittest discover -s tests")
    if (project_dir / "GEMINI.md").exists():
        tools.append("GEMINI.md")
    if (project_dir / "AGENTS.md").exists():
        tools.append("AGENTS.md")

    if not stack:
        stack.append("Generic/Unrecognized")
    return sorted(set(stack)), sorted(set(tools))


def review_prompt(project_dir: Path, prompt: str, role: str = "general") -> ArchitectReview:
    """Critically evaluate a prompt like a senior software architect."""
    cleaned = " ".join(prompt.strip().split())
    if not cleaned:
        raise ValueError("prompt must be non-empty")

    stack, tools = inspect_project(project_dir)
    score = 80
    strengths: list[str] = []
    risks: list[str] = []
    questions: list[str] = []

    if len(cleaned.split()) < 6:
        score -= 30
        risks.append("Prompt is very short and omits concrete scope or acceptance criteria.")
        questions.append("What concrete output or test should verify this change is complete?")
    elif len(cleaned.split()) >= 12:
        score += 5
        strengths.append("Prompt includes concrete context and intent.")

    for pattern in VAGUE_PATTERNS:
        if re.search(pattern, cleaned, flags=re.IGNORECASE):
            score -= 20
            risks.append("Contains subjective phrasing (e.g., 'nice', 'somehow', 'stuff').")
            questions.append("Can you specify concrete visual/behavioral criteria or reference an existing pattern?")
            break

    overengineered = False
    for pattern, warning in OVERENGINEERING_PATTERNS:
        if re.search(pattern, cleaned, flags=re.IGNORECASE):
            score -= 30
            overengineered = True
            risks.append(warning)
            questions.append("What concrete scale constraint requires this architecture over a simpler local-first approach?")

    if tools:
        strengths.append(f"Detected project tooling: {', '.join(tools)}.")
    else:
        score -= 10
        risks.append("No automated verification script detected in target project.")
        questions.append("Should we add a minimal verification script before implementing this feature?")

    score = max(0, min(100, score))
    if overengineered or score < 45:
        verdict = "REDESIGN"
        recommended = f"Pause as `{role}`. Simplify architecture to fit {', '.join(stack)} and resolve flagged risks."
    elif score < 70 or questions:
        verdict = "CLARIFY"
        recommended = f"Clarify the {len(questions)} open question(s) before coding in `{role}` mode."
    else:
        verdict = "APPROVE"
        recommended = f"Proceed in `{role}` mode in small atomic steps and run {tools[0] if tools else 'verification'}."

    review = ArchitectReview(
        project_stack=stack,
        detected_tools=tools,
        clarity_score=score,
        verdict=verdict,
        strengths=strengths,
        risks_and_overengineering=risks,
        clarifying_questions=questions,
        recommended_approach=recommended,
    )
    review.validate()
    return review
