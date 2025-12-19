import sys
from langchain_core.messages import HumanMessage
from src.cicd_assistant.graph import graph


def main():
    print("🚀 Starting CICD Agent (Release Master)...")
    print("🎯 Scenario: A Release Manager asks to check 1.0.1 and build it.")
    print("-" * 50)

    # 1. Define the Initial State
    # We must provide initial values for the keys defined in AgentState.
    initial_state = {
        "branch": "release/v1.0.1",
        "version": "1.0.1",

        # Initialize flags as False
        "crash_check_passed": False,
        "perf_check_passed": False,
        "audit_passed": False,
        "build_success": False,
        "apk_path": None,
        "report": None,

        # The User's Command (Prompt)
        "messages": [
            HumanMessage(content=(
                "Please perform a release check for version 1.0.1 on branch release/v1.0.1. "
                "First check for crashes. If it looks good, run a performance test. "
                "Then build the APK and finally audit it."
            ))
        ]
    }

    # 2. Run the Graph (Stream)
    # stream() executes the graph node by node.
    try:
        for event in graph.stream(initial_state):
            for key, value in event.items():
                print(f"\n👉 Node Reached: {key}")

                # Extract the last message from the node's output
                if "messages" in value and len(value["messages"]) > 0:
                    last_msg = value["messages"][-1]

                    # Identify message type for clearer output
                    msg_type = last_msg.type
                    content = last_msg.content

                    if msg_type == "ai":
                        # If the AI wants to call tools, it's usually empty content but has tool_calls
                        if hasattr(last_msg, "tool_calls") and len(last_msg.tool_calls) > 0:
                            for tc in last_msg.tool_calls:
                                print(f"🤖 Agent calls tool: [ {tc['name']} ] args: {tc['args']}")
                        else:
                            print(f"🤖 Agent says: {content}")

                    elif msg_type == "tool":
                        print(f"🛠️ Tool Output: {content}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("💡 Hint: Make sure Ollama is running (`ollama serve`) and the model is pulled.")

    print("\n" + "-" * 50)
    print("✅ Workflow Finished.")


if __name__ == "__main__":
    main()