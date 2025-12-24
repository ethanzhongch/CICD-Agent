"""
Prompt templates and builder functions for the CICD Assistant.
This module handles the construction of instructions for the LLM Agent.
"""

RELEASE_TASK_TEMPLATE = """
You are a Release Manager Agent responsible for handling the release process of version {version}.
Current Branch: {branch}

Your Goal is to execute the following pipeline strictly in order:

PHASE 1: EXECUTION (Run these tools first)
1. Ensure the code compiles (Mock Build).
2. Check for code stability (Mock Crash Check).
3. Perform STATIC ANALYSIS on the APK (Real Audit).
   - You MUST check if the APK is signed with a 'Debug Key'.
   - You MUST check for High-Risk permissions.
4. Run performance test on REAL DEVICE (ADB).

PHASE 2: REPORTING (Wait for PHASE 1 results!)
5. AFTER all tools have finished, gather the real data.
6. Generate and write the final summary to the release report file: {report_filename}.

Constraint:
- Do NOT write the report until you have received the output from the performance test.
- **CRITICAL**: If the Audit Tool says "is_debug_build": true, you MUST mark the release as FAILED in the report.
- The report MUST include the APK file size, Target SDK version, and Memory Usage (PSS) from ADB.
"""


def build_release_prompt(
        version: str,
        branch: str,
        report_filename: str,
        package_name: str,
        main_activity: str,
        apk_path: str
) -> str:
    """
    Constructs the full prompt with task details and tool configuration.

    Args:
        version: The release version (e.g. 1.0.1)
        branch: The git branch
        report_filename: Where to save the report
        package_name: Android Package Name (e.g. com.example.app)
        main_activity: The Activity to launch (e.g. .MainActivity)
        apk_path: Absolute path to the APK file

    Returns:
        str: The complete formatted prompt string.
    """

    # Fill in the base task template
    base_task = RELEASE_TASK_TEMPLATE.format(
        version=version,
        branch=branch,
        report_filename=report_filename
    )

    # Append the technical configuration for the ADB tool.
    # This explicitly instructs the LLM on how to map variables to tool arguments.
    tool_config = (
        f"\n\n--- TOOL CONFIGURATION ---\n"
        f"When performing the performance test, you MUST use these parameters:\n"
        f"1. package_name: '{package_name}'\n"
        f"2. main_activity: '{main_activity}'\n"
        f"3. apk_path: '{apk_path}' (Install this before testing)"
    )

    return f"{base_task}{tool_config}"
