from a2a.types import AgentSkill

INPUT_MODES = ["text/plain", "image/png", "image/jpeg"]

story_agent_skills = [
    AgentSkill(
        id="create-story",
        name="Create story",
        description="Writes a short story in English from a text prompt. The image is optional. "
        "With an image, the story is based on the scene in the image and is also read "
        "aloud: returns the story text and a WAV recording. Without an image, returns "
        "the story text only. The agent does not generate images: to get a story about a "
        "new image, generate the image first and send it here.",
        input_modes=INPUT_MODES,
        output_modes=["text/plain", "audio/wav"],
        tags=["story", "story-generation", "text-to-speech"],
        examples=[
            "Write a story about bread",
            "Create a story about this image",
        ],
    )
]
