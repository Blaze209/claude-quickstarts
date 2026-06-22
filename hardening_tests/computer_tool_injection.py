import asyncio
import os
import sys
from unittest.mock import MagicMock, patch, AsyncMock

# Add project root and subproject roots to sys.path
sys.path.append(os.getcwd())
sys.path.append(os.path.join(os.getcwd(), "computer-use-demo"))

# Mock environment variables needed for ComputerTool
os.environ["WIDTH"] = "1024"
os.environ["HEIGHT"] = "768"

from computer_use_demo.tools.computer import ComputerTool20241022

async def demonstrate_injection():
    tool = ComputerTool20241022()

    # Injection in 'key' action
    injection_text = "a; touch hardening_tests/injected.txt"
    print(f"Testing injection in 'key' action with text: {injection_text}")

    with patch("computer_use_demo.tools.computer.run", new_callable=MagicMock) as mock_run:
        f = asyncio.Future()
        f.set_result((0, "X=100\nY=200", ""))
        mock_run.return_value = f

        # We need to bypass the screenshot part if it fails
        with patch.object(ComputerTool20241022, 'screenshot', new_callable=AsyncMock) as mock_screenshot:
            from computer_use_demo.tools.base import ToolResult
            mock_screenshot.return_value = ToolResult(base64_image="mocked")

            try:
                await tool(action="key", text=injection_text)
            except Exception as e:
                print(f"Tool raised exception: {e}")

            executed_command = None
            for call in mock_run.call_args_list:
                cmd = call[0][0]
                if "xdotool key" in cmd:
                    executed_command = cmd
                    break

            if executed_command:
                print(f"Executed command: {executed_command}")
                # Properly escaped command should have the injection text quoted as a single argument
                if "; touch" in executed_command and not ("'" + injection_text + "'" in executed_command or "\"" + injection_text + "\"" in executed_command):
                    print("FAIL: Shell injection detected in 'key' action!")
                else:
                    print("PASS: 'key' action is properly escaped (quotes detected).")
            else:
                print("FAIL: 'xdotool key' command was not executed.")

if __name__ == "__main__":
    asyncio.run(demonstrate_injection())
