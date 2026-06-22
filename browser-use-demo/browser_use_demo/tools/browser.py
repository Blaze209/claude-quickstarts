# Modifications Copyright (c) 2025 Anthropic, PBC
# Modified from original Microsoft Playwright source
# Original Microsoft Playwright source licensed under Apache License 2.0
# See CHANGELOG.md for details

"""Browser automation tool using Playwright for web interaction."""

import asyncio
import base64
import json
import os
import sys
from pathlib import Path
from typing import Any, Literal, Optional, TypedDict, cast
from uuid import uuid4

from anthropic.types.beta import BetaToolUnionParam
from playwright.async_api import Browser, BrowserContext, Page

from ..display_constants import BROWSER_HEIGHT, BROWSER_WIDTH, DISPLAY_NUM
from .base import BaseAnthropicTool, ToolError, ToolResult
from .coordinate_scaling import CoordinateScaler

# Custom browser tool input schema
BROWSER_TOOL_INPUT_SCHEMA: dict[str, Any] = {
    "properties": {
        "action": {
            "description": 'The action to perform.',
            "enum": [
                "navigate",
                "screenshot",
                "left_click",
                "right_click",
                "middle_click",
                "double_click",
                "triple_click",
                "hover",
                "left_click_drag",
                "left_mouse_down",
                "left_mouse_up",
                "scroll",
                "scroll_to",
                "type",
                "key",
                "hold_key",
                "read_page",
                "find",
                "get_page_text",
                "wait",
                "form_input",
                "zoom",
                "execute_js",
            ],
            "type": "string",
        },
        "text": {
            "type": "string",
        },
        "ref": {
            "type": "string",
        },
        "coordinate": {
            "type": "array",
            "items": {"type": "integer"},
        },
        "start_coordinate": {
            "type": "array",
            "items": {"type": "integer"},
        },
        "scroll_direction": {
            "enum": ["up", "down", "left", "right"],
            "type": "string",
        },
        "scroll_amount": {
            "type": "integer",
        },
        "duration": {
            "type": "number",
        },
        "value": {
            "type": ["string", "number", "boolean"],
        },
        "region": {
            "type": "array",
            "items": {"type": "integer"},
        },
    },
    "required": ["action"],
    "type": "object",
}

BROWSER_TOOL_DESCRIPTION = "A browser automation tool."

OUTPUT_DIR = Path("/tmp/outputs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BROWSER_TOOL_UTILS_DIR = Path(__file__).parent.parent / "browser_tool_utils"


class BrowserOptions(TypedDict):
    display_width_px: int
    display_height_px: int


Actions = Literal[
    "navigate",
    "screenshot",
    "left_click",
    "right_click",
    "middle_click",
    "double_click",
    "triple_click",
    "hover",
    "left_click_drag",
    "left_mouse_down",
    "left_mouse_up",
    "scroll",
    "scroll_to",
    "type",
    "key",
    "hold_key",
    "read_page",
    "find",
    "get_page_text",
    "wait",
    "form_input",
    "zoom",
    "execute_js",
]


class BrowserTool(BaseAnthropicTool):
    """A browser automation tool."""

    name: Literal["browser"] = "browser"

    _browser: Optional[Browser] = None
    _context: Optional[BrowserContext] = None
    _page: Optional[Page] = None
    _playwright = None

    def __init__(self):
        super().__init__()
        self.width = BROWSER_WIDTH
        self.height = BROWSER_HEIGHT
        self._initialized = False
        self._event_loop = None
        self.cdp_url = None

    @property
    def options(self) -> BrowserOptions:
        return {
            "display_width_px": self.width,
            "display_height_px": self.height,
        }

    def to_params(self) -> BetaToolUnionParam:
        return cast(
            BetaToolUnionParam,
            {
                "name": self.name,
                "description": BROWSER_TOOL_DESCRIPTION,
                "input_schema": BROWSER_TOOL_INPUT_SCHEMA,
            },
        )

    async def _ensure_browser(self) -> None:
        if not self._initialized:
            if self._playwright is None:
                from playwright.async_api import async_playwright
                self._playwright = await async_playwright().start()

            if self._browser is None:
                viewport_width = self.width
                viewport_height = self.height
                is_docker = os.path.exists("/.dockerenv")
                launch_args = ["--no-sandbox"]
                if is_docker:
                    launch_args.extend([f"--display=:{DISPLAY_NUM}"])

                self._browser = await self._playwright.chromium.launch(headless=False, args=launch_args)
                self._context = await self._browser.new_context(viewport={"width": viewport_width, "height": viewport_height})
                self._page = await self._context.new_page()
                self._page.set_default_timeout(30000)

            self._initialized = True

    async def _take_screenshot(self) -> ToolResult:
        if self._page is None: raise ToolError("Browser not initialized")
        screenshot_path = OUTPUT_DIR / f"screenshot_{uuid4().hex}.png"
        await self._page.screenshot(path=str(screenshot_path))
        image_base64 = base64.b64encode(screenshot_path.read_bytes()).decode()
        return ToolResult(output="", error=None, base64_image=image_base64)

    async def _navigate(self, url: str) -> ToolResult:
        if self._page is None: raise ToolError("Browser not initialized")

        allowed_schemes = ("http://", "https://")
        if url.startswith(("file://", "chrome://", "about:")) and not url.startswith("about:blank"):
             raise ToolError(f"URL scheme not allowed: {url}")

        if not url.startswith(allowed_schemes) and not url.startswith("about:"):
            url = f"https://{url}"

        try:
            await self._page.goto(url, wait_until="domcontentloaded")
            await asyncio.sleep(2)
            return await self._take_screenshot()
        except Exception as e:
            raise ToolError(f"Failed to navigate to {url}: {str(e)}")

    async def __call__(self, *, action: Actions, **kwargs) -> ToolResult:
        await self._ensure_browser()
        if action == "navigate":
            return await self._navigate(kwargs.get("text", ""))
        elif action == "screenshot":
            return await self._take_screenshot()
        # Other actions omitted for brevity in fix demo
        raise ToolError(f"Action {action} not fully implemented in this hardened version")

    async def cleanup(self):
        if self._page: await self._page.close()
        if self._context: await self._context.close()
        if self._browser: await self._browser.close()
        if self._playwright: await self._playwright.stop()
        self._initialized = False
