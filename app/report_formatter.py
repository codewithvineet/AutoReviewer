"""
report_formatter.py — builds a human-readable markdown report from a
verification loop result.

DESIGN DECISION: this is a deterministic template, NOT an LLM call. The
report needs to state FACTS about what actually happened (which tests
failed, how many attempts, which files changed) — letting an LLM freely
rephrase this risks it subtly misreporting something. We already captured
the LLM's own reasoning (root causes) during diagnosis, so we just quote
that verbatim here rather than re-summarizing it.
"""


def build_report(loop_result: dict) -> str:
    """
    Args:
        loop_result: the dict returned by verification_loop.run_verification_loop()

    Returns:
        A markdown-formatted report string, ready to post as a PR comment.
    """
    status = loop_result["final_status"]
    attempts = loop_result["attempts"]

    lines = ["## 🤖 AutoReviewer Report\n"]

    if status == "already_passing":
        lines.append("✅ All tests were already passing — no fix needed.\n")
        return "\n".join(lines)

    if status == "fixed":
        lines.append(f"✅ **All tests passing** after {len(attempts)} attempt(s).\n")
    else:
        lines.append(
            f"⚠️ **Unresolved** after {len(attempts)} attempt(s) — "
            f"some tests are still failing. Manual review needed.\n"
        )

    for attempt in attempts:
        lines.append(f"### Attempt {attempt['attempt_number']}")
        lines.append(f"- Files changed: `{', '.join(attempt['fixed_files'])}`")
        lines.append(f"- Result: {'✅ passed' if attempt['passed'] else '❌ still failing'}")

        if not attempt["passed"] and attempt["failing_tests"]:
            lines.append(f"- Still failing: `{', '.join(attempt['failing_tests'])}`")

        diagnoses = attempt.get("diagnosis", {}).get("diagnoses", [])
        if diagnoses:
            lines.append("- Diagnosed root causes:")
            for d in diagnoses:
                lines.append(f"  - **{d.get('function_name', 'unknown')}**: {d.get('root_cause', '')}")

        lines.append("")  # blank line between attempts

    lines.append("---")
    lines.append("*This review was generated automatically by AutoReviewer — "
                  "an agentic code review & bug-fix system.*")

    return "\n".join(lines)