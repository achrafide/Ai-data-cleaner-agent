# app/agent/loop.py

import pandas as pd
from app.utils.logger import log_action, log_error
from app.utils.profiler import profile_dataset
from app.agent.reasoning import think
from app.agent.validator import validate_action
from app.agent.executor import execute_tool
from app.utils.monitor import Monitor
from app.tools.registry import get_tools


# def run_agent(df, max_iterations=8):
#     monitor = Monitor()
#     allowed_tools = get_tools()

#     # Log initial state
#     log_action("START", "Agent execution started", {})
#     log_action("LOAD", f"Dataset loaded", {"shape": df.shape, "columns": df.columns.tolist()})

#     for i in range(max_iterations):
#         try:
#             # Log iteration start
#             log_action("LOOP_START", f"Iteration {i+1}", {})

#             # 🔍 1. Perception: Profile the CURRENT DataFrame
#             profile = profile_dataset(df)
#             log_action("PROFILE", "Dataset profiled", {
#                 "missing_values": profile.get("missing_values"),
#                 "data_types": profile.get("data_types"),
#                 "duplicate_rows": profile.get("duplicate_rows")
#             })

#             # 🧠 2. Reasoning: Get decision from LLM
#             decision = think(profile)
#             log_action("THINK", "Decision made", decision)

            
#             # 🛑 Stop condition with VERIFICATION
#             if decision.get("action") == "done":
#                 # Verify data is actually clean before exiting
#                 final_profile = profile_dataset(df)
#                 if final_profile.get("duplicate_rows", 0) > 0:
#                     log_error({"step": "PREMATURE_DONE"}, 
#                             f"Agent said 'done' but {final_profile['duplicate_rows']} duplicates remain!")
#                     monitor.increment_errors()
#                     continue  # Force another iteration
                
#                 if sum(final_profile.get("missing_values", {}).values()) > 0:
#                     log_error({"step": "PREMATURE_DONE"}, 
#                             f"Agent said 'done' but missing values remain!")
#                     monitor.increment_errors()
#                     continue  # Force another iteration
                
#                 log_action("STOP", "Data verified clean, exiting", {})
#                 break
#             # 🛡️ 3. Validation: Check if decision is safe
#             is_valid, message = validate_action(df, decision, allowed_tools)

#             if not is_valid:
#                 log_error({"step": "VALIDATION"}, message)
#                 monitor.increment_errors()

#                 if monitor.should_stop():
#                     log_error({"step": "MONITOR"}, "Too many errors, stopping loop")
#                     break

#                 continue

#             # ⚡ 4. Execution: Apply the tool AND capture updated DataFrame
#             df_before = df.copy()  # For comparison
#             df = execute_tool(df, decision)  # ← CRITICAL: Capture updated df!

#             # Log execution success
#             log_action("ACT", "Tool executed successfully", decision)

#             # 🔍 5. Verification: Did the tool actually change anything?
#             profile_after = profile_dataset(df)
            
#             # Check if missing values decreased
#             missing_before = profile.get("missing_values", {})
#             missing_after = profile_after.get("missing_values", {})
            
#             if missing_before == missing_after and profile.get("duplicate_rows") == profile_after.get("duplicate_rows"):
#                 log_error(
#                     {"step": "NO_CHANGE"}, 
#                     f"Tool '{decision.get('action')}' did not change the data. Possible causes: tool failed, wrong parameters, or data already clean."
#                 )
#                 monitor.increment_errors()  # Optional: count no-change as error

#             # Optional: Log the effect for debugging
#             log_action("VERIFY", "Post-execution profile", {
#                 "missing_values": missing_after,
#                 "duplicate_rows": profile_after.get("duplicate_rows")
#             })

#         except Exception as e:
#             log_error({"step": "LOOP_EXCEPTION"}, str(e))
#             monitor.increment_errors()

#             if monitor.should_stop():
#                 log_error({"step": "MONITOR"}, "Too many errors, stopping loop")
#                 break

#     # Final save
#     log_action("SAVE", "Cleaned dataset saved", {"final_shape": df.shape})
    
#     return df
def run_agent(df, max_iterations=5):
    monitor = Monitor()
    allowed_tools = get_tools()

    # Log initial state
    log_action("START", "Agent execution started", {})
    log_action("LOAD", f"Dataset loaded", {"shape": df.shape, "columns": df.columns.tolist()})

    # 🔴 PRE-PROCESS: Remove duplicates BEFORE agent loop
    initial_duplicates = df.duplicated().sum()
    if initial_duplicates > 0:
        log_action("PRE_PROCESS", f"Found {initial_duplicates} duplicates, removing first", {})
        df = df.drop_duplicates()
        log_action("PRE_PROCESS", f"Duplicates removed. New shape: {df.shape}", {})

    for i in range(max_iterations):
        try:
            log_action("LOOP_START", f"Iteration {i+1}", {})

            # 🔍 1. Perception
            profile = profile_dataset(df)
            log_action("PROFILE", "Dataset profiled", {
                "missing_values": profile.get("missing_values"),
                "data_types": profile.get("data_types"),
                "duplicate_rows": profile.get("duplicate_rows")
            })

            # 🧠 2. Reasoning
            decision = think(profile)
            log_action("THINK", "Decision made", decision)

            # 🛑 Stop condition
            if decision.get("action") == "done":
                # Verify data is actually clean
                if profile.get("duplicate_rows", 0) > 0:
                    log_error({"step": "PREMATURE_DONE"}, 
                              f"Agent said 'done' but {profile['duplicate_rows']} duplicates remain!")
                    monitor.increment_errors()
                    if monitor.should_stop():
                        break
                    continue  # Force another iteration
                
                if sum(profile.get("missing_values", {}).values()) > 0:
                    log_error({"step": "PREMATURE_DONE"}, 
                              f"Agent said 'done' but missing values remain!")
                    monitor.increment_errors()
                    if monitor.should_stop():
                        break
                    continue  # Force another iteration
                
                log_action("STOP", "Data verified clean, exiting", {})
                break

            # 🛡️ 3. Validation
            is_valid, message = validate_action(df, decision, allowed_tools)

            if not is_valid:
                log_error({"step": "VALIDATION"}, message)
                monitor.increment_errors()

                if monitor.should_stop():
                    log_error({"step": "MONITOR"}, "Too many errors, stopping loop")
                    break

                continue

            # ⚡ 4. Execution
            df = execute_tool(df, decision)
            log_action("ACT", "Tool executed successfully", decision)

            # 🔍 5. Verification
            profile_after = profile_dataset(df)
            if profile.get("missing_values") == profile_after.get("missing_values"):
                log_error({"step": "NO_CHANGE"}, 
                          f"Tool '{decision.get('action')}' did not change the data.")

        except Exception as e:
            log_error({"step": "LOOP_EXCEPTION"}, str(e))
            monitor.increment_errors()

            if monitor.should_stop():
                break

    # Final save
    log_action("SAVE", "Cleaned dataset saved", {"final_shape": df.shape})
    
    return df