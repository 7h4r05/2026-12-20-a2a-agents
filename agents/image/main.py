from core.a2a_server import run_server
from card import IMAGE_AGENT_CARD
from executor import ImageAgentExecutor

if __name__ == "__main__":
    run_server(IMAGE_AGENT_CARD, ImageAgentExecutor())
