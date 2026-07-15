"""
fix_agent.py — generates an actual code fix based on the diagnosis.

DESIGN DECISION #1: instead of asking the LLM for a unified diff (patch
format), we ask it to return the COMPLETE corrected file content for each
affected file. LLM-generated diffs frequently have line-number/context
mismatches that fail to apply cleanly — a full-file rewrite is simpler and
far more reliable for files of this size, and is a legitimate, commonly
used approach in real coding agents.

DESIGN DECISION #2: instead of JSON mode, we use a plain-text delimiter
format (<<<FILE: ...>>> ... <<<END FILE>>>). Early testing showed that
asking the model to embed an entire Python file — full of triple-quoted
docstrings and newlines — as an escaped JSON string caused the model to
produce malformed output (it got confused escaping the nested quotes and
returned garbage instead of clean file content). A delimiter format sidesteps
JSON escaping entirely, since the code is returned as plain text, not as
a string value inside a JSON object. This is documented in memory.md.
"""

import os
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are a senior software engineer fixing bugs based on a diagnosis.
You will be given:
1. A diagnosis describing specific bugs and their root causes
2. The full CURRENT source code of the affected file(s)

Fix ONLY the specific bugs described in the diagnosis. Do not:
- Refactor unrelated code
- Change function signatures
- Remove docstrings or comments (you may update a comment if it specifically
  describes the bug you just fixed)
- Add new features not related to the fix

For each file that needs changes, output it in EXACTLY this format:

<<<FILE: path/to/file.py>>>
...the COMPLETE corrected file content, from the very first line (including
the module docstring) to the very last line...
<<<END FILE>>>

Rules:
- You may include multiple <<<FILE: ...>>> blocks if multiple files need changes.
- Do NOT wrap the file content in markdown code fences (no ```python).
- Do NOT include any explanation, commentary, or extra text before, between,
  or after the <<<FILE>>> blocks — output ONLY the blocks themselves.
- Never abbreviate or truncate the file — always write it out in full.
"""


def parse_fix_response(raw_text: str) -> dict:
    """
    Parse the model's <<<FILE: ...>>> ... <<<END FILE>>> delimited output
    into a structured dict. Defensively strips markdown fences in case the
    model adds them anyway.
    """
    pattern = r"<<<FILE:\s*(.+?)>>>\s*\n(.*?)<<<END FILE>>>"
    matches = re.findall(pattern, raw_text, re.DOTALL)

    fixes = []
    for file_path, content in matches:
        content = content.strip("\n")
        content = re.sub(r"^```(?:python)?\n", "", content)
        content = re.sub(r"\n```$", "", content)
        fixes.append({"file": file_path.strip(), "corrected_content": content})

    return {"fixes": fixes}


def generate_fix(diagnosis: dict, source_files: dict) -> dict:
    """
    Args:
        diagnosis: the dict returned by diagnosis_agent.diagnose_failures()
        source_files: the dict returned by file_tool.read_source_files()

    Returns:
        {"fixes": [{"file": "...", "corrected_content": "..."}, ...]}
    """
    import json  # local import, only needed to pretty-print the diagnosis into the prompt

    source_code_block = ""
    for path, content in source_files.items():
        source_code_block += f"\n--- {path} ---\n{content}\n"

    user_prompt = (
        f"Diagnosis:\n{json.dumps(diagnosis, indent=2)}\n\n"
        f"Current source code:\n{source_code_block}"
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.1,
        max_tokens=4096,
    )

    raw_output = response.choices[0].message.content
    result = parse_fix_response(raw_output)

    if not result["fixes"]:
        raise ValueError(
            "Fix Agent's response could not be parsed into any file blocks. "
            "The model may have replied with prose instead of the expected "
            f"<<<FILE: ...>>> format. Raw response was:\n{raw_output[:1000]}"
        )

    for file_fix in result["fixes"]:
        content = file_fix["corrected_content"]
        if len(content.strip()) < 20:
            raise ValueError(
                f"Fix Agent returned suspiciously short/empty content for "
                f"'{file_fix['file']}' ({len(content)} chars). This usually "
                f"means the response got truncated (hit the token limit) or "
                f"the model failed to generate real content. Raw response "
                f"was:\n{raw_output[:500]}"
            )

    return result