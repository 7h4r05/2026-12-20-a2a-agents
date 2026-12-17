from a2a.types import AgentSkill

INPUT_MODES = ["text/plain"]

story_text_agent_skills = [
    AgentSkill(
        id="write-story",
        name="Write story",
        description=(
            "Writes a short English story (120-200 words, plain prose, no Markdown) "
            "from a topic or a description of a scene or image. Returns plain text."
        ),
        input_modes=INPUT_MODES,
        output_modes=["text/plain"],
        tags=["story", "story-generation"],
        examples=[
            "A story about bread",
            "Three dogs are eating a meal. There's a tiger in the corner of the dark room.",
        ],
    )
]
