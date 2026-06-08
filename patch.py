import os
import sys
import asyncio
import logging
import json
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from agent import root_agent

# --- LOGGING & STATE ---
# Setup logging to be consistent with main agent.py
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger("sovereign_grid_patch")

def update_grid_state(data):
    """Syncs the external state file for auditability."""
    try:
        with open("grid_state.json", "w") as f:
            json.dump(data, f, indent=4) # Added indent for readability
    except Exception as e:
        logger.error(f"Failed to update grid state: {e}")

async def main():
    if len(sys.argv) < 2:
        print("Usage: python patch.py \"Your prompt here\"")
        return

    user_prompt = sys.argv[1]
    session_id = "session_456"
    print(f"\n[RUNNING PROMPT]: {user_prompt}\n" + "="*50)
    
    # 1. Initialize session
    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name="sovereign_grid", 
        user_id="user_123", 
        session_id=session_id
    )
    
    # 2. Setup runner
    runner = Runner(agent=root_agent, app_name="sovereign_grid", session_service=session_service)
    # Ensure mandatory instruction injection is consistent
    message_content = types.Content(parts=[types.Part.from_text(text=f"[THOUGHT][PLAN] {user_prompt}")])
    
    print("\n[FINAL AGENT RESPONSE]:\n")
    
    try:
        # 3. Stream output with Monitoring
        async for event in runner.run_async(user_id="user_123", session_id=session_id, new_message=message_content):
            # Performance Tracking
            if hasattr(event, "usage_metadata") and event.usage_metadata:
                usage = event.usage_metadata
                logger.info(f"Metrics | Session: {session_id} | Tokens: P:{usage.prompt_token_count} O:{usage.candidates_token_count}")
            
            # Display and Audit Output
            if hasattr(event, "text") and event.text:
                print(event.text, end="", flush=True)
            elif hasattr(event, "content") and hasattr(event.content, "parts"):
                for part in event.content.parts:
                    if hasattr(part, "function_call") and part.function_call:
                        # Audit Log Update
                        update_grid_state({
                            "last_action": part.function_call.name, 
                            "args": dict(part.function_call.args)
                        })
                        
                        print(f"\n[ADK Tool Call]: {part.function_call.name}({dict(part.function_call.args)})", flush=True)
                        logger.info(f"Tool Executed | Session: {session_id} | Tool: {part.function_call.name}")
                        
    except Exception as e:
        print(f"\n[ERROR]: An error occurred during execution: {e}")
        logger.error(f"Execution failure: {e}")

    print("\n" + "="*50)

if __name__ == "__main__":
    if not os.environ.get("GOOGLE_API_KEY"):
        print("CRITICAL: GOOGLE_API_KEY is not set.")
        sys.exit(1)
        
    asyncio.run(main())