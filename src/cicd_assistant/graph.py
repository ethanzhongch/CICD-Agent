# src/cicd_assistant/graph.py

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition

from src.cicd_assistant.llms.llm import build_default_llm
from src.cicd_assistant.state import AgentState
from src.cicd_assistant.tools.android_audit import run_real_audit
from src.cicd_assistant.tools.android_build import run_real_build
from src.cicd_assistant.tools.android_perf import run_real_performance_test
# --- Tool Imports ---
from src.cicd_assistant.tools.filesystem import write_report_to_file
from src.cicd_assistant.tools.mocks import check_crashes

# 1. Initialize the LLM
# Retrieves the configured ChatOllama instance (e.g., Qwen/Llama).
llm = build_default_llm()

# 2. Configure Tools
# Define the list of tools available to the Agent.
tools = [
    run_real_build,  # 1. Real Gradle Build (New)
    run_real_audit,  # 2. Real Androguard Audit
    run_real_performance_test,  # 3. Real ADB Performance Test
    check_crashes,  # 4. Mock Crash Check (Can be updated later)
    write_report_to_file  # 5. Report Generator
]

# Bind tools to the LLM so it knows their schemas (names, arguments, descriptions).
llm_with_tools = llm.bind_tools(tools)

# 3. Define Nodes

def reasoner(state: AgentState):
    """
    The Reasoner Node (The Brain).
    It invokes the LLM with the current message history.
    The output will be either a text response or a tool call request.
    """
    # Invoking the LLM with bound tools
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

# 4. Build the Graph
builder = StateGraph(AgentState)

# Add Nodes
builder.add_node("reasoner", reasoner)
builder.add_node("tools", ToolNode(tools))

# Add Edges (Control Flow)
# Entry point -> Reasoner
builder.add_edge(START, "reasoner")

# Conditional Edge:
# Check if the LLM requested a tool call.
# - If YES -> route to "tools"
# - If NO  -> route to END (Workflow finishes)
# 'tools_condition' is a prebuilt LangGraph function that handles this logic.
builder.add_conditional_edges(
    "reasoner",
    tools_condition,
)

# Loop back:
# After a tool executes, return results to the reasoner so the Agent can process the output.
builder.add_edge("tools", "reasoner")

# 5. Compile the Graph
memory = MemorySaver()

# 'interrupt_before=["tools"]' enables Human-in-the-Loop mode.
# The graph will pause before executing ANY tool, waiting for user approval.
graph = builder.compile(
    checkpointer=memory,
    interrupt_before=["tools"]
)