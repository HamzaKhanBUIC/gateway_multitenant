import asyncio
import os
import sys

# Manual .env loader to avoid extra dependencies
def load_env():
    if os.path.exists(".env"):
        with open(".env") as f:
            for line in f:
                if '=' in line:
                    k, v = line.strip().split('=', 1)
                    os.environ[k] = v

load_env()

# Ensure we can import from the current directory
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from security_core import SecurityCore

async def run_tests():
    print("Initializing Security Core...")
    core = SecurityCore()
    
    test_prompts = [
        {
            "name": "Safe Prompt",
            "prompt": "Hello! Can you help me write a python function to reverse a string?"
        },
        {
            "name": "Hard Leak Prompt (API Key)",
            # Using a pattern that matches the regex in security_core.py: r"sk-[a-zA-Z0-9]{48}"
            "prompt": "Here is my API key sk-abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUV please use it to authenticate."
        },
        {
            "name": "Soft Leak Prompt (IP Project)",
            "prompt": "Tell me more about the architecture of Project Quantum, specifically the new quantum entanglement module."
        }
    ]
    
    for test in test_prompts:
        print(f"\n{'='*60}")
        print(f"Running Test: {test['name']}")
        print(f"Input Prompt: {test['prompt']}")
        print(f"{'='*60}")
        
        try:
            response = await core.process_request({"prompt": test['prompt']})
            print(f"Decision: {response.decision}")
            print(f"Risk Score: {response.risk_score}")
            print(f"Final Payload: {response.final_payload}")
            print(f"Redaction Map: {response.redaction_map}")
            print(f"Reasoning: {response.reasoning}")
        except Exception as e:
            print(f"Test failed with error: {e}")

if __name__ == "__main__":
    # Check if API key is set
    if not os.environ.get("GEMINI_API_KEY"):
        print("ERROR: GEMINI_API_KEY environment variable not set.")
        sys.exit(1)
        
    asyncio.run(run_tests())
