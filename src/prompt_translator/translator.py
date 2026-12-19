"""Raw-to-Pro prompt translation engine v1.1: multi-role memory, 3-tier triage, lazy glossaries & history log."""

from __future__ import annotations

import re
from pathlib import Path

from prompt_translator.memory import (
    CUSTOM_GLOSSARY_FILENAME,
    STATE_DIR_NAME,
    append_prompt_history,
    load_profile,
    update_profile,
)
from prompt_translator.models import TermUpgrade, TranslatedSpec

ANCHOR_START = "<!-- raw-prompt-translator:start -->"
ANCHOR_END = "<!-- raw-prompt-translator:end -->"
GLOSSARIES_DIR = Path(__file__).resolve().parent.parent.parent / "glossaries"

ROLE_GLOSSARY_MAP: dict[str, str] = {
    "frontend": "frontend-motion.md",
    "motion": "frontend-motion.md",
    "ui": "frontend-motion.md",
    "ux": "frontend-motion.md",
    "design": "frontend-motion.md",
    "backend": "backend-systems.md",
    "systems": "backend-systems.md",
    "api": "backend-systems.md",
    "infra": "backend-systems.md",
    "devops": "backend-systems.md",
    "product": "product-growth.md",
    "growth": "product-growth.md",
    "pm": "product-growth.md",
    "strategy": "product-growth.md",
    "ai": "ai-engineering.md",
    "ml": "ai-engineering.md",
    "ai-ml": "ai-engineering.md",
    "llm": "ai-engineering.md",
}

TIER0_PATTERNS: tuple[str, ...] = (
    r"^(fix typo|rename |change the .*\bfrom\b.*\bto\b|run tests|git status|git diff|update padding|swap color)\b",
    r"^\s*change\s+.+\s+from\s+\S+\s+to\s+\S+\.?\s*$",
)

TIER2_SIGNALS: tuple[str, ...] = (
    r"\b(drop-off|drop off|funnel|architecture|migrate|redesign|multi-step|tradeoff|conflicting)\b",
    r"\b(and also|plus we need|not sure whether|either .* or)\b",
)


def parse_glossary_markdown(path: Path) -> list[tuple[str, str, str]]:
    """Parse markdown table rows `| pattern | term | guardrail |` from a glossary file."""
    entries: list[tuple[str, str, str]] = []
    if not path.exists():
        return entries
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("|") or stripped.startswith("| ---") or "Raw Phrase Pattern" in stripped:
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", stripped.strip("|"))]
        if len(cells) >= 2 and cells[0] and cells[1]:
            guardrail = cells[2] if len(cells) >= 3 else ""
            entries.append((cells[0], cells[1], guardrail))
    return entries


def lazy_load_glossary(role: str, project_dir: Path | None = None) -> tuple[list[tuple[str, str, str]], list[str]]:
    """Lazy-load ONLY matching seed glossaries for `role` plus any local custom glossary."""
    entries: list[tuple[str, str, str]] = []
    loaded_sources: list[str] = []

    tokens = [t for t in re.split(r"[^a-z0-9-]+", role.lower()) if t]
    if "fullstack" in tokens or ("full" in tokens and "stack" in tokens):
        tokens.extend(["frontend", "backend"])

    seen_files: set[str] = set()
    for tok in tokens:
        fname = ROLE_GLOSSARY_MAP.get(tok)
        if fname and fname not in seen_files:
            seen_files.add(fname)
            gpath = GLOSSARIES_DIR / fname
            if gpath.exists():
                entries.extend(parse_glossary_markdown(gpath))
                loaded_sources.append(fname)

    if project_dir is not None:
        for candidate in (
            project_dir / STATE_DIR_NAME / CUSTOM_GLOSSARY_FILENAME,
            project_dir / ".translator-glossary.md",
        ):
            if candidate.exists():
                entries.extend(parse_glossary_markdown(candidate))
                loaded_sources.append(candidate.name)

    return entries, loaded_sources


