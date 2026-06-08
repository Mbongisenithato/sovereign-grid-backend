from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import asyncio
import sys
import json
import logging
from io import StringIO
from agent import main as run_agent_logic

# Configure internal logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("sovereign_api")

app = FastAPI()

class Query(BaseModel):
    prompt: str

@app.post("/api/ask")
async def ask_agent(query: Query):
    """Triggers the agent, captures its stdout, and returns the response."""
    mystdout = StringIO()
    old_stdout = sys.stdout
    sys.stdout = mystdout
    
    sys.argv = ["agent.py", query.prompt]
    
    try:
        await run_agent_logic()
    except Exception as e:
        logger.error(f"Agent execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        sys.stdout = old_stdout
    
    return {"response": mystdout.getvalue()}

@app.get("/api/state")
async def get_state():
    """Returns the current operational state of the grid."""
    try:
        with open("grid_state.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"error": "State file not found."}
    except json.JSONDecodeError:
        return {"error": "State file is corrupt."}

@app.post("/api/approve")
async def approve_action():
    """Human-in-the-loop: Approves pending high-intensity actions."""
    try:
        with open("grid_state.json", "r+") as f:
            data = json.load(f)
            
            if data["pending_action"]:
                # Execute the approved action logic here
                data["status"] = "OPERATIONAL"
                data["pending_action"] = None
                data["intensity_requested"] = 0
                
                f.seek(0)
                json.dump(data, f, indent=2)
                f.truncate()
                return {"status": "success", "message": "Action Approved and Executed"}
            
            return {"status": "error", "message": "No pending action to approve"}
    except Exception as e:
        return {"status": "error", "message": str(e)}