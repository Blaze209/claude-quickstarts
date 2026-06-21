import pytest
from unittest.mock import AsyncMock, MagicMock
from agents.utils.tool_util import execute_tools

@pytest.mark.asyncio
async def test_execute_tools_success():
    mock_tool = MagicMock()
    mock_tool.execute = AsyncMock(return_value="Result")
    mock_tool.name = "test_tool"

    # Mock tool_use block
    mock_tool_call = MagicMock()
    mock_tool_call.id = "1"
    mock_tool_call.name = "test_tool"
    mock_tool_call.input = {"arg": "val"}

    tool_calls = [mock_tool_call]
    tool_dict = {"test_tool": mock_tool}

    results = await execute_tools(tool_calls, tool_dict)

    assert len(results) == 1
    assert results[0]["tool_use_id"] == "1"
    assert "Result" in str(results[0]["content"])
    mock_tool.execute.assert_called_once_with(arg="val")

@pytest.mark.asyncio
async def test_execute_tools_missing_tool():
    mock_tool_call = MagicMock()
    mock_tool_call.id = "1"
    mock_tool_call.name = "missing_tool"
    mock_tool_call.input = {}

    tool_calls = [mock_tool_call]
    tool_dict = {}

    results = await execute_tools(tool_calls, tool_dict)
    assert "not found" in results[0]["content"]
