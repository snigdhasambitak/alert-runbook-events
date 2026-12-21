"""An MCP server that sends an event when an alert fires, and serves the runbook for it."""
from __future__ import annotations

import hmac
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError
from starlette.requests import Request
from starlette.responses import JSONResponse

from fastmcp import FastMCP
from fastmcp_events import EventsExtension

RUNBOOKS = Path(__file__).parent / "runbooks"
TOKEN_FILE = Path(__file__).parent / "alerts.token"
if not TOKEN_FILE.is_file():
    raise SystemExit("Create the token first: openssl rand -hex 32 > alerts.token")
TOKEN = TOKEN_FILE.read_text().strip()

mcp = FastMCP("runbooks")
events = EventsExtension()
mcp.add_extension(events)


@events.event("alert.fired")
class AlertFired(BaseModel):
    """An on-call alert started firing. Call find_runbook with its name to get the steps."""

    name: str = Field(pattern=r"^[A-Za-z0-9_]{1,100}$")
    instance: str = Field(pattern=r"^[A-Za-z0-9.:_-]{1,253}$")

    def for_subscription(self, name: str | None = None) -> AlertFired | None:
        return self if name in (None, self.name) else None


@mcp.tool(annotations={"readOnlyHint": True})
def find_runbook(alert: str) -> str:
    """The runbook for an alert, by the alert's exact name."""
    for path in sorted(RUNBOOKS.glob("*.md")):
        if f"Alert: `{alert}`" in path.read_text():
            return path.read_text()
    return f"No runbook found for {alert}."


@mcp.custom_route("/alerts", methods=["POST"])
async def alerts(request: Request) -> JSONResponse:
    """Takes the webhook that Prometheus Alertmanager sends."""
    if not hmac.compare_digest(request.headers.get("authorization", ""), f"Bearer {TOKEN}"):
        return JSONResponse({"error": "missing or wrong token"}, status_code=401)
    firing = [a["labels"] for a in (await request.json())["alerts"] if a["status"] == "firing"]
    sent, rejected = 0, 0
    for labels in firing:
        try:
            alert = AlertFired(name=labels["alertname"], instance=labels.get("instance", "unknown"))
        except ValidationError:
            rejected += 1
            continue
        await events.emit(alert)
        sent += 1
    return JSONResponse({"sent": sent, "rejected": rejected}, status_code=422 if rejected else 200)


if __name__ == "__main__":
    mcp.run("http", host="127.0.0.1", port=8765, allowed_hosts=["host.docker.internal"])
