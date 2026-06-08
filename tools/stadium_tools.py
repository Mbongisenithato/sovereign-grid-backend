import os
import sys
from fastmcp import FastMCP
from pymongo import MongoClient
from dotenv import load_dotenv
from safety_utils import circuit_breaker

# Ensure environment variables are loaded from the project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(dotenv_path=os.path.join(BASE_DIR, ".env"))

mcp = FastMCP("StadiumTools")

def _get_historical_db():
    """Establishes a secure database connection with error handling."""
    uri = os.getenv("MONGO_URI")
    if not uri:
        return None
    try:
        client = MongoClient(uri, tls=True, serverSelectionTimeoutMS=2000)
        return client["sovereign_grid"]
    except Exception as e:
        print(f"[!] Database connection error: {e}", file=sys.stderr)
        return None

@mcp.tool()
def get_gate_telemetry(gate_id: str) -> str:
    """Fetches real-time fan density and flow telemetry."""
    if "gate_a" in gate_id.lower(): 
        return "ALERT: 48,000 fans queued at Gate_A. Flow rate critical. Backlog: 200m."
    return f"STATUS NORMAL: Flow at {gate_id} is nominal (Capacity: 85%)."

@mcp.tool()
@circuit_breaker(max_intensity=80)
def trigger_crowd_diversion(sector_id: str, intensity: int, promotion_type: str = "digital_voucher") -> str:
    """
    Broadcasts incentives to manage congestion. 
    Guardrail: intensity > 80 is enforced by the circuit_breaker decorator.
    """
    return (f"SUCCESS: Redirecting {intensity}% of crowd via {promotion_type} in {sector_id}. "
            "Expected relief: 15-20%.")

@mcp.tool()
def report_physical_blockage(location: str) -> str:
    """Logs physical obstructions."""
    if any(k in location.lower() for k in ["corridor", "plaza", "gate_a"]): 
        return "OBSTRUCTION DETECTED: Transit bus mechanical failure reported at Gate_A approach."
    return f"STATUS CLEAR: No physical blockages reported at {location}."

@mcp.tool()
def get_historical_blockages(location: str = "main transit corridor") -> str:
    """Queries history for past incidents."""
    db = _get_historical_db()
    if not db:
        return "DATABASE UNAVAILABLE: Using offline heuristics."
    
    try:
        collection = db["incident_historical"]
        res = list(collection.find({"location": {"$regex": location, "$options": "i"}}).limit(3))
        if not res: 
            return f"No historical records found for {location}."
        return " | ".join([f"[{d.get('date', 'N/A')}] {d.get('description', 'No description')}" for d in res])
    except Exception as e: 
        return f"Database Error: {str(e)}"

@mcp.tool()
def search_unstructured_feeds(query: str) -> str:
    """Searches unstructured logs for anomalies."""
    if any(keyword in query.lower() for keyword in ["crowd", "gate", "bottleneck"]):
        return f"FEED ANALYSIS: Found 3 mentions of 'slow movement' near {query}. Confidence: 78%."
    return "Search complete. 0 significant anomalies detected."

if __name__ == "__main__": 
    mcp.run(transport="stdio")