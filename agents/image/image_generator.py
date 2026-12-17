import asyncio
import tempfile
from pathlib import Path

from core.config import (
    MFLUX_BIN,
    IMAGE_HEIGHT,
    IMAGE_QUANTIZE,
    IMAGE_STEPS,
    IMAGE_WIDTH,
)


class ImageGenerator:
    async def generate_image(self, prompt: str, seed: int) -> bytes:
        """Runs the mflux CLI in a subprocess and returns the PNG bytes"""
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "image.png"
            process = await asyncio.create_subprocess_exec(
                MFLUX_BIN,
                "--prompt",
                prompt,
                "--width",
                str(IMAGE_WIDTH),
                "--height",
                str(IMAGE_HEIGHT),
                "--steps",
                str(IMAGE_STEPS),
                "--seed",
                str(seed),
                "-q",
                str(IMAGE_QUANTIZE),
                "--output",
                output,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await process.communicate()

            if process.returncode != 0:
                raise RuntimeError(
                    f"mflux failed ({process.returncode}): {stderr.decode(errors='replace')[-500:]}"
                )

            if not output.exists():
                raise RuntimeError("mflux finished, but didn't write the image")

            return output.read_bytes()
