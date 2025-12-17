import operator
from typing import TypedDict, Annotated, List, Optional


class AgentState(TypedDict):
    """
    Represents the state of the Release Agent as it flows through the graph.
    """
    # --- Input Data ---
    branch: str  # The Git branch to release
    version: str  # The target version number (e.g., 1.0.1)

    # --- Check Results (Flags) ---
    crash_check_passed: bool  # Flag: Has the crash check passed?
    perf_check_passed: bool  # Flag: Has the performance test passed?
    audit_passed: bool  # Flag: Has the compliance audit passed?

    # --- Artifacts ---
    build_success: bool  # Flag: Was the build successful?
    apk_path: Optional[str]  # Path to the generated APK file
    report: Optional[str]  # The final summary report

    # --- LangGraph Core ---
    # The 'messages' key stores the chat history.
    # Annotated[List, operator.add] means new messages will be appended
    # to the existing list rather than overwriting it.
    messages: Annotated[List, operator.add]
