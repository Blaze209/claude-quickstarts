import asyncio
import os
import sys
from unittest.mock import MagicMock, patch

# Add the computer-use-demo directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'computer-use-demo')))

# Mocking necessary environment and dependencies
os.environ["WIDTH"] = "1024"
os.environ["HEIGHT"] = "768"

async def test_key_injection():
    print("Testing for Command Injection in ComputerTool key action...")

    # Import the tool after setting up the environment
    try:
        from computer_use_demo.tools.computer import ComputerTool20241022
    except ImportError as e:
        print(f"Import error: {e}")
        return False

    tool = ComputerTool20241022()

    # Payload to execute an arbitrary command
    payload = "a; touch /tmp/pwned_by_hardening_test; echo X=0,Y=0"

    # We mock computer_use_demo.tools.computer.run because it is imported in computer.py
    with patch("computer_use_demo.tools.computer.run", return_value=(0, "X=0\nY=0\n", "")) as mocked_run:
        # Mock screenshot to avoid actual shell calls
        with patch.object(ComputerTool20241022, 'screenshot', return_value=MagicMock(base64_image="mocked")):
            try:
                await tool(action="key", text=payload)
            except Exception as e:
                print(f"Caught exception: {e}")

            # Check if the command was constructed insecurely
            called_command = mocked_run.call_args[0][0]
            print(f"Constructed command: {called_command}")

            # If it's vulnerable, it will contain our payload as-is
            if f"key -- {payload}" in called_command:
                print("FAILURE: Command injection detected! The payload was passed directly to the shell.")
                return True
            else:
                print("SUCCESS: Command seems to be sanitized.")
                return False

if __name__ == "__main__":
    vulnerable = asyncio.run(test_key_injection())
    if vulnerable:
        sys.exit(1)
    else:
        sys.exit(0)
