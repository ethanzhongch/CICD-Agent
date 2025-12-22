"""
Prompts related to the Release Management workflow.
"""

# The main instruction template for the release agent.
# Using placeholders {version}, {branch}, and {report_filename} for dynamic injection.
RELEASE_TASK_TEMPLATE = """
Please perform a release check for version {version} on branch {branch}.

### Execution Plan:
1. Check crashes (Tools: check_crashes).
2. Run performance test (Tools: run_performance_test).
3. Build the APK (Tools: build_apk / shell).
4. Run audit (Tools: run_audit).
5. Finally, write a summary report to a file named '{report_filename}'.

### Report Requirements:
Generate a professional Release Report in Markdown format.
The report MUST include the following sections:
- **Executive Summary**: The final GO/NO-GO decision.
- **Test Metrics Table**: A structured table showing Crash Rate, Average FPS, and Peak Memory.
- **Security Audit**: Summary of vulnerabilities found.
- **Build Information**: The branch name and output APK path.
- **Sign-off**: A placeholder for the release manager's signature.
"""
