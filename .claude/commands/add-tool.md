---
description: Add a new MCP tool backed by a new API endpoint, step by step
argument-hint: <what the tool should do>
---

Add an MCP tool that does: $ARGUMENTS

Follow CLAUDE.md and work in this order. Stop after each step and show me the diff before going on.

1. Spec first. Write the endpoint (method, path, inputs, outputs, error cases) and the tool signature and docstring. Ask me if anything is unclear. Do not write code yet.
2. API. Add the endpoint to `main.py` with Pydantic validation. Add tests in `tests/test_api.py`, including the error and edge cases (empty input, not found, duplicates). Run `uv run pytest -q`.
3. Tool. Add the tool to `mcp_server.py`. Return a readable error dict instead of raising for expected failures like 404.
4. Check. Call the new tool once locally with the command in CLAUDE.md and show me the output.
5. Summary. List what changed, and anything you were not sure about.
