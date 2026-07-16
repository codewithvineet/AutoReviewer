"""
streamlit_app.py — Phase 6 dashboard.
A simple web UI to run AutoReviewer live: enter a repo, click a button,
watch the agent's reasoning trace unfold, and see the before/after diff.

Run with:  uv run streamlit run dashboard/streamlit_app.py
"""

import time
import difflib
import sys
import os

# Allow importing from the project root (app/) when Streamlit runs this
# file directly from the dashboard/ folder.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from app.tools.test_runner_tool import clone_repo
from app.tools.file_tool import read_source_files
from app.verification_loop import run_verification_loop
from app.storage import init_db, save_verification_run
from app.tools.github_tool import post_pr_comment, open_fix_pr
from app.report_formatter import build_report

st.set_page_config(page_title="AutoReviewer", page_icon="🤖", layout="wide")
st.title("🤖 AutoReviewer")
st.caption("An autonomous code review & bug-fix agent. Give it a repo — it reviews, "
           "tests, diagnoses, fixes, and verifies, on its own.")

init_db()

with st.sidebar:
    st.header("Configuration")
    repo_full_name = st.text_input("Repo (username/repo)", value="codewithvineet/demo-buggy-inventory")
    branch = st.text_input("Branch", value="main")
    max_retries = st.slider("Max fix attempts", 1, 5, 3)

    st.divider()
    st.subheader("GitHub actions (optional)")
    st.caption("These make REAL changes to your GitHub repo — enable only when you want that.")
    do_comment = st.checkbox("Post report as a PR comment")
    pr_number = None
    if do_comment:
        pr_number = st.number_input("PR number to comment on", min_value=1, value=1, step=1)
    do_open_pr = st.checkbox("Open a new PR with the fix")

    run_clicked = st.button("🚀 Run AutoReviewer", type="primary", use_container_width=True)

if run_clicked:
    repo_clone_url = f"https://github.com/{repo_full_name}.git"

    try:
        with st.status("Cloning repository...", expanded=True) as status:
            st.write(f"Cloning `{repo_clone_url}` (branch: `{branch}`)...")
            local_path = clone_repo(repo_clone_url, ref=branch)
            original_files = read_source_files(local_path)
            status.update(label="Repository cloned ✓", state="running")

            status.update(label="Running verification loop (this calls Groq + Docker, may take a bit)...", state="running")
            result = run_verification_loop(local_path, max_retries=max_retries, log_fn=st.write)
            save_verification_run(repo_clone_url, branch, result)

            status.update(label=f"Done — final status: {result['final_status']}", state="complete")

    except Exception as e:
        st.error(f"Something went wrong: {e}")
        st.stop()

    # --- Final status banner ---
    if result["final_status"] == "fixed":
        st.success("✅ All bugs fixed and verified!")
    elif result["final_status"] == "already_passing":
        st.info("ℹ️ No bugs found — all tests were already passing.")
    else:
        st.warning("⚠️ Some tests are still failing after the max number of attempts.")

    # --- Report ---
    report = build_report(result)
    st.subheader("📋 Report")
    st.markdown(report)

    # --- Per-attempt reasoning trace ---
    if result["attempts"]:
        st.subheader("🔍 Reasoning Trace")
        for attempt in result["attempts"]:
            icon = "✅" if attempt["passed"] else "❌"
            with st.expander(f"Attempt {attempt['attempt_number']} — {icon}", expanded=True):
                st.write("**Files changed:**", ", ".join(attempt["fixed_files"]))
                diagnoses = attempt.get("diagnosis", {}).get("diagnoses", [])
                if diagnoses:
                    st.write("**Diagnosed root causes:**")
                    for d in diagnoses:
                        st.markdown(f"- **{d.get('function_name', '?')}**: {d.get('root_cause', '')}")
                if not attempt["passed"]:
                    st.write("**Still failing:**", ", ".join(attempt["failing_tests"]))

    # --- Diff view (before vs after) ---
    if result["attempts"]:
        st.subheader("📝 Code Diff (before → after)")
        fixed_files = read_source_files(result["final_repo_path"])
        any_diff_shown = False
        for path, fixed_content in fixed_files.items():
            original_content = original_files.get(path, "")
            if original_content != fixed_content:
                any_diff_shown = True
                diff_lines = difflib.unified_diff(
                    original_content.splitlines(keepends=True),
                    fixed_content.splitlines(keepends=True),
                    fromfile=f"before/{path}",
                    tofile=f"after/{path}",
                )
                st.code("".join(diff_lines), language="diff")
        if not any_diff_shown:
            st.caption("No file differences to show.")

    # --- GitHub actions ---
    if do_comment or do_open_pr:
        st.subheader("🔗 GitHub Actions")
        if do_comment:
            try:
                post_pr_comment(repo_full_name, int(pr_number), report)
                st.success(f"Posted comment on PR #{pr_number}")
            except Exception as e:
                st.error(f"Could not post comment: {e}")

        if do_open_pr:
            if not result["attempts"]:
                st.caption("No fix was generated — nothing to open a PR for.")
            else:
                try:
                    fixed_files = read_source_files(result["final_repo_path"])
                    branch_name = f"autoreviewer-fix-{int(time.time())}"
                    pr_url = open_fix_pr(
                        repo_full_name=repo_full_name,
                        base_branch=branch,
                        fixed_files=fixed_files,
                        branch_name=branch_name,
                        pr_title="fix: AutoReviewer automated bug fixes",
                        pr_body=report,
                    )
                    st.success("Opened a new PR with the fix!")
                    st.link_button("View PR on GitHub", pr_url)
                except Exception as e:
                    st.error(f"Could not open fix PR: {e}")