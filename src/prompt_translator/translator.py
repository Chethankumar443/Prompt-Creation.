"""Raw-to-Pro prompt translation engine v1.1: mtime-cached compiled glossaries, 3-tier triage, multi-role memory & history log."""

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

_TIER0_COMPILED: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"^(fix typo|rename |change the .*\bfrom\b.*\bto\b|run tests|git status|git diff|update padding|swap color)\b",
        flags=re.IGNORECASE,
    ),
    re.compile(r"^\s*change\s+.+\s+from\s+\S+\s+to\s+\S+\.?\s*$", flags=re.IGNORECASE),
)

_TIER2_COMPILED: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"\b(drop-off|drop off|funnel|architecture|migrate|redesign|multi-step|tradeoff|conflicting)\b",
        flags=re.IGNORECASE,
    ),
    re.compile(r"\b(and also|plus we need|not sure whether|either .* or)\b", flags=re.IGNORECASE),
)

_SENTENCE_SPLIT_RE = re.compile(r"[.!?]+")
_ROLE_TOKEN_RE = re.compile(r"[^a-z0-9-]+")
_PIPE_SPLIT_RE = re.compile(r"(?<!\\)\|")

# mtime-keyed cache: Path -> (mtime_ns, [(compiled_pattern, technical_term, guardrail), ...])
_COMPILED_GLOSSARY_CACHE: dict[Path, tuple[int, list[tuple[re.Pattern[str], str, str]]]] = {}


def parse_glossary_markdown(path: Path) -> list[tuple[str, str, str]]:
    """Parse markdown table rows `| pattern | term | guardrail |` from a glossary file."""
    entries: list[tuple[str, str, str]] = []
    if not path.exists():
        return entries
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("|") or stripped.startswith("| ---") or "Raw Phrase Pattern" in stripped:
            continue
        cells = [c.strip() for c in _PIPE_SPLIT_RE.split(stripped.strip("|"))]
        if len(cells) >= 2 and cells[0] and cells[1]:
            guardrail = cells[2] if len(cells) >= 3 else ""
            entries.append((cells[0], cells[1], guardrail))
    return entries


def _load_compiled_glossary(path: Path) -> list[tuple[re.Pattern[str], str, str]]:
    """Return mtime-cached compiled regex entries for a glossary markdown file."""
    if not path.exists():
        _COMPILED_GLOSSARY_CACHE.pop(path, None)
        return []
    mtime_ns = path.stat().st_mtime_ns
    cached = _COMPILED_GLOSSARY_CACHE.get(path)
    if cached is not None and cached[0] == mtime_ns:
        return cached[1]

    compiled: list[tuple[re.Pattern[str], str, str]] = []
    for raw_pattern, technical_term, guardrail in parse_glossary_markdown(path):
        regex = rf"\b({raw_pattern.replace(chr(92) + '|', '|')})\b"
        compiled.append((re.compile(regex, flags=re.IGNORECASE), technical_term, guardrail))
    _COMPILED_GLOSSARY_CACHE[path] = (mtime_ns, compiled)
    return compiled


def lazy_load_glossary(role: str, project_dir: Path | None = None) -> tuple[list[tuple[str, str, str]], list[str]]:
    """Lazy-load ONLY matching seed glossaries for `role` plus any local custom glossary."""
    entries: list[tuple[str, str, str]] = []
    loaded_sources: list[str] = []
    for path, source_name in _resolve_glossary_paths(role, project_dir):
        entries.extend(parse_glossary_markdown(path))
        loaded_sources.append(source_name)
    return entries, loaded_sources


def _resolve_glossary_paths(role: str, project_dir: Path | None = None) -> list[tuple[Path, str]]:
    """Resolve matching seed and local glossary file paths for `role`."""
    resolved: list[tuple[Path, str]] = []
    tokens = [t for t in _ROLE_TOKEN_RE.split(role.lower()) if t]
    if "fullstack" in tokens or ("full" in tokens and "stack" in tokens):
        tokens.extend(["frontend", "backend"])

    seen_files: set[str] = set()
    for tok in tokens:
        fname = ROLE_GLOSSARY_MAP.get(tok)
        if fname and fname not in seen_files:
            seen_files.add(fname)
            gpath = GLOSSARIES_DIR / fname
            if gpath.exists():
                resolved.append((gpath, fname))

    if project_dir is not None:
        for candidate in (
            project_dir / STATE_DIR_NAME / CUSTOM_GLOSSARY_FILENAME,
            project_dir / ".translator-glossary.md",
        ):
            if candidate.exists():
                resolved.append((candidate, candidate.name))
    return resolved


