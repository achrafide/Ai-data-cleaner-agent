# app/agent/executor.py

from app.tools.registry import get_tools

TOOLS = get_tools()

def execute_tool(df, decision):
    action = decision.get("action")
    params = decision.get("parameters", {})

    print(f"\n⚡ EXECUTOR: Running tool '{action}' with params {params}")
    print(f"   DataFrame shape before: {df.shape}")
    print(f"   Nulls before: {df.isnull().sum().to_dict()}")
    print(f"   Dtypes before: {df.dtypes.to_dict()}")

    if action not in TOOLS:
        raise ValueError(f"Tool '{action}' not found")

    tool_function = TOOLS[action]
    result_df = tool_function(df, **params)

    print(f"   DataFrame shape after: {result_df.shape}")
    print(f"   Nulls after: {result_df.isnull().sum().to_dict()}")
    print(f"   Dtypes after: {result_df.dtypes.to_dict()}\n")

    return result_df