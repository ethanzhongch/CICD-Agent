import os
from langchain_core.messages import HumanMessage

from src.cicd_assistant.graph import graph
from src.cicd_assistant.prompts import build_release_prompt

# Configure Thread ID to simulate a persistent conversation thread.
# In a real app, this ID would come from a user session or request.
config = {"configurable": {"thread_id": "1"}}


def print_stream_events(events):
    """
    Helper function to parse and print stream events nicely.
    It distinguishes between AI thoughts (calls) and Tool outputs.
    """
    for event in events:
        for key, value in event.items():
            print(f"\n👉 Node Reached: {key}")

            # Check if there are messages in the node output
            if "messages" in value and len(value["messages"]) > 0:
                last_msg = value["messages"][-1]
                msg_type = last_msg.type
                content = last_msg.content

                if msg_type == "ai":
                    # Check if the AI is calling tools (tool_calls)
                    if hasattr(last_msg, "tool_calls") and len(last_msg.tool_calls) > 0:
                        for tc in last_msg.tool_calls:
                            print(f"🤖 Agent calls tool: [ {tc['name']} ] args: {tc['args']}")
                    else:
                        print(f"🤖 Agent says: {content}")

                elif msg_type == "tool":
                    print(f"🛠️ Tool Output: {content}")


def main():
    print("🚀 Starting CICD Agent (Human-in-the-Loop Mode)...")
    print("-" * 50)

    # 1. Define Variables
    target_version = "1.0.1"
    target_branch = "release/v1.0.1"
    report_file = "release_report.md"

    # --- Configuration for Real Android Tools ---
    # Update these values to match your specific Android project.
    target_package = "com.ethan.easy"  # The package name of your App
    target_activity = ".MainActivity"  # The main entry activity to launch

    # --- APK Path Resolution ---
    # Robustly calculate the absolute path to ensure the APK is found
    # regardless of where the script is executed from.

    # 1. Get the directory where main.py is located (src/cicd_assistant)
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 2. Navigate up one level and into the fixtures directory
    # Logical path: .../src/cicd_assistant/../fixtures/app-{target_version}.apk
    apk_absolute_path = os.path.join(current_dir, "..", "fixtures", f"app-v{target_version}.apk")

    # 3. Normalize the path (resolves '..' to create a clean absolute path)
    apk_absolute_path = os.path.normpath(apk_absolute_path)

    # 4. Debug print to confirm the path is correct
    print(f"📂 APK Path Resolved: {apk_absolute_path}")

    # 2. Prepare Prompt
    # Use the builder function to construct the full instruction.
    # This injects the ADB configuration (package, activity, path) into the prompt.
    full_prompt = build_release_prompt(
        version=target_version,
        branch=target_branch,
        report_filename=report_file,
        package_name=target_package,
        main_activity=target_activity,
        apk_path=apk_absolute_path
    )

    # 3. Define Initial State
    initial_state = {
        "branch": target_branch,
        "version": target_version,
        "crash_check_passed": False,
        "perf_check_passed": False,
        "audit_passed": False,
        "build_success": False,
        "messages": [
            HumanMessage(content=full_prompt)
        ]
    }

    # 4. Initial Run
    # Pass the config so the graph uses the checkpointer (memory)
    print("\n🔵 --- Initial Run ---")
    events = graph.stream(initial_state, config=config)
    print_stream_events(events)

    # 5. Enter Interaction Loop
    # We loop to handle pauses (interrupts) and user approvals
    while True:
        # Get the current state snapshot from memory
        snapshot = graph.get_state(config)

        # If snapshot.next is empty, the workflow has finished completely
        if not snapshot.next:
            print("\n✅ Workflow Completed Successfully.")
            break

        # If next is not empty, we hit an interrupt (breakpoint)
        # Since we set interrupt_before=["tools"], it pauses before executing a tool
        print("\n" + "!" * 50)
        print("⏸️  PAUSED: Human Approval Required")
        print(f"Next Step: {snapshot.next}")
        print("!" * 50)

        # 6. Human Approval
        user_input = input("\n👤 Do you approve this step? (yes/no): ").strip().lower()

        if user_input in ["y", "yes"]:
            print("\n🟢 Resuming Workflow...")

            # Resume Workflow
            # Passing None as input tells LangGraph to resume from the suspended state
            events = graph.stream(None, config=config)
            print_stream_events(events)

        else:
            print("\n🔴 Operation Denied by User. Stopping.")
            break


if __name__ == "__main__":
    main()