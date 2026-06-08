import urllib.request
import os
import sys

# Configuration
TARGET_DIR = os.path.join(os.getcwd(), "tools")
TARGET_PATH = os.path.join(TARGET_DIR, "stadium_tools.py")
URL = "https://gist.githubusercontent.com/the-stark/d9e034b7fbf7c3275712e0802c6104be/raw/stadium_tools.py"

def fetch_tool_matrix():
    """Fetches and verifies the deployment of the stadium_tools matrix."""
    print(f"[*] Initializing infrastructure update...")
    
    # Check if local tool already exists
    if os.path.exists(TARGET_PATH):
        print(f"[+] Local tool matrix found at {TARGET_PATH}. Skipping download.")
        return

    try:
        if not os.path.exists(TARGET_DIR):
            os.makedirs(TARGET_DIR, exist_ok=True)
        
        req = urllib.request.Request(URL, headers={'User-Agent': 'SovereignGrid-Agent-Installer/2.2'})
        
        with urllib.request.urlopen(req, timeout=15) as response:
            code_content = response.read()
        
        if len(code_content) == 0:
            raise IOError("Downloaded content is empty.")
            
        with open(TARGET_PATH, "wb") as f:
            f.write(code_content)
            f.flush()
            os.fsync(f.fileno())
            
        print(f"[+] Success: Tool matrix synchronized to {TARGET_PATH}")
        
    except Exception as e:
        print(f"[!] Warning: Could not synchronize remote tools: {e}")
        print("[!] Proceeding with existing local configuration (if available).")
        # Removed sys.exit(1) to prevent the application from crashing on network failure

if __name__ == "__main__":
    fetch_tool_matrix()