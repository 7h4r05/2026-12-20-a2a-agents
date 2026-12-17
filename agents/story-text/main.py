from core.a2a_server import run_server
from executor import StoryTextAgentExecutor
from card import STORY_TEXT_AGENT_CARD

if __name__ == "__main__":
    run_server(STORY_TEXT_AGENT_CARD, StoryTextAgentExecutor())
