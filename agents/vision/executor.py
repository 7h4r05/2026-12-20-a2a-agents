from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.helpers import (
    new_task_from_user_message,
    new_data_part,
    new_text_part,
    new_text_message,
    get_message_text,
    get_raw_parts,
)
from google.protobuf.json_format import MessageToDict
from a2a.server.tasks import TaskUpdater
from a2a.types import Role, TaskState
from skills import vision_agent_skills
from agent import VisionAgent
import asyncio


class VisionAgentExecutor(AgentExecutor):
    def __init__(self) -> None:
        self.agent = VisionAgent()

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        """
        Execute the vision agent with the given message and image.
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

        if skill not in [s.id for s in vision_agent_skills]:
            await task_updater.reject(new_text_message(f"Unknown skill: {skill!r}"))
            return

        user_request_message = get_message_text(context.message)
        user_request_image = get_raw_parts(context.message.parts)
        if not user_request_image:
            await task_updater.reject(new_text_message("Image is missing"))
            return
        if skill == "validate-image" and not user_request_message.strip():
            await task_updater.reject(
                new_text_message("Message is required for validating image")
            )
            return

        await task_updater.update_status(
            state=TaskState.TASK_STATE_WORKING,
            message=new_text_message("Processing..."),
        )

        match skill:
            case "describe-image":
                try:
                    result = await asyncio.to_thread(
                        self.agent.describe, user_request_image[0]
                    )
                    await task_updater.add_artifact(
                        name="description", parts=[new_text_part(result)]
                    )
                except Exception as exc:
                    await task_updater.failed(
                        new_text_message(f"Error while describing image: {exc}")
                    )
                    return
            case "validate-image":
                try:
                    result = await asyncio.to_thread(
                        self.agent.validate, user_request_image[0], user_request_message
                    )
                    await task_updater.add_artifact(
                        name="validation",
                        parts=[new_data_part(result, media_type="application/json")],
                    )
                except Exception as exc:
                    await task_updater.failed(
                        new_text_message(f"Error during validating image: {exc}")
                    )
                    return

        await task_updater.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        pass
