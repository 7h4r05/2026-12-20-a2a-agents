from a2a.types import AgentSkill

INPUT_MODES = ["text/plain"]

image_agent_skills = [
    AgentSkill(
        id="text-to-image",
        name="Text to image",
        description="Generates a PNG image from a text prompt. Each attempt is checked by an image "
        "validator; failed attempts are retried with feedback, up to a fixed number of "
        "attempts. Returns the image and JSON: passed (bool), attempts (number), "
        "missing (elements not found in the final image). If no attempt passes, "
        "returns the best one with passed set to false.",
        input_modes=INPUT_MODES,
        output_modes=["image/png", "application/json"],
        tags=["image", "image-generation"],
        examples=[
            "Generate a red lighthouse on a cliff at sunset",
            "Generate an image of three cats sitting on a tree",
        ],
    )
]
