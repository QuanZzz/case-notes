# case-notes

A small legal case-notes service, built with Claude as my coding agent to practise AI-native development and MCP.

- **REST API** (`main.py`, FastAPI): create, list, search and read case notes.
- **MCP server** (`mcp_server.py`): exposes `search_cases`, `get_case` and `create_case` as tools, so Claude Desktop can answer questions like "Find cases about contract disputes" or "Create a case for Acme Inc" through the API.

Flow: Claude Desktop → MCP server (stdio) → HTTP → FastAPI. The MCP server holds no data; it only calls the API.

## How I direct the agent

- **`CLAUDE.md`** gives the agent the project map, commands, API/tool contracts, and rules for changes (small steps, test before "done", no real client data).
- **`/add-tool` command** (`.claude/commands/add-tool.md`): a repeatable workflow for adding a tool: spec first, then API + tests, then the MCP tool, then a local check, with a review stop after each step.
- **Hook** (`.claude/settings.json`): runs the test suite after every edit, so a broken change shows up right away instead of at the end.
- **Permissions**: test and read-only git commands are pre-approved; `.env` files are blocked from the agent's context.

One real example: `search_cases` failed in Claude Desktop while `get_case` worked. Instead of guessing, I called the tool function directly in Python. The traceback showed a typo in a variable name (`cleient`), not the return-type problem the agent first suspected. That step is now written into `CLAUDE.md` as the first debugging move.

## Run it

```bash
uv sync
uv run fastapi dev main.py     # API on http://127.0.0.1:8000
uv run pytest -q               # tests
uv run mcp_server.py           # only for debugging; Claude Desktop starts it for you
```

Claude Desktop config (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "case-notes": {
      "command": "/full/path/to/uv",
      "args": ["--directory", "/path/to/case-notes", "run", "mcp_server.py"]
    }
  }
}
```

Run `which uv` to get the full path; Claude Desktop may not find `uv` on its own.

Seed data is made up. Storage is in memory and resets on restart.

## Next steps

- Swap in-memory storage for PostgreSQL. The MCP server talks only to the API, so it would not need to change.
- Run the MCP server over HTTP so it can be deployed remotely instead of as a local subprocess.
