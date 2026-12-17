from a2a.types import AgentSkill

INPUT_MODES = ["image/png", "image/jpeg", "text/plain"]

vision_agent_skills = [
    AgentSkill(
        id="validate-image",
        name="Validate image",
        description="Checks whether an image matches a text prompt. Send the image and the prompt "
        "it was generated from. The agent lists the elements the prompt requires and "
        "checks each one. Returns JSON: passed (bool, true only if every element is "
        "present), missing (list of absent elements), feedback (text to improve the "
        "next attempt).",
        input_modes=INPUT_MODES,
        output_modes=["application/json"],
        tags=["vision", "image-validation"],
        examples=[
            "Check that this image shows a red lighthouse on a cliff at sunset",
            "Does this image contain three cats sitting on a sofa?",
        ],
    ),
    AgentSkill(
        id="describe-image",
        name="Describe image",
        description=(
            "Describes what an image shows: objects, setting, colors in English "
            "plain text."
        ),
        input_modes=INPUT_MODES,
        output_modes=["text/plain"],
        tags=["vision", "image-description"],
        examples=["Describe this image"],
    ),
]
