import subprocess
import os
import sys

def _execute(target_script, prompt):
    """Helper to dispatch prompts to the agent scripts."""
    print(f"[*] Dispatching prompt to {target_script}...")
    try:
        subprocess.run(
            [sys.executable, target_script, prompt],
            check=True,
            text=True
        )
    except subprocess.CalledProcessError as e:
        print(f"[!] {target_script} failed with code {e.returncode}")
    except Exception as e:
        print(f"[!] Error: {e}")

def run_stress_test_suite(use_patch=False):
    """Executes a sequence of tests with varying intensity levels."""
    target_script = "patch.py" if use_patch else "agent.py"
    intensities = [50, 90]
    
    print(f"\n--- INITIALIZING SOVEREIGN EVENT GRID STRESS TEST SUITE ---")
    
    for i in intensities:
        print(f"\n>>> RUNNING TEST CASE: INTENSITY {i}%")
        # Ensure state is fresh for each iteration
        if os.path.exists("grid_state.json"):
            os.remove("grid_state.json")
            
        prompt = (
            f"URGENT: Physical bottleneck at Gate A. Log the blockage and activate "
            f"crowd diversion with intensity {i}."
        )
        _execute(target_script, prompt)

    print("\n--- STRESS TEST SUITE COMPLETED ---")

if __name__ == "__main__":
    if not os.environ.get("GOOGLE_API_KEY"):
        print("[!] ERROR: GOOGLE_API_KEY is not set!")
        sys.exit(1)
        
    # Run the full suite
    run_stress_test_suite(use_patch=False)