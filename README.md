# alert-runbook-events

An MCP server that tells your agent when an alert fires, and gives it the runbook.

When Prometheus Alertmanager posts an alert to `/alerts`, the server sends an `alert.fired` event to every subscribed MCP client, using the MCP Events extension. A client such as Claude Code then calls `find_runbook` and tells you the first step, without you asking.

Alert names and instances that are not plain identifiers are rejected with a 422 before any client sees them, so text written into an alert cannot steer the agent.

Built with FastMCP 4.2.10 and `fastmcp-events`. Events are experimental in both the MCP spec and Claude Code.

## Run it

```sh
uv run server.py
```

In a second terminal, watch the events without a model:

```sh
uv run watch.py
```

In a third, fire an alert the way Alertmanager would:

```sh
./fire.sh NodeDiskUsageHigh db-1
```

## Use it from Claude Code

Needs Claude Code 2.1.345 or later, a claude.ai sign-in on a Pro, Max or Ultra plan, and an interactive terminal session.

```sh
CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1 claude --setting-sources project,local
```

Approve the `runbooks` server, then ask Claude to subscribe to `alert.fired`.

## Files

| File | What it is |
| --- | --- |
| `server.py` | The MCP server: the `alert.fired` event, the `find_runbook` tool and the `/alerts` webhook |
| `watch.py` | A client that subscribes and prints each event with its runbook |
| `fire.sh` | Sends the JSON that Alertmanager sends |
| `runbooks/` | Three sample runbooks |
| `.mcp.json` | Adds the server to Claude Code in this folder |
