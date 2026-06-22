import asyncio
import os
import sys

# Add the project root to sys.path
sys.path.append(os.getcwd())

from autonomous_coding.security import bash_security_hook

async def demonstrate_bypass():
    # Case 1: Subshell bypass
    bypass_command = "ls $(touch hardening_tests/bypassed.txt)"
    input_data = {
        "tool_name": "Bash",
        "tool_input": {
            "command": bypass_command
        }
    }

    result = await bash_security_hook(input_data)
    if result.get("decision") == "block":
        print(f"PASS: Security hook BLOCKED command: {bypass_command}")
    else:
        print(f"FAIL: Security hook ALLOWED command: {bypass_command}")

    # Case 2: Backticks bypass
    bypass_command_2 = "ls `touch hardening_tests/bypassed_2.txt`"
    input_data_2 = {
        "tool_name": "Bash",
        "tool_input": {
            "command": bypass_command_2
        }
    }
    result_2 = await bash_security_hook(input_data_2)
    if result_2.get("decision") == "block":
        print(f"PASS: Security hook BLOCKED command: {bypass_command_2}")
    else:
        print(f"FAIL: Security hook ALLOWED command: {bypass_command_2}")

if __name__ == "__main__":
    asyncio.run(demonstrate_bypass())