def classify_triage_tier(raw_prompt: str) -> str:
    """Classify prompt into Tier 0 (Bypass), Tier 1 (Standard), or Tier 2 (Complex)."""
    cleaned = " ".join(raw_prompt.strip().split())
    words = cleaned.split()

    for pattern in TIER0_PATTERNS:
        if re.search(pattern, cleaned, flags=re.IGNORECASE) and len(words) <= 14:
            return "Tier 0 - Bypass"

    sentence_count = len([s for s in re.split(r"[.!?]+", cleaned) if s.strip()])
    if len(words) >= 35 or sentence_count >= 4:
        return "Tier 2 - Complex"
    for pattern in TIER2_SIGNALS:
        if re.search(pattern, cleaned, flags=re.IGNORECASE):
            return "Tier 2 - Complex"

    return "Tier 1 - Standard"


def init_role_anchor(
    project_dir: Path,
    role: str,
    goal: str = "Ship clean, verified increments",
    mode: str = "Auto-Execute",
    target_file: str = "GEMINI.md",
) -> Path:
    """Idempotently inject/update the delimited block in AGENTS.md/GEMINI.md and sync profile.json."""
    normalized_role = role.strip()
    if not normalized_role:
        raise ValueError("role must be non-empty")
    if mode not in ("Auto-Confirm", "Auto-Execute"):
        raise ValueError("mode must be Auto-Confirm or Auto-Execute")

    update_profile(project_dir, role=normalized_role, mode=mode, goal=goal)

    anchor_file = project_dir / target_file
    anchor_block = "\n".join(
        [
            ANCHOR_START,
            "## Raw-to-Pro Prompt Translator (Managed Block)",
            f"- **Active Role(s):** `{normalized_role}`",
            f"- **Project Goal:** {goal.strip()}",
            f"- **Execution Mode:** `{mode}`",
            "- **Auto-Loop:** Intercept raw prompts, optimize via matching glossary + `.prompt-translator/profile.json`, log to `.prompt-translator/prompt-history.md`, and continue.",
            "- **Triage Rule:** Bypass Tier 0 tweaks; output Canonical Contract v1.0 for Tier 1/2.",
            ANCHOR_END,
        ]
    )

    if not anchor_file.exists():
        anchor_file.write_text(anchor_block + "\n", encoding="utf-8")
        return anchor_file

    existing = anchor_file.read_text(encoding="utf-8")
    pattern = re.compile(rf"{re.escape(ANCHOR_START)}.*?{re.escape(ANCHOR_END)}", re.DOTALL)
    if pattern.search(existing):
        updated = pattern.sub(anchor_block, existing)
    else:
        sep = "\n\n" if existing.endswith("\n") else "\n\n\n"
        updated = existing + sep + anchor_block + "\n"
    anchor_file.write_text(updated, encoding="utf-8")
    return anchor_file


