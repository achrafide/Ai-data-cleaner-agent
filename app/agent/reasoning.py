# app/agent/reasoning.py

import json
from app.services.ollama_client import OllamaClient
from app.utils.logger import get_logger  # ← Import your logger

# Initialize logger for this module
logger = get_logger(__name__)  # ← Add this line

# Initialize your model (adjust if needed)
ollama_client = OllamaClient("http://localhost:11434")

SYSTEM_PROMPT = """
You are a Data Cleaning Agent with STRICT rules.

AVAILABLE TOOLS:
1. remove_duplicates() - Use when duplicate_rows > 0
2. convert_type(column, dtype) - Fix wrong data types
3. fill_nulls(column, method) - Fill missing values
4. drop_nulls(column) - Last resort only

MANDATORY PRIORITY (FOLLOW IN ORDER):
🔴 PRIORITY 1: If duplicate_rows > 0 → Call remove_duplicates() IMMEDIATELY
🟡 PRIORITY 2: Fix data types (object → int64/float64 for numeric columns)
🟢 PRIORITY 3: Fill missing values (mean for numeric, mode for categorical)

CRITICAL RULES:
- You CANNOT return {"action": "done"} if duplicate_rows > 0
- You CANNOT return {"action": "done"} if any missing_values > 0
- If you see duplicate_rows: 2 in the profile, your NEXT action MUST be remove_duplicates()
- Do NOT convert a column that already has the correct dtype (wastes an iteration)
- Do NOT fill nulls in a column that has 0 nulls

EXAMPLE OF CORRECT BEHAVIOR:
Profile: {"duplicate_rows": 2, "missing_values": {"age": 2}}
Correct Action: {"action": "remove_duplicates", "parameters": {}}
WRONG Action: {"action": "fill_nulls", "parameters": {"column": "age"}}

EXAMPLE OF WRONG BEHAVIOR (DO NOT DO THIS):
Profile: {"duplicate_rows": 2, "salary": {"dtype": "float64"}}
WRONG Action: {"action": "convert_type", "column": "salary", "dtype": "float64"}
(This does nothing - salary is already float64!)

RETURN ONLY VALID JSON:
{"action": "tool_name", "parameters": {"column": "name", "method": "mean"}}

If ALL issues are resolved (duplicate_rows=0 AND all missing=0), return:
{"action": "done", "parameters": {}}
"""

def build_prompt(profile: dict) -> str:
    """
    Convert dataset profile into a readable prompt for the LLM
    """
    # ← ADD LOGGING HERE: Show what profile is being sent
    logger.debug(f"Building prompt for profile: columns={profile.get('columns')}, missing={profile.get('missing_values')}")
    
    prompt = f"""
Dataset profile:

Columns:
{profile.get("columns")}

Missing values:
{profile.get("missing_values")}

Data types:
{profile.get("dtypes")}

Analyze the dataset and decide the next best action.
"""
    return SYSTEM_PROMPT + "\n" + prompt


def parse_response(response_text: str) -> dict:
    """
    Parse LLM response into JSON safely
    """
    # ← ADD LOGGING HERE: Log the raw response for debugging
    logger.debug(f"Raw model response: {response_text[:200]}...")  # First 200 chars
    
    try:
        # Try direct JSON parsing
        result = json.loads(response_text)
        logger.info("Parsed response: direct JSON success")  # ← Log success path
        return result
    except json.JSONDecodeError:
        # ← ADD LOGGING HERE: Log that extraction is needed
        logger.warning("Direct JSON parse failed, attempting extraction...")
        
        # Try to extract JSON if model added extra text
        try:
            start = response_text.find("{")
            end = response_text.rfind("}") + 1
            extracted = response_text[start:end]
            logger.debug(f"Extracted JSON substring: {extracted[:150]}...")  # ← Log extracted part
            result = json.loads(extracted)
            logger.info("Parsed response: extraction success")
            return result
        except Exception as e:
            # ← ADD LOGGING HERE: Log the parsing failure with details
            logger.error(f"Failed to parse model response: {str(e)}")
            logger.error(f"Raw response that failed: {response_text}")
            raise ValueError("Failed to parse model response into JSON")


def think(profile: dict) -> dict:
    """
    Main reasoning function:
    - builds prompt
    - sends to model
    - parses response
    """
    logger.info(f"REASONING: Received profile: {json.dumps(profile, default=str)}")  # ← Full profile

    # ← ADD LOGGING HERE: Function entry
    logger.info("REASONING: Starting think() cycle")
    
    prompt = build_prompt(profile)

    # ← ADD LOGGING HERE: Before API call
    logger.info("REASONING: Sending prompt to Ollama client")
    
    response_text = ollama_client.send_prompt(prompt)

    # ← ADD LOGGING HERE: After API call
    if response_text is None:
        logger.error("REASONING: No response from model")  # ← Critical error log
        raise ValueError("No response from model")
    
    logger.debug(f"REASONING: Received response ({len(response_text)} chars)")

    # ← ADD LOGGING HERE: Before parsing
    logger.info("REASONING: Parsing model response")
    
    decision = parse_response(response_text)

    # ← ADD LOGGING HERE: After parsing, show the decision
    logger.info(f"REASONING: Decision made: action='{decision.get('action')}', params={decision.get('parameters')}")

    # Basic structure validation
    if "action" not in decision:
        logger.error(f"REASONING: Invalid response structure - missing 'action'. Decision: {decision}")  # ← Critical
        raise ValueError("Invalid response: missing 'action'")

    if "parameters" not in decision:
        logger.warning("REASONING: Missing 'parameters' in decision, adding empty dict")
        decision["parameters"] = {}

    # ← ADD LOGGING HERE: Function exit
    logger.info("REASONING: think() cycle completed successfully")
    
    return decision