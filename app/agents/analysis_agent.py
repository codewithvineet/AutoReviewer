"""
analysis_agent.py — sends a PR diff to the LLM and gets back a structured
static code review as JSON. This IS an LLM call (unlike github_tool.py).
"""

import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are a meticulous senior software engineer performing a code review.
You will be given a pull request's title, description, and diff.

Carefully review the diff and return ONLY a JSON object with this exact structure,
and nothing else (no markdown formatting, no explanation text outside the JSON):

{
  "bugs": [
    {"file": "filename", "description": "what's wrong", "severity": "low|medium|high"}
  ],
  "style_issues": [
    {"file": "filename", "description": "what's wrong"}
  ],
  "security_concerns": [
    {"file": "filename", "description": "what's wrong"}
  ],
  "missing_tests": [
    {"file": "filename", "description": "what scenario isn't covered by tests"}
  ]
}

If a category has no findings, return an empty list for it. Be specific and reference
line-level details from the diff where possible. Do not invent issues that aren't
actually present in the diff.
"""


def analyze_diff(pr_data: dict) -> dict:
    """
    Send the PR's diff to the LLM and return a structured static review.

    Args:
        pr_data: the dict returned by github_tool.get_pr_diff()

    Returns:
        A dict matching the schema described in SYSTEM_PROMPT.
    """
    diff_text = ""
    for f in pr_data["files"]:
        diff_text += f"\n--- File: {f['filename']} (status: {f['status']}) ---\n"
        diff_text += f.get("patch") or "(no patch available)"
        diff_text += "\n"

    user_prompt = (
        f"PR Title: {pr_data['title']}\n"
        f"PR Description: {pr_data['body']}\n\n"
        f"Diff:\n{diff_text}"
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )

    raw_output = response.choices[0].message.content
    return json.loads(raw_output)