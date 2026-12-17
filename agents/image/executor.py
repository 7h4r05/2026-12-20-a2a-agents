from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.helpers import (
    new_task_from_user_message,
    new_text_message,
    get_message_text,
    new_raw_part,
    new_data_part,
)
from google.protobuf.json_format import MessageToDict
from a2a.server.tasks import TaskUpdater
from a2a.types import TaskState
from skills import image_agent_skills
from image_generator import ImageGenerator
from core.a2a_client import A2AClient, AgentFileTransfer
from core.config import AGENTS, MAX_IMAGE_GENERATION_TRY
from random import randint


class ImageAgentExecutor(AgentExecutor):
    image_generator: ImageGenerator
    a2a_client: A2AClient

    def __init__(self) -> None:
        self.image_generator = ImageGenerator()
        self.a2a_client = A2AClient(AGENTS)

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        """
        Execute the image agent with the given message and image.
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

        if skill not in [s.id for s in image_agent_skills]:
            await task_updater.reject(new_text_message(f"Unknown skill: {skill!r}"))
            return

        user_request_message = get_message_text(context.message)
        if not user_request_message.strip():
            await task_updater.reject(
                new_text_message("Message is required for generating image")
            )
            return

        await self.__update_status(task_updater, "Processing...")

        try_count = 0
        vision_feedback = None
        best_response = None
        while try_count < MAX_IMAGE_GENERATION_TRY and (
            not vision_feedback or vision_feedback["passed"] != True
        ):
            try_count += 1
            seed = randint(0, 1000)

            prompt = user_request_message
            if vision_feedback:
                prompt += f". The image must clearly show: {', '.join(vision_feedback['missing'])}."

            # A generator error will repeat on the next attempt, so it ends the task.
            try:
                await self.__update_status(
                    task_updater,
                    f"Attempt {try_count}: generating image with seed: {seed}",
                )
                image = await self.image_generator.generate_image(prompt, seed)
            except Exception as exc:
                await task_updater.failed(
                    new_text_message(f"Failed to generate image: {exc}")
                )
                return

            # A validation error costs one attempt, not the whole task.
            try:
                await self.__update_status(task_updater, "Validating image")
                vision_result = await self.a2a_client.call_agent(
                    user_request_message,
                    "validate-image",
                    AgentFileTransfer(image, "image/png", "image.png"),
                )
            except Exception as exc:
                await self.__update_status(
                    task_updater, f"Validation failed: {exc}"
                )
                continue

            result = vision_result.data[0]
            if (
                not vision_feedback
                or result["passed"]
                or len(vision_feedback["missing"]) > len(result["missing"])
            ):
                best_response = image
                vision_feedback = result

            if not result["passed"]:
                await self.__update_status(
                    task_updater,
                    f"Conditions not satisfied, missing: {', '.join(result['missing'])}",
                )

        if best_response is None:
            await task_updater.failed(
                new_text_message(
                    f"No image could be validated in {try_count} attempts"
                )
            )
            return

        await task_updater.add_artifact(
            name="image",
            parts=[new_raw_part(best_response, media_type="image/png")],
        )
        await task_updater.add_artifact(
            name="result",
            parts=[
                new_data_part(
                    {
                        "passed": vision_feedback["passed"],
                        "attempts": try_count,
                        "missing": vision_feedback["missing"],
                    }
                )
            ],
        )
        await task_updater.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        pass

    async def __update_status(self, task_updater, msg):
        await task_updater.update_status(
            state=TaskState.TASK_STATE_WORKING,
            message=new_text_message(msg),
        )
