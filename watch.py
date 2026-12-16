"""Waits for alert events and prints the runbook for each one. Shows what a client receives, without a model."""
import asyncio
import sys

from fastmcp import Client
from fastmcp_events import EventsClientExtension, list_events, subscribe_events


async def main(name: str | None) -> None:
    async with Client("http://127.0.0.1:8765/mcp", extensions=[EventsClientExtension()]) as client:
        print("events:", ", ".join(e.name for e in await list_events(client)), flush=True)
        async for event in subscribe_events(client, "alert.fired", {"name": name} if name else None):
            print(f"event: {event.name} {event.data}", flush=True)
            runbook = await client.call_tool("find_runbook", {"alert": event.data["name"]})
            print(runbook.data, flush=True)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else None))