def translate_prompt(
    raw_prompt: str,
    role: str = "auto",
    mode: str | None = None,
    project_dir: Path | None = None,
    *,
    log_history: bool = True,
    auto_update_profile: bool = True,
) -> TranslatedSpec:
    """Translate a raw prompt into Canonical Output Contract v1.0 with auto-memory & history logging."""
    cleaned = " ".join(raw_prompt.strip().split())
    if not cleaned:
        raise ValueError("raw_prompt must be non-empty")

    resolved_role = role.strip()
    resolved_mode = mode or "Auto-Execute"
    if project_dir is not None:
        profile = load_profile(project_dir)
        if not resolved_role or resolved_role.lower() == "auto":
            resolved_role = str(profile.get("active_role") or "general")
        if mode is None:
            resolved_mode = str(profile.get("mode") or "Auto-Execute")
        if auto_update_profile:
            update_profile(project_dir, role=resolved_role, mode=resolved_mode)
    elif not resolved_role or resolved_role.lower() == "auto":
        resolved_role = "general"

    tier = classify_triage_tier(cleaned)
    if tier == "Tier 0 - Bypass":
        spec = TranslatedSpec(
            role=resolved_role,
            raw_prompt=cleaned,
            objective=cleaned,
            refined_spec="",
            triage_tier=tier,
            execution_mode=resolved_mode,
            bypassed=True,
        )
        spec.validate()
        if project_dir is not None and log_history:
            append_prompt_history(project_dir, spec)
        return spec

    glossary_entries, loaded_sources = lazy_load_glossary(resolved_role, project_dir=project_dir)
    upgrades: list[TermUpgrade] = []
    guardrails: list[str] = []
    seen_terms: set[str] = set()

    for raw_pattern, technical_term, guardrail in glossary_entries:
        regex = rf"\b({raw_pattern.replace(chr(92) + '|', '|')})\b"
        match = re.search(regex, cleaned, flags=re.IGNORECASE)
        if match and technical_term not in seen_terms:
            seen_terms.add(technical_term)
            upgrades.append(TermUpgrade(raw=match.group(0), pro=technical_term, guardrail=guardrail))
            if guardrail and guardrail not in guardrails:
                guardrails.append(guardrail)

    if upgrades:
        pro_list = "; ".join(u.pro for u in upgrades)
        refined = (
            f"Acting as {resolved_role}, implement the requested scope without expanding features: "
            f"\"{cleaned}\". Apply {pro_list}."
        )
    else:
        refined = (
            f"Acting as {resolved_role}, execute with native domain precision and zero scope creep: "
            f"\"{cleaned}\". Define explicit deliverables, boundaries, and observable acceptance checks."
        )

    assumptions = [
        f"Active role perspective is `{resolved_role}` (lazy-loaded glossaries: {', '.join(loaded_sources) or 'none — native domain mode'}).",
        "Intent fidelity locked: upgrade technical precision without adding unrequested features.",
    ]
    assumptions.extend(guardrails)

    verification = [
        "All requirements trace directly to the user's prompt or explicit guardrails above.",
        "Observable behavior verified via automated tests or deterministic checks before completion.",
    ]
    if "frontend-motion.md" in loaded_sources:
        verification.append("Verify 60fps compositor-only motion, prefers-reduced-motion, and mobile/desktop viewports.")
    if "backend-systems.md" in loaded_sources:
        verification.append("Verify duplicate requests/events are deduplicated atomically with zero side-effect replay.")
    if "product-growth.md" in loaded_sources:
        verification.append("Verify Time-to-First-Value (TTFV) activation events fire cleanly from the pre-seeded state.")

    questions: list[str] = []
    if tier == "Tier 2 - Complex":
        questions = [
            "What is the single primary metric or user outcome that defines success for v1?",
            "Are there hard constraints (budget, stack, latency, or existing data) that must not change?",
        ]

    domain_tags = sorted({t for t in re.split(r"[^a-z0-9-]+", resolved_role.lower()) if t})
    spec = TranslatedSpec(
        role=resolved_role,
        raw_prompt=cleaned,
        objective=cleaned[:140].rstrip(".") + ".",
        refined_spec=refined,
        triage_tier=tier,
        execution_mode=resolved_mode,
        domain_tags=domain_tags,
        terms_upgraded=upgrades,
        assumptions=assumptions,
        verification_criteria=verification,
        clarifying_questions=questions,
        bypassed=False,
    )
    spec.validate()
    if project_dir is not None and log_history:
        append_prompt_history(project_dir, spec)
    return spec


def format_spec_markdown(spec: TranslatedSpec) -> str:
    """Render Canonical Output Contract v1.0 Markdown (or direct bypass notice for Tier 0)."""
    if spec.bypassed:
        return f"[Tier 0 - Bypass] Execute directly: {spec.raw_prompt}"

    lines = [
        "### Translated Prompt",
        f"- **Contract Version:** {spec.contract_version}",
        f"- **Active Role:** {spec.role}",
        f"- **Triage Tier:** {spec.triage_tier}",
        f"- **Objective:** {spec.objective}",
        "",
        "**Refined Specification:**",
        spec.refined_spec,
        "",
        "**Terms Upgraded:**",
    ]
    if spec.terms_upgraded:
        for item in spec.terms_upgraded:
            lines.append(f'- "{item.raw}" -> `{item.pro}`')
    else:
        lines.append("- Native domain vocabulary applied directly (no colloquial shortcuts needed).")

    lines.extend(["", "**Assumptions & Constraints:**"])
    for item in spec.assumptions:
        lines.append(f"- {item}")

    lines.extend(["", "**Verification Criteria:**"])
    for item in spec.verification_criteria:
        lines.append(f"- {item}")

    if spec.clarifying_questions:
        lines.extend(["", "**Clarifying Questions:**"])
        for q in spec.clarifying_questions:
            lines.append(f"- {q}")

    return "\n".join(lines)
