from core.a2a_server import run_server
from card import STORY_AGENT_CARD
from executor import StoryAgentExecutor

if __name__ == "__main__":
    run_server(STORY_AGENT_CARD, StoryAgentExecutor())
