from card import VISION_AGENT_CARD
from executor import VisionAgentExecutor
from core.a2a_server import run_server

if __name__ == "__main__":
    run_server(VISION_AGENT_CARD, VisionAgentExecutor())
