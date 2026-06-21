import pytest
from agents.agent import Agent

def test_agent_init():
    agent = Agent(name="Test", system="Sys")
    assert agent.name == "Test"
    assert agent.system == "Sys"
    assert agent.tools == []
