"""Standalone unit and integration tests for prompt-translator v1.1."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from prompt_translator.memory import (
    HISTORY_FILENAME,
    STATE_DIR_NAME,
    add_custom_term,
    load_profile,
)
from prompt_translator.reviewer import inspect_project, review_prompt
from prompt_translator.translator import format_spec_markdown, init_role_anchor, translate_prompt


class TestPromptTranslator(unittest.TestCase):
    def test_frontend_motion_lazy_glossary_and_contract(self) -> None:
        spec = translate_prompt(
            "Add a smooth scroll reveal animation with frosted glass cards that is mobile friendly",
            role="Frontend & Motion",
        )
        self.assertEqual(spec.contract_version, "1.0")
        self.assertEqual(spec.triage_tier, "Tier 1 - Standard")
        self.assertFalse(spec.bypassed)
        terms = [t.pro for t in spec.terms_upgraded]
        self.assertTrue(any("Scroll-Triggered Staggered Reveal" in t for t in terms))
        self.assertTrue(any("Glassmorphism" in t for t in terms))
        md = format_spec_markdown(spec)
        self.assertIn("### Translated Prompt", md)
        self.assertIn("prefers-reduced-motion", md)

    def test_tier0_bypass(self) -> None:
        spec = translate_prompt("Change the button padding from 12px to 16px.", role="Frontend")
        self.assertEqual(spec.triage_tier, "Tier 0 - Bypass")
        self.assertTrue(spec.bypassed)
        self.assertNotIn("### Translated Prompt", format_spec_markdown(spec))

    def test_idempotent_non_destructive_anchor_injection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = "<!-- codebase-memory-mcp:start -->\nKEEP ME VERBATIM\n<!-- codebase-memory-mcp:end -->\n"
            (root / "GEMINI.md").write_text(original, encoding="utf-8")

            init_role_anchor(root, "Frontend", mode="Auto-Confirm", target_file="GEMINI.md")
            init_role_anchor(root, "Backend", mode="Auto-Execute", target_file="GEMINI.md")
            text = (root / "GEMINI.md").read_text(encoding="utf-8")
            self.assertIn(original, text)
            self.assertIn("`Backend`", text)
            self.assertIn("`Auto-Execute`", text)
            self.assertEqual(text.count("<!-- raw-prompt-translator:start -->"), 1)

    def test_multi_role_auto_profile_custom_glossary_and_history_log(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            add_custom_term(
                root,
                "magic button",
                "Primary Tactile CTA with Spring Micro-Interaction",
                guardrail="Maintain 44x44px touch target",
            )
            spec1 = translate_prompt(
                "Add a magic button with smooth scroll reveal",
                role="frontend",
                project_dir=root,
            )
            spec2 = translate_prompt(
                "Make sure webhook retries never double charge",
                role="backend",
                project_dir=root,
            )
            # Auto role resolution reuses latest saved active_role ('backend')
            spec3 = translate_prompt(
                "Ensure API endpoints handle burst traffic safely",
                role="auto",
                project_dir=root,
            )
            self.assertTrue(any("Primary Tactile CTA" in t.pro for t in spec1.terms_upgraded))
            self.assertEqual(spec3.role, "backend")

            profile = load_profile(root)
            self.assertEqual(profile["active_role"], "backend")
            self.assertIn("frontend", profile["roles"])
            self.assertIn("backend", profile["roles"])

            history_file = root / STATE_DIR_NAME / HISTORY_FILENAME
            self.assertTrue(history_file.exists())
            hist_text = history_file.read_text(encoding="utf-8")
            self.assertIn("**Given Prompt:** Add a magic button with smooth scroll reveal", hist_text)
            self.assertIn("**Modified Prompt:**", hist_text)
            self.assertIn("Make sure webhook retries never double charge", hist_text)
            self.assertEqual(spec2.role, "backend")

    def test_reviewer_detects_stack_and_flags_overengineering(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps({"dependencies": {"astro": "^5.0.0"}, "scripts": {"build": "astro build"}}),
                encoding="utf-8",
            )
            stack, tools = inspect_project(root)
            self.assertIn("Astro", stack)
            self.assertIn("npm run build", tools)

            review = review_prompt(root, "deploy kubernetes microservices with kafka for a portfolio", role="backend")
            self.assertEqual(review.verdict, "REDESIGN")

    def test_tier2_always_pauses_even_in_auto_execute_with_targeted_questions(self) -> None:
        spec = translate_prompt(
            "We need to redesign our checkout architecture and also migrate auth, and I am not sure whether to keep sessions or switch to JWT while fixing funnel drop-off.",
            role="Fullstack",
            mode="Auto-Execute",
        )
        self.assertEqual(spec.triage_tier, "Tier 2 - Complex")
        self.assertTrue(spec.requires_confirmation)
        self.assertEqual(len(spec.clarifying_questions), 3)
        md = format_spec_markdown(spec)
        self.assertIn("PAUSE for confirmation before executing", md)
        self.assertTrue(spec.to_dict()["requires_confirmation"])
