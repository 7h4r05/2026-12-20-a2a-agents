from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.helpers import (
    new_task_from_user_message,
    new_text_part,
    new_text_message,
    get_message_text,
)
from google.protobuf.json_format import MessageToDict
from a2a.server.tasks import TaskUpdater
from a2a.types import TaskState
from prompts import STORY_MAX_WORDS, STORY_MIN_WORDS
from skills import story_text_agent_skills
from core.config import MAX_STORY_TEXT_GENERATION_TRY
from agent import StoryTextAgent
import asyncio


class StoryTextAgentExecutor(AgentExecutor):
    def __init__(self) -> None:
        self.agent = StoryTextAgent()

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        """
        Execute the story agent with the given message.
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

        if skill not in [s.id for s in story_text_agent_skills]:
            await task_updater.reject(new_text_message(f"Unknown skill: {skill!r}"))
            return

        user_request_message = get_message_text(context.message)
        if not user_request_message.strip():
            await task_updater.reject(
                new_text_message("Message is required for generating story")
            )
            return

        await task_updater.update_status(
            state=TaskState.TASK_STATE_WORKING,
            message=new_text_message("Processing..."),
        )
        match skill:
            case "write-story":
                try:
                    try_count = 0
                    generated_text = None
                    feedback = None
                    while try_count < MAX_STORY_TEXT_GENERATION_TRY:
                        result = await asyncio.to_thread(
                            self.agent.create_story, user_request_message, feedback
                        )
                        words = len(result.split())
                        if words > STORY_MAX_WORDS:
                            feedback = f"Your story had {words} words. Rewrite it with at most {STORY_MAX_WORDS} words."
                        elif words < STORY_MIN_WORDS:
                            feedback = f"Your story had {words} words. Rewrite it with at least {STORY_MIN_WORDS} words."
                        else:
                            feedback = None
                        if feedback:
                            try_count += 1
                            continue
                        generated_text = result
                        break

                    if generated_text:
                        await task_updater.add_artifact(
                            name="story", parts=[new_text_part(generated_text)]
                        )
                    else:
                        await task_updater.failed(
                            new_text_message(
                                f"Text generation stopped after {try_count} attempts"
                            )
                        )
                        return

                except Exception as exc:
                    await task_updater.failed(
                        new_text_message(f"Error while creating story: {exc}")
                    )
                    return

        await task_updater.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        pass
