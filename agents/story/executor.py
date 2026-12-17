from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.helpers import (
    new_task_from_user_message,
    new_text_part,
    new_text_message,
    get_message_text,
    new_raw_part,
)
from google.protobuf.json_format import MessageToDict
from a2a.server.tasks import TaskUpdater
from a2a.types import TaskState
from skills import story_agent_skills
from graph import StoryGraph


class StoryAgentExecutor(AgentExecutor):
    def __init__(self) -> None:
        self.graph = StoryGraph()

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        """
        Execute story graph to write a story and prepare audio for it
        """
        if context.current_task:
            task = context.current_task
        else:
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)

        task_updater = TaskUpdater(
            event_queue=event_queue, task_id=task.id, context_id=task.context_id
        )
        meta = MessageToDict(context.message.metadata) if context.message else {}
        skill = meta.get("skill")

        if skill not in [s.id for s in story_agent_skills]:
            await task_updater.reject(new_text_message(f"Unknown skill: {skill!r}"))
            return

        prompt = get_message_text(context.message)
        if not prompt:
            await task_updater.reject(
                new_text_message("Message is required to create story")
            )
            return

        image, image_type = None, None
        for part in context.message.parts:
            if part.WhichOneof("content") == "raw":
                image = part.raw
                image_type = part.media_type

        async def on_status(text: str) -> None:
            await task_updater.update_status(
                TaskState.TASK_STATE_WORKING, message=new_text_message(text)
            )

        try:
            result = await self.graph.run(prompt, image, image_type, on_status)
        except Exception as exc:
            await task_updater.failed(
                new_text_message(f"Error while creating story: {exc}")
            )
            return

        await task_updater.add_artifact(
            name="story", parts=[new_text_part(result["story"])]
        )
        if result["audio"]:
            await task_updater.add_artifact(
                name="audio",
                parts=[new_raw_part(result["audio"], media_type="audio/wav")],
            )
        await task_updater.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        pass
