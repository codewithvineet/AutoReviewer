"""
diagnosis_agent.py — reasons about WHY tests are failing, combining real
test output (from test_runner_tool) with the actual source code. This is
an LLM call — it produces a plain-English root-cause explanation per bug,
not a fix yet (that's fix_agent.py's job).
"""

import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are a senior debugging engineer. You will be given:
1. Real test output (including failing test names and their tracebacks)
2. The full current source code of the relevant file(s)

For EACH failing test, diagnose the root cause of the bug. Be precise —
reference the exact function and the exact line of logic that's wrong.

Return ONLY a JSON object with this exact structure, nothing else:

{
  "diagnoses": [
    {
      "test_name": "the failing test's full name",
      "file": "the source file containing the bug, e.g. src/inventory.py",
      "function_name": "the function containing the bug",
      "root_cause": "a clear, plain-English explanation of what's wrong and why the test fails"
    }
  ]
}
"""


def diagnose_failures(test_results: dict, source_files: dict) -> dict:
    """
    Args:
        test_results: the dict returned by test_runner_tool.run_tests_in_docker()
        source_files: the dict returned by file_tool.read_source_files()

    Returns:
        A dict matching the schema in SYSTEM_PROMPT.
    """
    source_code_block = ""
    for path, content in source_files.items():
        source_code_block += f"\n--- {path} ---\n{content}\n"

    user_prompt = (
        f"Failing tests: {test_results['failing_tests']}\n\n"
        f"Full test output (includes tracebacks):\n{test_results['stdout']}\n\n"
        f"Source code:\n{source_code_block}"
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
        max_tokens=2048,
    )

    raw_output = response.choices[0].message.content
    return json.loads(raw_output)