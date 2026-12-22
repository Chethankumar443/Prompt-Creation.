"""Golden evaluation suite & real latency benchmark for prompt-translator v1.1."""

from __future__ import annotations

import json
import statistics
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prompt_translator.memory import HISTORY_FILENAME, STATE_DIR_NAME, add_custom_term, load_profile
from prompt_translator.translator import init_role_anchor, translate_prompt


def main() -> int:
    results: list[tuple[str, bool, str]] = []

    # T1: Frontend & Motion Tier 1 translation
    s1 = translate_prompt("Add a smooth scroll reveal with frosted glass cards", role="Frontend & Motion")
    ok1 = (
        s1.triage_tier == "Tier 1 - Standard"
        and any("Glassmorphism" in t.pro for t in s1.terms_upgraded)
        and any("Scroll-Triggered Staggered Reveal" in t.pro for t in s1.terms_upgraded)
    )
    results.append(("T1_frontend_motion_tier1", ok1, f"terms={len(s1.terms_upgraded)}"))

    # T2: Backend Systems idempotency
    s2 = translate_prompt("Make sure webhook retries never double charge customers", role="Backend")
    ok2 = s2.triage_tier == "Tier 1 - Standard" and len(s2.terms_upgraded) >= 1
    results.append(("T2_backend_systems", ok2, f"terms={len(s2.terms_upgraded)}"))

    # T3: Tier 0 bypass latency
    t0 = time.perf_counter()
    s3 = translate_prompt("Change the button padding from 12px to 16px.", role="Frontend")
    t0_ms = (time.perf_counter() - t0) * 1000.0
    ok3 = s3.bypassed and s3.triage_tier == "Tier 0 - Bypass"
    results.append(("T3_tier0_bypass", ok3, f"bypass={s3.bypassed}, ms={t0_ms:.4f}"))

    # T4: Custom role-agnostic native translation
    s4 = translate_prompt("Write a crisp developer onboarding guide for our CLI tool", role="Technical Writer")
    ok4 = s4.triage_tier == "Tier 1 - Standard" and not s4.bypassed and "Technical Writer" in s4.refined_spec
    results.append(("T4_custom_role_agnostic", ok4, f"tier={s4.triage_tier}"))

    # T5: Tier 2 complex architecture clarifies (<= 3 questions)
    s5 = translate_prompt(
        "We need to redesign our checkout architecture and also migrate auth while solving funnel drop-off across mobile and web.",
        role="Fullstack",
        mode="Auto-Execute",
    )
    ok5 = (
        s5.triage_tier == "Tier 2 - Complex"
        and s5.requires_confirmation is True
        and 1 <= len(s5.clarifying_questions) <= 3
    )
    results.append(("T5_tier2_complex", ok5, f"questions={len(s5.clarifying_questions)}"))

    # T6: Idempotent non-destructive anchor injection + multi-role profile + prompt-history.md log
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        seed = "<!-- user-custom:start -->\nPRESERVE THIS\n<!-- user-custom:end -->\n"
        (root / "AGENTS.md").write_text(seed, encoding="utf-8")
        t_inj = time.perf_counter()
        init_role_anchor(root, "frontend, backend", mode="Auto-Execute", target_file="AGENTS.md")
        init_role_anchor(root, "fullstack", mode="Auto-Execute", target_file="AGENTS.md")
        inj_ms = (time.perf_counter() - t_inj) * 1000.0

        add_custom_term(root, "quick card", "Elevated Summary Card")
        _ = translate_prompt("Add a quick card with smooth scroll reveal", role="auto", project_dir=root)
        profile = load_profile(root)
        hist = (root / STATE_DIR_NAME / HISTORY_FILENAME).read_text(encoding="utf-8")
        agents_text = (root / "AGENTS.md").read_text(encoding="utf-8")

        ok6 = (
            seed in agents_text
            and agents_text.count("<!-- raw-prompt-translator:start -->") == 1
            and "fullstack" in profile["roles"]
            and "**Given Prompt:** Add a quick card with smooth scroll reveal" in hist
            and "**Modified Prompt:**" in hist
        )
        results.append(("T6_multi_role_memory_and_history", ok6, f"roles={profile['roles']}, inj_ms={inj_ms:.3f}"))

    # 500-run translation latency benchmark
    latencies: list[float] = []
    for _ in range(500):
        st = time.perf_counter()
        _ = translate_prompt("Add a smooth scroll reveal animation with frosted glass cards", role="Frontend & Motion")
        latencies.append((time.perf_counter() - st) * 1000.0)
    latencies.sort()

    passed = 0
    for name, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
        if ok:
            passed += 1

    bench = {
        "runs": 500,
        "p50_ms": round(statistics.median(latencies), 4),
        "p95_ms": round(latencies[int(len(latencies) * 0.95) - 1], 4),
        "mean_ms": round(statistics.mean(latencies), 4),
        "tier0_bypass_ms": round(t0_ms, 4),
        "anchor_idempotency_ms": round(inj_ms, 4),
    }
    print("\n--- Prompt-Translator v1.1 Latency Benchmark ---")
    print(json.dumps(bench, indent=2))
    print(f"\nSUMMARY: {passed}/{len(results)} golden evals passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
