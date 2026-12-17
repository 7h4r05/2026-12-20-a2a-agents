from core.a2a_client import A2AClient, OnStatus, AgentFileTransfer
from core.config import AGENTS
from synthesize import synthesize
from state import StoryState
from langgraph.graph import StateGraph, START, END
from langgraph.config import RunnableConfig
from typing import Literal


class StoryGraph:
    def __init__(self):
        self.a2a = A2AClient(AGENTS)
        self.graph = self.__build()

    def __build(self):
        graph = StateGraph(StoryState)
        graph.add_node("describe", self.describe)
        graph.add_node("write", self.write)
        graph.add_node("speak", self.speak)
        graph.add_conditional_edges(START, self.after_start, ["describe", "write"])
        graph.add_edge("describe", "write")
        graph.add_conditional_edges("write", self.after_write, ["speak", END])
        graph.add_edge("speak", END)
        return graph.compile()

    async def run(
        self, prompt: str, image: bytes | None, image_type: str, on_status: OnStatus
    ) -> StoryState:
        state: StoryState = {
            "prompt": prompt,
            "image": image,
            "image_type": image_type,
            "description": None,
            "story": None,
            "audio": None,
        }
        return await self.graph.ainvoke(
            state, config={"configurable": {"on_status": on_status}}
        )

    def after_start(self, state: StoryState) -> Literal["describe", "write"]:
        return "describe" if state["image"] else "write"

    def after_write(self, state: StoryState) -> Literal["speak", "__end__"]:
        return "speak" if state["image"] else END

    async def describe(self, state: StoryState, config: RunnableConfig):
        on_status = config["configurable"]["on_status"]
        await on_status("Describing image...")
        image = (
            AgentFileTransfer(state["image"], state["image_type"], "image")
            if state["image"]
            else None
        )
        response = await self.a2a.call_agent(
            state["prompt"], "describe-image", image, on_status
        )
        return {"description": "\n".join(response.text)}

    async def write(self, state: StoryState, config: RunnableConfig):
        on_status = config["configurable"]["on_status"]
        await on_status("Writing story...")
        text = state["prompt"]
        if state["description"]:
            text += f"\n\nScene\n{state['description']}"
        response = await self.a2a.call_agent(text, "write-story", None, on_status)
        return {"story": "\n".join(response.text)}

    async def speak(self, state: StoryState, config: RunnableConfig):
        on_status = config["configurable"]["on_status"]
        await on_status("Generating voice over...")
        response = await synthesize(state["story"])
        return {"audio": response}
