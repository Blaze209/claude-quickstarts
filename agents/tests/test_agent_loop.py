import pytest
from unittest.mock import MagicMock, patch
from agents.agent import Agent, ModelConfig

@pytest.fixture
def mock_anthropic():
    with patch("agents.agent.Anthropic") as mock:
        yield mock

@pytest.mark.asyncio
async def test_agent_loop_basic(mock_anthropic):
    # Setup mock client and response
    mock_client = mock_anthropic.return_value
    mock_response = MagicMock()
    mock_response.content = [MagicMock(type="text", text="Hello!")]
    mock_response.usage = MagicMock(input_tokens=10, output_tokens=5, cache_read_input_tokens=0, cache_creation_input_tokens=0)
    mock_client.messages.create.return_value = mock_response

    # Mock token counting to return an integer
    mock_count = MagicMock()
    mock_count.input_tokens = 100
    mock_client.messages.count_tokens.return_value = mock_count

    agent = Agent(name="TestAgent", system="You are a test agent")
    # Manually set total_tokens to avoid MagicMock comparison issues if init fails to set it
    agent.history.total_tokens = 100

    response = await agent._agent_loop("Hi")

    assert response == mock_response
    mock_client.messages.create.assert_called_once()
    assert len(agent.history.messages) == 2 # user + assistant
