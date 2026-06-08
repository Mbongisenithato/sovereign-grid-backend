import os
import sys
import asyncio
import logging
import json
import google.genai as genai
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from google.genai.errors import ServerError
from google.genai import types
from google.adk import Agent, Runner
from google.adk.sessions import InMemorySessionService
from pymongo import MongoClient

# --- LOGGING CONFIGURATION ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.FileHandler("agent_activity.log"), logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("sovereign_grid")

# --- SECURE PATCH ---
_orig = genai.Client.__init__
def _patch(self, *args, **kwargs):
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key: raise ValueError("GOOGLE_API_KEY is not set.")
    kwargs.update({"api_key": api_key, "project": None, "http_options": None})
    _orig(self, *args, **kwargs)
genai.Client.__init__ = _patch

# --- IMPORT INFRASTRUCTURE ---
# Ensure current directory is in path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from get_tools import fetch_tool_matrix # Fixed import name
    fetch_tool_matrix()
    from tools.stadium_tools import (
        get_gate_telemetry, trigger_crowd_diversion, report_physical_blockage, 
        get_historical_blockages, search_unstructured_feeds
    )
except ImportError as e:
    logger.error(f"Failed to import tools: {e}")
    sys.exit(1)

# --- STATE MANAGEMENT ---
def update_grid_state(data):
    """Maintains a JSON file representing the current stadium operational state."""
    try:
        with open("grid_state.json", "w") as f:
            json.dump(data, f)
    except Exception as e:
        logger.error(f"State update failed: {e}")

# --- AGENT CONFIGURATION ---
root_agent = Agent(
    name="sovereign_event_grid",
    model="gemini-2.5-flash",
    instruction="You are the Sovereign Event Grid. MANDATORY: Output [THOUGHT] and [PLAN].",
    tools=[get_gate_telemetry, trigger_crowd_diversion, report_physical_blockage, get_historical_blockages, search_unstructured_feeds]
)

async def main():
    # Allow command line execution or direct function calls from main.py
    if len(sys.argv) > 1:
        user_prompt = sys.argv[1]
    else:
        # Fallback or exit logic for web wrapper
        return

    session_id = "session_456"
    session_service = InMemorySessionService()
    await session_service.create_session(app_name="sovereign_grid", user_id="user_123", session_id=session_id)
    
    runner = Runner(agent=root_agent, app_name="sovereign_grid", session_service=session_service)
    message_content = types.Content(parts=[types.Part.from_text(text=f"[THOUGHT][PLAN] {user_prompt}")])

    logger.info(f"Starting session {session_id}")
    stream = runner.run_async(user_id="user_123", session_id=session_id, new_message=message_content)

    async for event in stream:
        if hasattr(event, "text") and event.text:
            print(event.text, end="", flush=True)
        elif hasattr(event, "content") and hasattr(event.content, "parts"):
            for part in event.content.parts:
                if hasattr(part, "function_call") and part.function_call:
                    update_grid_state({"last_action": part.function_call.name, "args": part.function_call.args})
                    logger.info(f"Tool Executed: {part.function_call.name}")
                    print(f"\n[ADK Tool Call]: {part.function_call.name}", flush=True)

    logger.info(f"Session {session_id} finished.")

if __name__ == "__main__":
    asyncio.run(main())