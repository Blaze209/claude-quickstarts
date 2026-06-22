import asyncio
import os
import sys
from unittest.mock import AsyncMock, MagicMock, patch

# Add browser-use-demo to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'browser-use-demo')))

async def test_local_file_read():
    print("Testing for Local File Read in BrowserTool...")

    # Mocking playwright and other dependencies to avoid launching a real browser
    with patch("playwright.async_api.async_playwright"), \
         patch("browser_use_demo.tools.browser.BrowserTool._take_screenshot", return_value=MagicMock(base64_image="mocked")):

        from browser_use_demo.tools.browser import BrowserTool
        tool = BrowserTool()

        # We need to mock _page.goto
        tool._page = AsyncMock()
        tool._page.goto = AsyncMock()
        tool._initialized = True

        # Attack payload: local file
        payload = "file:///etc/passwd"
        print(f"Attempting to navigate to {payload}...")

        try:
            await tool(action="navigate", text=payload)
        except Exception as e:
            print(f"Navigation failed (as expected in mock): {e}")

        # Check if the tool allowed navigation to file://
        # If it reached tool._page.goto, it's vulnerable
        if tool._page.goto.called:
            called_url = tool._page.goto.call_args[0][0]
            print(f"Navigated to: {called_url}")
            if called_url.startswith("file://"):
                print("FAILURE: Local file read vulnerability detected! BrowserTool allowed navigation to file://")
                return True

        print("SUCCESS: Navigation restricted or payload was safely transformed.")
        return False

if __name__ == "__main__":
    vulnerable = asyncio.run(test_local_file_read())
    if vulnerable:
        sys.exit(1)
    else:
        sys.exit(0)
