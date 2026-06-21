import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from browser_use_demo.loop import sampling_loop

@pytest.mark.asyncio
async def test_sampling_loop_minimal():
    # Mock parameters
    mock_output_callback = MagicMock()
    mock_tool_output_callback = MagicMock()
    mock_api_response_callback = MagicMock()

    # Mock client and response
    with patch("browser_use_demo.loop.Anthropic") as mock_anthropic:
        mock_client = mock_anthropic.return_value

        # Mock response object
        mock_response = MagicMock()
        mock_text_block = MagicMock()
        mock_text_block.type = "text"
        mock_text_block.text = "Done"
        mock_response.content = [mock_text_block]
        mock_response.usage = MagicMock()
        mock_response.stop_reason = "end_turn"

        # Mock client.messages.create
        mock_client.messages.create.return_value = mock_response

        messages = [{"role": "user", "content": [{"type": "text", "text": "Navigate to example.com"}]}]

        # We need to mock MessageBuilder and ResponseProcessor because they are used in sampling_loop
        with patch("browser_use_demo.loop.ResponseProcessor") as mock_proc_cls, \
             patch("browser_use_demo.loop.MessageBuilder") as mock_builder_cls:

            mock_processor = mock_proc_cls.return_value
            mock_processed = MagicMock()
            mock_processed.assistant_content = [{"type": "text", "text": "Done"}]
            mock_processed.tool_uses = []
            mock_processor.process_response.return_value = mock_processed

            mock_builder = mock_builder_cls.return_value

            def add_assistant(msgs, content):
                msgs.append({"role": "assistant", "content": content})
            mock_builder.add_assistant_message.side_effect = add_assistant

            result = await sampling_loop(
                model="claude-3-5-sonnet-20240620",
                provider="anthropic",
                system_prompt_suffix="",
                messages=messages,
                output_callback=mock_output_callback,
                tool_output_callback=mock_tool_output_callback,
                api_response_callback=mock_api_response_callback,
                api_key="test-key"
            )

        assert len(messages) == 2
        assert messages[-1]["role"] == "assistant"
        assert messages[-1]["content"][0]["text"] == "Done"
