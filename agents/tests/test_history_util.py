import pytest
from unittest.mock import MagicMock
from agents.utils.history_util import MessageHistory

def test_history_truncate():
    mock_client = MagicMock()
    # Mock token counting - just return a fixed value for simplicity
    mock_count = MagicMock()
    mock_count.input_tokens = 100
    mock_client.messages.count_tokens.return_value = mock_count

    history = MessageHistory(
        model="claude-3-5-sonnet-20240620",
        system="System prompt",
        context_window_tokens=150, # Very small for testing
        client=mock_client
    )
    history.total_tokens = 100

    # Add messages using add_message to populate message_tokens
    # Since add_message is async, we use a simple loop and manually add
    for i in range(5):
        history.messages.append({"role": "user", "content": [{"type": "text", "text": f"Message {i}"}]})
        usage = MagicMock(input_tokens=120 + i*10, output_tokens=10, cache_read_input_tokens=0, cache_creation_input_tokens=0)
        # Manually trigger the logic that would be in add_message
        total_input = usage.input_tokens
        current_turn_input = total_input - history.total_tokens
        history.message_tokens.append((current_turn_input, usage.output_tokens))
        history.total_tokens += current_turn_input + usage.output_tokens
        history.messages.append({"role": "assistant", "content": [{"type": "text", "text": f"Response {i}"}]})

    # Before truncate
    assert len(history.messages) == 10
    assert history.total_tokens > 150

    # After truncate - should keep some messages
    history.truncate()
    assert len(history.messages) < 10
    assert len(history.messages) % 2 == 0 # Should maintain pairs
    assert history.total_tokens <= 150
