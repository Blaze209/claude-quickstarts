import asyncio
import json
import sys
from unittest.mock import MagicMock, AsyncMock

# Mocking the Next.js API environment for Python demonstration

async def mock_post_handler(body):
    # Mimic the logic in route.ts
    messages = body.get("messages")
    model = body.get("model")

    if not messages or not isinstance(messages, list) or len(messages) == 0:
        return {"error": "Messages array is required and cannot be empty", "status": 400}

    if not model:
        return {"error": "Model is required", "status": 400}

    latestMessage = messages[len(messages) - 1].get("content")
    if not latestMessage or not isinstance(latestMessage, str):
        return {"error": "Latest message content must be a string", "status": 400}

    return {"latestMessage": latestMessage, "status": 200}

async def demonstrate_api_fix():
    print("Testing Fixed Scenario 1: Empty messages list")
    body = {"messages": [], "model": "claude-3-5-sonnet"}
    result = await mock_post_handler(body)
    print(f"Result: {result}")
    if result["status"] == 400:
        print("PASS: Empty messages array rejected with 400")
    else:
        print("FAIL: Empty messages array not rejected")

    print("\nTesting Fixed Scenario 2: Null messages")
    body = {"messages": None, "model": "claude-3-5-sonnet"}
    result = await mock_post_handler(body)
    print(f"Result: {result}")
    if result["status"] == 400:
        print("PASS: Null messages rejected with 400")
    else:
        print("FAIL: Null messages not rejected")

    print("\nTesting Fixed Scenario 3: Valid messages")
    body = {"messages": [{"role": "user", "content": "hello"}], "model": "claude-3-5-sonnet"}
    result = await mock_post_handler(body)
    print(f"Result: {result}")
    if result["status"] == 200:
        print("PASS: Valid messages accepted")
    else:
        print("FAIL: Valid messages rejected")

if __name__ == "__main__":
    asyncio.run(demonstrate_api_fix())
