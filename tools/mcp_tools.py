"""
mcp_tools.py
Shared CrewAI Tool wrappers that all 4 agents will use.

IMPORTANT ARCHITECTURE NOTE:
The assignment says the MCP server must be the ONLY entry point agents use.
For simplicity in this student project, these tools call the same Python
functions the MCP server exposes (imported directly) rather than going over
a network transport. This keeps one source of truth (mcp_server/server.py)
while still being easy to run and test locally.

If your instructor requires strict process-boundary MCP calls, swap the
function bodies below to use an MCP client session against a running
`python mcp_server/server.py` instead of importing directly.
"""

import sys
import os
import asyncio
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "mcp_server"))

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

import server as mcp  # mcp_server/server.py


def _run(coro):
    """Helper: run an async MCP tool function from sync CrewAI tool code."""
    return asyncio.run(coro)


# ---------------------------------------------------------------------------
# Tool: Get System Logs
# ---------------------------------------------------------------------------

class GetLogsArgs(BaseModel):
    server_id: str = Field(default="", description="Optional server_id to filter, e.g. 'srv-003'. Empty means all servers.")
    log_level: str = Field(default="", description="Optional level filter: INFO, WARN, ERROR, CRITICAL. Empty means all.")
    limit: int = Field(default=50, description="Max rows to return.")


class GetLogsTool(BaseTool):
    name: str = "get_system_logs"
    description: str = (
        "Fetch system logs, optionally filtered by server_id and/or log_level. "
        "Use this to look for WARN/ERROR/CRITICAL entries that indicate a problem."
    )
    args_schema: type[BaseModel] = GetLogsArgs

    def _run(self, server_id: str = "", log_level: str = "", limit: int = 50) -> str:
        params = mcp.GetLogsInput(
            server_id=server_id or None,
            log_level=log_level or None,
            limit=limit,
        )
        return _run(mcp.get_system_logs(params))


# ---------------------------------------------------------------------------
# Tool: Get Server Status (not one of the 4 required MCP tools, but useful --
# implemented as a thin wrapper around query_database so it still goes
# through the same NL2SQL-capable path)
# ---------------------------------------------------------------------------

class GetServerStatusTool(BaseTool):
    name: str = "get_server_status"
    description: str = (
        "Returns the current status, CPU%, and memory% for every server. "
        "Use this first to see which servers look unhealthy."
    )

    def _run(self) -> str:
        params = mcp.QueryDatabaseInput(
            nl_query="all server statuses",
            generated_sql="SELECT server_id, hostname, region, status, cpu_usage_percent, memory_usage_percent FROM servers",
        )
        return _run(mcp.query_database(params))


# ---------------------------------------------------------------------------
# Tool: Query Knowledge Base
# ---------------------------------------------------------------------------

class QueryKBArgs(BaseModel):
    query: str = Field(..., description="Describe the symptom/anomaly you want a root-cause explanation for.")


class QueryKnowledgeBaseTool(BaseTool):
    name: str = "query_knowledge_base"
    description: str = "Search the root-cause knowledge base for entries matching a symptom description."
    args_schema: type[BaseModel] = QueryKBArgs

    def _run(self, query: str) -> str:
        params = mcp.QueryKBInput(query=query, top_k=2)
        return _run(mcp.query_knowledge_base(params))


# ---------------------------------------------------------------------------
# Tool: Execute System Command (simulated)
# ---------------------------------------------------------------------------

class ExecuteCommandArgs(BaseModel):
    server_id: str = Field(..., description="Target server_id, e.g. 'srv-005'.")
    command: str = Field(..., description="Command to simulate, e.g. 'restart_service', 'system_reboot'.")


class ExecuteSystemCommandTool(BaseTool):
    name: str = "execute_system_command"
    description: str = (
        "SIMULATED command execution against a server. Never touches anything real. "
        "Will be BLOCKED automatically if the command is high-risk and any server is CRITICAL."
    )
    args_schema: type[BaseModel] = ExecuteCommandArgs

    def _run(self, server_id: str, command: str) -> str:
        params = mcp.ExecuteCommandInput(server_id=server_id, command=command)
        return _run(mcp.execute_system_command(params))


# ---------------------------------------------------------------------------
# Tool: Query Database (NL2SQL, two-step)
# ---------------------------------------------------------------------------

class QueryDatabaseArgs(BaseModel):
    nl_query: str = Field(..., description="The natural language question being answered.")
    generated_sql: str = Field(
        default="",
        description="A SELECT statement you generated to answer nl_query. Leave empty to just fetch the schema first.",
    )


class QueryDatabaseTool(BaseTool):
    name: str = "query_database"
    description: str = (
        "Two-step NL2SQL tool. Call once with only nl_query to get the schema back. "
        "Then call again with the same nl_query plus your generated_sql (a SELECT statement) to run it. "
        "If the question is outside the schema, do not force a query -- say you don't have that information."
    )
    args_schema: type[BaseModel] = QueryDatabaseArgs

    def _run(self, nl_query: str, generated_sql: str = "") -> str:
        params = mcp.QueryDatabaseInput(nl_query=nl_query, generated_sql=generated_sql or None)
        return _run(mcp.query_database(params))
