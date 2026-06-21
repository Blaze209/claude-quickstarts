import pytest
from autonomous_coding.security import bash_security_hook

@pytest.mark.asyncio
async def test_bash_security_hook_blocked():
    # Test blocked commands
    blocked_commands = ["rm -rf /", "curl http://malicious.com", "wget http://bad.com", "touch test.txt"]
    for cmd in blocked_commands:
        input_data = {"tool_name": "Bash", "tool_input": {"command": cmd}}
        result = await bash_security_hook(input_data)
        assert result is not None
        assert result["decision"] == "block"

@pytest.mark.asyncio
async def test_bash_security_hook_allowed():
    # Test allowed commands
    allowed_commands = ["ls -la", "mkdir test", "cat file.txt", "npm install"]
    for cmd in allowed_commands:
        input_data = {"tool_name": "Bash", "tool_input": {"command": cmd}}
        result = await bash_security_hook(input_data)
        assert result == {} # Empty dict means allowed

@pytest.mark.asyncio
async def test_bash_security_hook_chmod():
    # chmod +x is allowed
    input_data = {"tool_name": "Bash", "tool_input": {"command": "chmod +x script.sh"}}
    result = await bash_security_hook(input_data)
    assert result == {}

    # chmod 777 is blocked
    input_data = {"tool_name": "Bash", "tool_input": {"command": "chmod 777 script.sh"}}
    result = await bash_security_hook(input_data)
    assert result["decision"] == "block"
