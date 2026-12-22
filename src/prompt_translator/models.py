"""Strict typed Canonical Output Contract v1.0 for prompt-translator."""

from __future__ import annotations

import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

VALID_VERDICTS = frozenset({"APPROVE", "CLARIFY", "REDESIGN"})
VALID_TIERS = frozenset({"Tier 0 - Bypass", "Tier 1 - Standard", "Tier 2 - Complex"})
VALID_MODES = frozenset({"Auto-Confirm", "Auto-Execute"})
VALID_STATUSES = frozenset({"draft", "confirmed", "verified"})


def utc_now_iso() -> str:
    """Return an ISO-8601 UTC timestamp string."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def new_uuid() -> str:
    """Return a UUID-v4 string."""
    return str(uuid.uuid4())


@dataclass(slots=True)
class TermUpgrade:
    """Maps a casual user phrase to an exact industry term."""

    raw: str
    pro: str
    guardrail: str = ""

    def to_contract_dict(self) -> dict[str, str]:
        """Serialize to canonical v1.0 JSON shape `{raw, pro}`."""
        return {"raw": self.raw, "pro": self.pro}


@dataclass(slots=True)
class TranslatedSpec:
    """Canonical Output Contract v1.0 (bridge to Architect OS & Graphify Brain)."""

    role: str
    raw_prompt: str
    objective: str
    refined_spec: str
    triage_tier: str = "Tier 1 - Standard"
    execution_mode: str = "Auto-Confirm"
    domain_tags: list[str] = field(default_factory=list)
    terms_upgraded: list[TermUpgrade] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)
    verification_criteria: list[str] = field(default_factory=list)
    clarifying_questions: list[str] = field(default_factory=list)
    bypassed: bool = False
    requires_confirmation: bool = False
    status: str = "draft"
    contract_version: str = "1.0"
    id: str = field(default_factory=new_uuid)
    timestamp: str = field(default_factory=utc_now_iso)

    def validate(self) -> None:
        """Raise ValueError if contract invariants are violated."""
        if not self.role.strip():
            raise ValueError("role must be non-empty")
        if not self.raw_prompt.strip():
            raise ValueError("raw_prompt must be non-empty")
        if self.triage_tier not in VALID_TIERS:
            raise ValueError(f"Invalid triage_tier: {self.triage_tier}")
        if self.execution_mode not in VALID_MODES:
            raise ValueError(f"Invalid execution_mode: {self.execution_mode}")
        if self.status not in VALID_STATUSES:
            raise ValueError(f"Invalid status: {self.status}")
        if not self.bypassed and not self.refined_spec.strip():
            raise ValueError("refined_spec must be non-empty for non-bypassed specs")
        if len(self.clarifying_questions) > 3:
            raise ValueError("clarifying_questions must not exceed 3 items")
        if self.triage_tier == "Tier 2 - Complex":
            if not self.requires_confirmation:
                raise ValueError("Tier 2 - Complex must always require confirmation regardless of mode")
            if not self.clarifying_questions:
                raise ValueError("Tier 2 - Complex must include 1 to 3 targeted clarifying questions")
        if self.bypassed and self.requires_confirmation:
            raise ValueError("Tier 0 - Bypass must not require confirmation")

    def to_dict(self) -> dict[str, Any]:
        """Serialize to the canonical v1.0 JSON schema."""
        self.validate()
        return {
            "contract_version": self.contract_version,
            "id": self.id,
            "timestamp": self.timestamp,
            "role": self.role,
            "domain_tags": list(self.domain_tags),
            "triage_tier": self.triage_tier,
            "execution_mode": self.execution_mode,
            "bypassed": self.bypassed,
            "requires_confirmation": self.requires_confirmation,
            "raw_prompt": self.raw_prompt,
            "objective": self.objective,
            "refined_spec": self.refined_spec,
            "terms_upgraded": [t.to_contract_dict() for t in self.terms_upgraded],
            "assumptions": list(self.assumptions),
            "verification_criteria": list(self.verification_criteria),
            "clarifying_questions": list(self.clarifying_questions),
            "status": self.status,
        }


@dataclass(slots=True)
class ArchitectReview:
    """Senior Software Architect critical evaluation output."""

    project_stack: list[str]
    detected_tools: list[str]
    clarity_score: int
    verdict: str
    strengths: list[str] = field(default_factory=list)
    risks_and_overengineering: list[str] = field(default_factory=list)
    clarifying_questions: list[str] = field(default_factory=list)
    recommended_approach: str = ""
    created_at: str = field(default_factory=utc_now_iso)

    def validate(self) -> None:
        """Raise ValueError if clarity_score or verdict is invalid."""
        if not 0 <= self.clarity_score <= 100:
            raise ValueError(f"clarity_score must be in [0, 100], got {self.clarity_score}")
        if self.verdict not in VALID_VERDICTS:
            raise ValueError(f"verdict must be one of {sorted(VALID_VERDICTS)}, got {self.verdict}")

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dictionary."""
        self.validate()
        return asdict(self)
