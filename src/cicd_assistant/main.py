# src/cicd_assistant/main.py

import os
import sys
from langchain_core.messages import HumanMessage

# Ensure the system path allows importing modules from src
sys.path.append(os.path.join(os.path.dirname(__file__), "../../"))

from src.cicd_assistant.graph import graph
from src.cicd_assistant.prompts import build_release_prompt

# Configure Thread ID to simulate a persistent conversation thread.
config = {"configurable": {"thread_id": "1"}}


def print_stream_events(events):
    """
    Helper function to parse and print stream events nicely.
    """
    for event in events:
        for key, value in event.items():
            print(f"\n👉 Node Reached: {key}")

            if "messages" in value and len(value["messages"]) > 0:
                last_msg = value["messages"][-1]
                msg_type = last_msg.type
                content = last_msg.content

                if msg_type == "ai":
                    if hasattr(last_msg, "tool_calls") and len(last_msg.tool_calls) > 0:
                        for tc in last_msg.tool_calls:
                            print(f"🤖 Agent calls tool: [ {tc['name']} ] args: {tc['args']}")
                    else:
                        print(f"🤖 Agent says: {content}")

                elif msg_type == "tool":
                    # Truncate long tool outputs (like build logs) for cleaner display
                    display_content = content[:500] + "..." if len(content) > 500 else content
                    print(f"🛠️ Tool Output: {display_content}")


def main():
    print("🚀 Starting CICD Agent (Real Build Mode)...")
    print("-" * 50)

    # 1. Define Variables
    target_version = "1.0.2"
    target_branch = "release/v1.0.2"
    report_file = "release_report.md"

    # --- [NEW] Build Variant Configuration ---
    # Options: "debug" or "release"
    # Note: Use "debug" to avoid signing issues unless you have configured
    # signingConfigs in your build.gradle for release builds.
    target_variant = "debug"

    # --- [CONFIGURATION] Real Android Paths ---
    # ⚠️ UPDATE THIS: The absolute path to your project
    android_project_root = "/Users/ethan/Desktop/Github/eChat"

    # Target App Details
    target_package = "com.ethan.easy"  # Update this if different
    target_activity = ".MainActivity"  # Update this if different

    # 2. Calculate Output Directory
    # We resolve 'src/fixtures' relative to this script location
    current_dir = os.path.dirname(os.path.abspath(__file__))
    fixtures_dir = os.path.normpath(os.path.join(current_dir, "..", "..", "src", "fixtures"))

    # 3. Validation
    if not os.path.exists(android_project_root):
        print(f"❌ CONFIG ERROR: Android Project not found at: {android_project_root}")
        print("   Please check the path in main.py")
        return

    print(f"📂 Project Source: {android_project_root}")
    print(f"📂 Artifact Output: {fixtures_dir}")
    print(f"⚙️  Build Variant: {target_variant}")

    # 4. Prepare Prompt
    # We pass project_root and output_dir. The agent handles the file passing logic.
    full_prompt = build_release_prompt(
        version=target_version,
        branch=target_branch,
        report_filename=report_file,
        package_name=target_package,
        main_activity=target_activity,
        project_root=android_project_root,  # Pass source path
        output_dir=fixtures_dir,  # Pass destination path
        build_variant=target_variant  # Pass the variant
    )

    # 5. Define Initial State
    initial_state = {
        "messages": [HumanMessage(content=full_prompt)]
    }

    # 6. Initial Run
    print("\n🔵 --- Initial Run ---")
    events = graph.stream(initial_state, config=config)
    print_stream_events(events)

    # 7. Human-in-the-Loop Interaction
    while True:
        snapshot = graph.get_state(config)

        # Check if workflow is finished
        if not snapshot.next:
            print("\n✅ Workflow Completed Successfully.")
            break

        print("\n" + "!" * 50)
        print("⏸️  PAUSED: Human Approval Required")
        print(f"Next Step: {snapshot.next}")
        print("!" * 50)

        user_input = input("\n👤 Do you approve this step? (yes/no): ").strip().lower()

        if user_input in ["y", "yes"]:
            print("\n🟢 Resuming Workflow...")
            # Resume execution
            events = graph.stream(None, config=config)
            print_stream_events(events)
        else:
            print("\n🔴 Operation Denied by User. Stopping.")
            break


if __name__ == "__main__":
    main()