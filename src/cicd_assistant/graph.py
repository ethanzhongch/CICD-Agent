from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from src.cicd_assistant.state import AgentState
from src.cicd_assistant.tools.filesystem import write_report_to_file
from src.cicd_assistant.tools.mocks import (
    check_crashes,
    run_performance_test,
    build_apk,
    run_audit
)
from src.cicd_assistant.llms.llm import build_default_llm

# 1. Initialize the LLM using our configuration
# We use the helper function we created earlier to get the configured ChatOllama instance.
llm = build_default_llm()

# 2. Bind Tools to the LLM
# This gives the LLM the ability to "see" and "call" these functions.
tools = [check_crashes, run_performance_test, build_apk, run_audit, write_report_to_file]
llm_with_tools = llm.bind_tools(tools)

# 3. Define the Nodes
def reasoner(state: AgentState):
    """
    The Brain Node:
    It takes the current state (messages), sends them to the LLM,
    and returns the LLM's response (which might be a tool call or a final answer).
    """
    # Simply invoke the LLM with the message history
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

# 4. Build the Graph
builder = StateGraph(AgentState)

# Add Nodes
# 'reasoner': The LLM thinking process
# 'tools': The execution environment for the tools (provided by LangGraph)
builder.add_node("reasoner", reasoner)
builder.add_node("tools", ToolNode(tools))

# Add Edges (The Flow)
# Start -> Reasoner
builder.add_edge(START, "reasoner")

# Conditional Edge:
# After the 'reasoner' node, LangGraph checks if the LLM wants to call a tool.
# - If YES (tool_calls exists) -> go to "tools"
# - If NO (it's a text response) -> go to END
builder.add_conditional_edges(
    "reasoner",
    tools_condition,
)

# Loop back:
# After a tool runs, the result goes back to the 'reasoner' so the LLM can see the output.
builder.add_edge("tools", "reasoner")

# 5. Setup Memory
memory = MemorySaver()

# Compile the Graph
graph = builder.compile(
    checkpointer=memory,
    interrupt_before=["tools"]
)