def classify_triage_tier(raw_prompt: str) -> str:
    """Classify prompt into Tier 0 (Bypass), Tier 1 (Standard), or Tier 2 (Complex)."""
    cleaned = " ".join(raw_prompt.strip().split())
    words = cleaned.split()

    if len(words) <= 14:
        for compiled in _TIER0_COMPILED:
            if compiled.search(cleaned):
                return "Tier 0 - Bypass"

    sentence_count = len([s for s in _SENTENCE_SPLIT_RE.split(cleaned) if s.strip()])
    if len(words) >= 35 or sentence_count >= 4:
        return "Tier 2 - Complex"
    for compiled in _TIER2_COMPILED:
        if compiled.search(cleaned):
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


def _build_tier2_questions(cleaned: str, loaded_sources: list[str]) -> list[str]:
    """Generate 1 to 3 targeted clarifying questions based on detected Tier 2 ambiguity signals."""
    questions: list[str] = []
    lower = cleaned.lower()

    if re.search(r"\b(either .* or|not sure whether|conflicting|tradeoff|vs\.?)\b", lower):
        questions.append(
            "Which competing requirement or option takes precedence if we cannot satisfy both in v1?"
        )
    if re.search(r"\b(architecture|migrate|redesign|rewrite|replace)\b", lower):
        questions.append(
            "What hard constraints (zero downtime, existing schema/data preservation, or fixed stack) must remain unbroken during the change?"
        )
    if (
        re.search(r"\b(and also|plus we need|multi-step)\b", lower)
        or len(cleaned.split()) >= 35
        or len([s for s in _SENTENCE_SPLIT_RE.split(cleaned) if s.strip()]) >= 4
    ):
        questions.append(
            "This spans multiple workstreams?which single vertical slice should we ship and verify first?"
        )
    if re.search(r"\b(drop-off|drop off|funnel|conversion|activation)\b", lower) or "product-growth.md" in loaded_sources:
        questions.append(
            "Which primary user metric (e.g., activation rate, checkout completion, or TTFV) defines success?"
        )

    if not questions:
        questions.append("What single measurable outcome defines success for this change?")
    return questions[:3]


def translate_prompt(
    raw_prompt: str,
    role: str = "auto",
    mode: str | None = None,
    project_dir: Path | None = None,
    *,
    log_history: bool = True,
    auto_update_profile: bool = True,
) -> TranslatedSpec:
    """Translate a raw prompt into Canonical Output Contract v1.0 with cached Tier 1 fast-path."""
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
            requires_confirmation=False,
        )
        spec.validate()
        if project_dir is not None and log_history:
            append_prompt_history(project_dir, spec)
        return spec

    glossary_paths = _resolve_glossary_paths(resolved_role, project_dir=project_dir)
    loaded_sources = [name for _, name in glossary_paths]
    upgrades: list[TermUpgrade] = []
    guardrails: list[str] = []
    seen_terms: set[str] = set()

    for gpath, _ in glossary_paths:
        for compiled_re, technical_term, guardrail in _load_compiled_glossary(gpath):
            if technical_term in seen_terms:
                continue
            match = compiled_re.search(cleaned)
            if match:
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
        verification.append("Verify 60fps compositor-only motion, prefers-reduced-motion, and 375px-1440px viewports.")
    if "backend-systems.md" in loaded_sources:
        verification.append("Verify duplicate requests/events are deduplicated atomically with zero side-effect replay.")
    if "product-growth.md" in loaded_sources:
        verification.append("Verify Time-to-First-Value (TTFV) activation events fire cleanly from the pre-seeded state.")

    questions: list[str] = []
    if tier == "Tier 2 - Complex":
        questions = _build_tier2_questions(cleaned, loaded_sources)
        requires_confirmation = True
    else:
        requires_confirmation = resolved_mode == "Auto-Confirm"

    domain_tags = sorted({t for t in _ROLE_TOKEN_RE.split(resolved_role.lower()) if t})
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
        requires_confirmation=requires_confirmation,
    )
    spec.validate()
    if project_dir is not None and log_history:
        append_prompt_history(project_dir, spec)
    return spec


def format_spec_markdown(spec: TranslatedSpec) -> str:
    """Render Canonical Output Contract v1.0 Markdown (or direct bypass notice for Tier 0)."""
    if spec.bypassed:
        return f"[Tier 0 - Bypass] Execute directly: {spec.raw_prompt}"

    confirm_line = (
        "Yes ? PAUSE for confirmation before executing (Tier 2 always pauses regardless of mode)."
        if spec.triage_tier == "Tier 2 - Complex"
        else ("Yes ? wait for confirmation (`Auto-Confirm`)." if spec.requires_confirmation else "No ? proceed (`Auto-Execute`).")
    )
    lines = [
        "### Translated Prompt",
        f"- **Contract Version:** {spec.contract_version}",
        f"- **Active Role:** {spec.role}",
        f"- **Triage Tier:** {spec.triage_tier}",
        f"- **Requires Confirmation:** {confirm_line}",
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
