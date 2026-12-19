"""Lightweight local prompt memory & history log for prompt-translator v1.1.

Stores:
- `.prompt-translator/profile.json`: dynamic multi-role profile & execution mode
- `.prompt-translator/custom-glossary.md`: user/project learned raw -> pro terms
- `.prompt-translator/prompt-history.md`: append-only log of Given Prompt -> Modified Prompt
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from prompt_translator.models import TranslatedSpec, utc_now_iso

STATE_DIR_NAME = ".prompt-translator"
PROFILE_FILENAME = "profile.json"
CUSTOM_GLOSSARY_FILENAME = "custom-glossary.md"
HISTORY_FILENAME = "prompt-history.md"


def state_dir(project_dir: Path) -> Path:
    """Return the `.prompt-translator` state directory for a project."""
    return project_dir / STATE_DIR_NAME


def load_profile(project_dir: Path) -> dict[str, Any]:
    """Load the dynamic multi-role profile if present, else return defaults."""
    path = state_dir(project_dir) / PROFILE_FILENAME
    if not path.exists():
        return {
            "active_role": "general",
            "roles": [],
            "mode": "Auto-Execute",
            "goal": "Ship clean, verified increments",
            "updated_at": "",
        }
    return json.loads(path.read_text(encoding="utf-8"))


def update_profile(
    project_dir: Path,
    *,
    role: str | None = None,
    roles: list[str] | None = None,
    mode: str | None = None,
    goal: str | None = None,
) -> Path:
    """Auto-create or update `.prompt-translator/profile.json` with any new role(s)."""
    profile = load_profile(project_dir)
    existing_roles: list[str] = list(profile.get("roles", []))

    incoming: list[str] = []
    if role and role.strip() and role.strip().lower() != "auto":
        incoming.extend([r.strip() for r in role.split(",") if r.strip()])
        profile["active_role"] = role.strip()
    if roles:
        incoming.extend([r.strip() for r in roles if r.strip()])

    seen_lower = {r.lower() for r in existing_roles}
    for r in incoming:
        if r.lower() not in seen_lower:
            existing_roles.append(r)
            seen_lower.add(r.lower())

    profile["roles"] = existing_roles
    if mode:
        profile["mode"] = mode
    if goal:
        profile["goal"] = goal.strip()
    profile["updated_at"] = utc_now_iso()

    sdir = state_dir(project_dir)
    sdir.mkdir(parents=True, exist_ok=True)
    path = sdir / PROFILE_FILENAME
    path.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")
    return path


def add_custom_term(
    project_dir: Path,
    raw_phrase: str,
    pro_term: str,
    guardrail: str = "",
) -> Path:
    """Append a custom raw-phrase -> industry-term mapping to `.prompt-translator/custom-glossary.md`."""
    raw_clean = raw_phrase.strip()
    pro_clean = pro_term.strip()
    if not raw_clean or not pro_clean:
        raise ValueError("raw_phrase and pro_term must be non-empty")

    sdir = state_dir(project_dir)
    sdir.mkdir(parents=True, exist_ok=True)
    path = sdir / CUSTOM_GLOSSARY_FILENAME

    if not path.exists():
        header = (
            "# Custom Prompt Translator Glossary\n\n"
            "| Raw Phrase Pattern | Industry / Technical Term | Guardrail |\n"
            "| --- | --- | --- |\n"
        )
        path.write_text(header, encoding="utf-8")

    safe_raw = raw_clean.replace("|", r"\|")
    safe_pro = pro_clean.replace("|", r"\|")
    safe_guard = guardrail.strip().replace("|", r"\|")
    row = f"| {safe_raw} | {safe_pro} | {safe_guard} |\n"

    existing = path.read_text(encoding="utf-8")
    if row not in existing:
        path.write_text(existing + row, encoding="utf-8")
    return path


def append_prompt_history(project_dir: Path, spec: TranslatedSpec) -> Path:
    """Append Given Prompt -> Modified Prompt entry to `.prompt-translator/prompt-history.md`."""
    sdir = state_dir(project_dir)
    sdir.mkdir(parents=True, exist_ok=True)
    path = sdir / HISTORY_FILENAME

    if not path.exists():
        path.write_text(
            "# Prompt Translation History\n\n"
            "Append-only log of every given prompt and its optimized specification.\n",
            encoding="utf-8",
        )

    modified = (
        spec.refined_spec
        if not spec.bypassed
        else f"[Tier 0 - Bypass] Direct execution: {spec.raw_prompt}"
    )
    lines = [
        "",
        f"## {spec.timestamp} | Role: `{spec.role}` | {spec.triage_tier} ({spec.execution_mode})",
        f"- **Given Prompt:** {spec.raw_prompt}",
        f"- **Modified Prompt:** {modified}",
    ]
    if spec.terms_upgraded:
        pairs = ", ".join(f'"{t.raw}" -> `{t.pro}`' for t in spec.terms_upgraded)
        lines.append(f"- **Terms Upgraded:** {pairs}")

    with path.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return path
