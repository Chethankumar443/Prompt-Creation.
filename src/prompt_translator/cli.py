"""Standalone CLI for `prompt-translator` / `python -m prompt_translator` (v1.1)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from prompt_translator.memory import HISTORY_FILENAME, STATE_DIR_NAME, add_custom_term, load_profile
from prompt_translator.reviewer import review_prompt
from prompt_translator.translator import format_spec_markdown, init_role_anchor, translate_prompt


def build_parser() -> argparse.ArgumentParser:
    """Build argument parser for prompt_translator CLI."""
    parser = argparse.ArgumentParser(
        prog="prompt_translator",
        description="Global Role-Agnostic Raw-to-Pro Prompt Translator v1.1",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-role", help="Initialize or update managed role block and local profile")
    p_init.add_argument("--role", required=True, help="Any role or comma-separated roles (e.g. 'frontend, backend')")
    p_init.add_argument("--goal", default="Ship clean, verified increments")
    p_init.add_argument("--mode", default="Auto-Execute", choices=["Auto-Confirm", "Auto-Execute"])
    p_init.add_argument("--target-file", default="AGENTS.md", help="Rules file to inject into (AGENTS.md or GEMINI.md)")
    p_init.add_argument("--project", default=".")

    p_trans = sub.add_parser("translate", help="Translate a raw prompt, update role memory, and log prompt history")
    p_trans.add_argument("--prompt", required=True)
    p_trans.add_argument("--role", default="auto", help="Role(s) or 'auto' to reuse saved profile")
    p_trans.add_argument("--mode", default=None, choices=["Auto-Confirm", "Auto-Execute"])
    p_trans.add_argument("--project", default=".")
    p_trans.add_argument("--no-log", action="store_true", help="Skip appending to .prompt-translator/prompt-history.md")
    p_trans.add_argument("--json", action="store_true", dest="as_json")

    p_term = sub.add_parser("learn-term", help="Save a custom raw-phrase -> industry-term mapping into local memory")
    p_term.add_argument("--raw", required=True, help="Casual phrase pattern")
    p_term.add_argument("--pro", required=True, help="Exact industry/technical term")
    p_term.add_argument("--guardrail", default="", help="Optional verification guardrail")
    p_term.add_argument("--project", default=".")

    p_hist = sub.add_parser("history", help="Print the local Given Prompt -> Modified Prompt history log")
    p_hist.add_argument("--project", default=".")

    p_prof = sub.add_parser("profile", help="Show the auto-updated multi-role profile")
    p_prof.add_argument("--project", default=".")

    p_rev = sub.add_parser("review", help="Run Senior Architect critical review against a project")
    p_rev.add_argument("--project", default=".")
    p_rev.add_argument("--prompt", required=True)
    p_rev.add_argument("--role", default="general")

    return parser


def main(argv: list[str] | None = None) -> int:
    """Execute CLI subcommand and return POSIX exit code."""
    args = build_parser().parse_args(argv)

    if args.command == "init-role":
        path = init_role_anchor(
            Path(args.project),
            args.role,
            goal=args.goal,
            mode=args.mode,
            target_file=args.target_file,
        )
        print(f"Updated managed block in {path} and synced .prompt-translator/profile.json")
        return 0

    if args.command == "translate":
        spec = translate_prompt(
            args.prompt,
            role=args.role,
            mode=args.mode,
            project_dir=Path(args.project),
            log_history=not args.no_log,
        )
        print(json.dumps(spec.to_dict(), indent=2) if args.as_json else format_spec_markdown(spec))
        return 0

    if args.command == "learn-term":
        path = add_custom_term(Path(args.project), args.raw, args.pro, guardrail=args.guardrail)
        print(f"Saved custom term mapping to {path}")
        return 0

    if args.command == "history":
        hist_path = Path(args.project) / STATE_DIR_NAME / HISTORY_FILENAME
        if not hist_path.exists():
            print("No prompt history recorded yet.")
        else:
            print(hist_path.read_text(encoding="utf-8"))
        return 0

    if args.command == "profile":
        print(json.dumps(load_profile(Path(args.project)), indent=2))
        return 0

    if args.command == "review":
        review = review_prompt(Path(args.project), args.prompt, role=args.role)
        print(json.dumps(review.to_dict(), indent=2))
        return 0

    return 1
