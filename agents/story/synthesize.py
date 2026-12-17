import base64
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from core.config import TTS_PYTHON, TTS_SERVER


async def synthesize(text: str) -> bytes:
    params = StdioServerParameters(command=str(TTS_PYTHON), args=[str(TTS_SERVER)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("synthesize", {"text": text})
    if result.isError:
        raise RuntimeError(f"TTS failed: {result.content}")
    for content in result.content:
        if content.type == "audio":
            return base64.b64decode(content.data)
    raise RuntimeError("TTS returned no audio")
