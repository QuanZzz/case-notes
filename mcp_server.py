import httpx
from mcp.server.mcpserver import MCPServer

API_BASE = "http://127.0.0.1:8000"

mcp = MCPServer("case-notes", instructions="Search and read legal case notes.")

@mcp.tool()
async def search_cases(query: str = "") -> list[dict]:
    """Search case notes by keyword in the title or notes. An empty query returns all cases."""
    params = {"q": query} if query else None
    async with httpx.AsyncClient() as client:
      r = await client.get(f"{API_BASE}/cases", params=params)
      r.raise_for_status()
      return r.json()

@mcp.tool()
async def get_case(case_id: int) -> dict:
    """Get one case by its id."""
    async with httpx.AsyncClient() as client:
      r = await client.get(f"{API_BASE}/cases/{case_id}")
      if r.status_code == 404:
        return {"error": f"Case {case_id} not found"}
      r.raise_for_status()
      return r.json()

@mcp.tool()
async def create_case(title: str, client_name: str, notes: str = "") -> dict:
    """Create a new case. title and client_name are required; notes is optional. Returns the created case with its id."""
    async with httpx.AsyncClient() as client:
      r = await client.post(f"{API_BASE}/cases", json={"title": title, "client": client_name, "notes": notes})
      r.raise_for_status()
      return r.json()


if __name__ == "__main__":
  mcp.run(transport="stdio")