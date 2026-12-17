from mcp.server import MCPServer
from mcp.server.mcpserver import Audio
from kokoro_onnx import Kokoro
import soundfile as sf
import io
from pathlib import Path


BASE = Path(__file__).resolve().parent

kokoro = Kokoro(
    str(BASE / "models" / "kokoro-v1.0.onnx"), str(BASE / "models" / "voices-v1.0.bin")
)
VOICE = kokoro.get_voices()[0]
mcp = MCPServer("Text-to-speech MCP")


@mcp.tool()
def synthesize(text: str, voice: str = VOICE) -> Audio:
    """Converts English text to speech and returns it as a WAV audio."""
    voice = voice if voice in kokoro.get_voices() else VOICE
    samples, sample_rate = kokoro.create(text, voice=voice, speed=1.0, lang="en-us")
    buffer = io.BytesIO()
    sf.write(buffer, samples, sample_rate, format="WAV")
    return Audio(data=buffer.getvalue(), format="wav")


if __name__ == "__main__":
    mcp.run()
