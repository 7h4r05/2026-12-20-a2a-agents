from typing import TypedDict


class StoryState(TypedDict):
    prompt: str  # user initial prompt
    image: bytes | None
    image_type: str | None  # "image/png" / "image/jpeg"
    description: str | None  # description of image
    story: str | None  # generated story
    audio: bytes | None  # generated audio
