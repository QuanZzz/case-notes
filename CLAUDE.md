# CLAUDE.md

Project instructions for Claude Code. Read this before making changes.

## What this project is

A small legal case-notes service with two parts:

- `main.py`: a FastAPI app that stores case notes in memory and exposes a REST API.
- `mcp_server.py`: an MCP server (stdio) that wraps the API so Claude Desktop / Claude Code can search and read cases as tools.

The MCP server is a thin client. All data and business rules live in the API; the MCP tools only call it.

## Commands

- Install deps: `uv sync`
- Run the API (auto-reload): `uv run fastapi dev main.py` (serves on http://127.0.0.1:8000)
- Run the MCP server: `uv run mcp_server.py` (the API must be running first)
- Run tests: `uv run pytest -q`
- Call a tool locally without Claude, to see the real error:
  `uv run python -c "import asyncio, mcp_server; print(asyncio.run(mcp_server.search_cases('contract')))"`

## API

| Method | Path | Notes |
| --- | --- | --- |
| GET | `/cases?q=` | Case-insensitive keyword match on `title` or `notes`. No `q` returns all. |
| GET | `/cases/{id}` | 404 if missing. |
| POST | `/cases` | Body: `title` (1–200 chars), `client`, `notes`. Returns 201 with the new id. |

## MCP tools

- `search_cases(query: str = "")` → list of cases
- `get_case(case_id: int)` → one case, or `{"error": ...}` when not found (do not raise on 404; return a message the model can read)

## Rules for changes

- Work in small steps. One endpoint or one tool per change, with a test, so each diff is easy to review and roll back.
- When adding an MCP tool, add the API endpoint first, test it, then add the tool. Tool docstrings are what the model sees: write them as clear instructions (what it does, what an empty argument means).
- Keep input validation in the Pydantic models in `main.py`, not in the MCP layer.
- Don't add a database or auth unless asked. Storage is in-memory on purpose.
- Never put real client names or confidential case details in seed data, tests or commits. Use made-up examples only.
- Before saying a change is done: run `uv run pytest -q`, and for MCP changes, call the tool once locally with the command above.

## Debugging tips

- If a tool fails in Claude Desktop, call the function directly first (command above). The Python traceback is clearer than the client's error. Read it from the bottom up.
- MCP server code changes need a full restart of Claude Desktop (Cmd + Q). `fastapi dev` reloads by itself; the MCP server does not.
- Claude Desktop logs: `~/Library/Logs/Claude/mcp-server-case-notes.log`
- `mcp` 2.x imports from `mcp.server.mcpserver` (`MCPServer`), not the old `FastMCP` path.
