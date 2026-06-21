import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path
from autonomous_coding.agent import run_agent_session

@pytest.mark.asyncio
async def test_run_agent_session_success():
    mock_client = MagicMock()
    mock_client.query = AsyncMock()

    # Mock assistant message with text
    mock_text_block = MagicMock()
    type(mock_text_block).__name__ = "TextBlock"
    mock_text_block.text = "Hello, I am working."

    mock_msg = MagicMock()
    type(mock_msg).__name__ = "AssistantMessage"
    mock_msg.content = [mock_text_block]

    async def mock_receive():
        yield mock_msg

    mock_client.receive_response.return_value = mock_receive()

    status, response = await run_agent_session(mock_client, "Hi", Path("/tmp"))

    assert status == "continue"
    assert "Hello, I am working." in response
    mock_client.query.assert_called_once_with("Hi")
