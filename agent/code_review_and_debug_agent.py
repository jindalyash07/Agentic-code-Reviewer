from typing import TypedDict, Sequence, Annotated
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
import difflib 

load_dotenv()

# ======================================
# GLOBAL STATE
# ======================================
code_content = ""  # will hold the code under review

# ======================================
# DEFINE AGENT STATE
# ======================================
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

# ======================================
# TOOLS
# ======================================
@tool
def load_code(filepath: str) -> str:
    """Loads the code from a given file path for analysis."""
    global code_content
    try:
        with open(filepath, "r",encoding="utf-8") as f:
            code_content = f.read()
        return f"✅ Code loaded successfully from {filepath}.\n\n---\n{code_content}\n---"
    except Exception as e:
        return f"❌ Error loading file: {e}"

@tool
def fix_code(corrected_code: str, filename: str = "unknown") -> str:
    """Show diff, ask to apply, and ask if user wants to save or continue editing."""
    global code_content

    diff = difflib.unified_diff(
        code_content.splitlines(),
        corrected_code.splitlines(),
        fromfile=f"original/{filename}",
        tofile=f"fixed/{filename}",
        lineterm=""
    )
    diff_text = "\n".join(diff)

    print("\n===== 🧠 PROPOSED CHANGES =====")
    print(diff_text if diff_text.strip() else "No visible code changes detected.")

    confirm = input("\n✅ Apply these changes? (y/n): ").strip().lower()
    if confirm != "y":
        return "❌ Changes discarded."

    # Apply in memory only
    code_content = corrected_code.strip()
    print("\n✅ Changes applied in memory (not saved yet).")

    # Ask next step
    next_action = input("\nWould you like to make any other changes before saving? (y/n): ").strip().lower()
    if next_action == "y":
        return "🔁 Waiting for further edits."
    else:
        fixed_filename = f"fixed_{os.path.basename(filename)}"
        with open(fixed_filename, "w", encoding="utf-8") as f:
            f.write(code_content)
        return f"💾 File saved as {fixed_filename}"


tools = [load_code, fix_code]

# ======================================
# LLM + TOOL BINDING
# ======================================
llm = ChatOpenAI(model="gpt-4o-mini").bind_tools(tools)

# ======================================
# AGENT NODE
# ======================================
def my_agent(state: AgentState) -> AgentState:
    system_prompt = SystemMessage(content=f"""
You are a Code Review & Debug Agent.
You can use tools to:
- Load code from a file (load_code)
- Suggest fixes or improvements (fix_code)

The current code under review is:

{code_content}

If the user asks to analyze, fix, or improve, use the tools as needed.
When calling tools, always use the exact parameter names:
- 'corrected_code' for the fixed code text
- 'file_path' for the Python file path
Do not include '=' in parameter names.
Stop when the user says done/exit/satisfied.
""")

    if not state["messages"]:
        user_input = input("\n🧩 What file do you want me to review (provide path)? ")
        user_message = HumanMessage(content=f"Please review the code at {user_input}")
    else:
        user_input = input("\n💬 Your instruction: ")
        user_message = HumanMessage(content=user_input)

    all_messages = [system_prompt] + list(state["messages"]) + [user_message]
    response = llm.invoke(all_messages)

    print(f"\n🤖 Agent: {response.content}")

    if hasattr(response, "tool_calls") and response.tool_calls:
        for tool_call in response.tool_calls:
            print(f"🔧 Using tool: {tool_call['name']}")

    return {"messages": list(state["messages"]) + [user_message, response]}

# ======================================
# CONTINUATION LOGIC
# ======================================
def should_continue(state: AgentState) -> str:
    messages = state["messages"]
    if not messages:
        return "continue"

    # check user exit intent
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            text = msg.content.lower()
            if any(k in text for k in ["done", "exit", "stop", "quit", "satisfied"]):
                print("\n👋 User is satisfied. Ending review.")
                return "end"

    # check if save succeeded
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage) and "saved" in msg.content.lower():
            print("\n💾 Code saved successfully. Ending review.")
            return "end"

    return "continue"

# ======================================
# GRAPH DEFINITION
# ======================================
graph = StateGraph(AgentState)
graph.add_node("agent", my_agent)
graph.add_node("tools", ToolNode(tools))

graph.set_entry_point("agent")
graph.add_edge("agent", "tools")
graph.add_conditional_edges("tools", should_continue, {"continue": "agent", "end": END})

app = graph.compile()

# ======================================
# PRINT HELPERS
# ======================================
def print_messages(messages):
    if not messages:
        return
    for msg in messages[-3:]:
        if isinstance(msg, ToolMessage):
            print(f"\n🧰 TOOL RESULT: {msg.content}")
        elif isinstance(msg, HumanMessage):
            print(f"\n👤 You: {msg.content}")
        elif isinstance(msg, SystemMessage):
            continue  # skip repeating system prompt
        else:
            print(f"\n🤖 Agent: {msg.content}")
# ======================================
# RUN APP
# ======================================
def run_agent():
    print("\n===== 🤖 CODE REVIEW & DEBUG AGENT =====")
    state = {"messages": []}
    for step in app.stream(state, stream_mode="values"):
        if "messages" in step:
            print_messages(step["messages"])
    print("\n===== ✅ REVIEW SESSION ENDED =====")

if __name__ == "__main__":
    run_agent()
