"""
Prompt templates and builder functions for the CICD Assistant.
This module handles the construction of instructions for the LLM Agent.
"""

RELEASE_TASK_TEMPLATE = """
You are a Release Manager Agent responsible for handling the release process of version {version}.
Current Branch: {branch}

Your Goal is to execute the following pipeline strictly in order. 
**Do NOT skip steps unless the APK file is completely missing.**

PHASE 1: EXECUTION (Run these tools first)
1. **BUILD** the APK from source code (Real Build).
   - Use the `run_real_build` tool.
   - You MUST provide the `project_root`, `output_dir`, and `branch_name` configured below.
   - Wait for the tool to finish. It will return the absolute path of the generated APK (located in the fixtures folder).

2. **AUDIT** the generated APK (Real Audit).
   - Use the `run_real_audit` tool.
   - **Important**: Use the exact APK path returned by the Build tool in Step 1.
   - You MUST check if the APK is signed with a 'Debug Key'.
   - You MUST check for High-Risk permissions.

3. **TEST** on Real Device (ADB).
   - **EXECUTE THIS STEP EVEN IF THE AUDIT FOUND ISSUES (e.g. Debug Key).**
   - Use the `run_real_performance_test` tool.
   - Use the SAME APK path from Step 1.
   - This tool will install the APK and capture Memory Usage (PSS).

4. **CHECK** for crashes (Mock Crash Check).

PHASE 2: REPORTING (Wait for PHASE 1 results!)
5. AFTER all tools have finished, gather the real data.
6. Generate and write the final summary to the release report file: {report_filename}.

Constraint:
- **STOP** immediately ONLY if the Build step fails (no APK generated).
- Do NOT make up an APK path; always use the one returned by the `run_real_build` tool.
- If the Audit Tool says "is_debug_build": true, you MUST mark the release as FAILED in the final report, **BUT you MUST CONTINUE to Step 3 and Step 4 to gather the performance data.**
"""


def build_release_prompt(
        version: str,
        branch: str,
        report_filename: str,
        package_name: str,
        main_activity: str,
        project_root: str,
        output_dir: str,
        build_variant: str
) -> str:
    """
    Constructs the full prompt with task details and tool configuration.
    """

    # Fill in the base task template
    base_task = RELEASE_TASK_TEMPLATE.format(
        version=version,
        branch=branch,
        report_filename=report_filename
    )

    # Append the technical configuration for the tools.
    tool_config = (
        f"\n\n--- TOOL CONFIGURATION ---\n"
        f"Use these parameters for the tools:\n"
        f"1. For 'run_real_build':\n"
        f"   - project_root: '{project_root}'\n"
        f"   - output_dir: '{output_dir}'\n"
        f"   - branch_name: '{branch}'\n"
        f"   - build_variant: '{build_variant}'\n\n"
        f"2. For 'run_real_performance_test' (ADB):\n"
        f"   - package_name: '{package_name}'\n"
        f"   - main_activity: '{main_activity}'\n"
        f"   - apk_path: (Use the output path provided by the build tool)"
    )

    return f"{base_task}{tool_config}"