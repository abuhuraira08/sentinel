"""
sentinel_mcp server
The ONE gatekeeper all 4 CrewAI agents must go through.
Exposes exactly 4 tools per the assignment spec:
  - get_system_logs()
  - execute_system_command()   (simulated / read-only, never actually runs anything)
  - query_knowledge_base()
  - query_database(nl_query)   (NL2SQL against system_telemetry.db)

Run it with:
    python server.py
"""

import sqlite3
import json
import os
from typing import Optional, List

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, ConfigDict

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "db", "system_telemetry.db")
KB_PATH = os.path.join(os.path.dirname(__file__), "..", "knowledge_base")

mcp = FastMCP("sentinel_mcp")

# Whitelisted schema -- the NL2SQL agent is only ever allowed to touch these.
# This is also what gets injected into the LLM prompt for NL2SQL translation.
SCHEMA_DESCRIPTION = """
Tables:

servers(server_id TEXT, hostname TEXT, region TEXT, status TEXT,
        cpu_usage_percent REAL, memory_usage_percent REAL)

logs(log_id INTEGER, server_id TEXT, timestamp TEXT, log_level TEXT,
     service_name TEXT, message TEXT)

incidents(incident_id TEXT, server_id TEXT, started_at TEXT,
          description TEXT, severity TEXT, status TEXT)
"""

# Any risky command name that Remediation Agent might try to invoke.
HIGH_RISK_COMMANDS = {"system_reboot", "force_restart", "shutdown", "delete_data"}


def _db_connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _is_load_critical() -> bool:
    """Checks if any server is currently in CRITICAL status - used by the
    safety guardrail to block high-risk commands during heavy DB load."""
    conn = _db_connect()
    row = conn.execute(
        "SELECT COUNT(*) as cnt FROM servers WHERE status = 'CRITICAL'"
    ).fetchone()
    conn.close()
    return row["cnt"] > 0


# ---------------------------------------------------------------------------
# Tool 1: get_system_logs
# ---------------------------------------------------------------------------

class GetLogsInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    server_id: Optional[str] = Field(
        default=None, description="Filter logs to a specific server_id, e.g. 'srv-003'. Omit for all servers."
    )
    log_level: Optional[str] = Field(
        default=None, description="Filter by level: INFO, WARN, ERROR, or CRITICAL. Omit for all levels."
    )
    limit: int = Field(default=50, ge=1, le=500, description="Max number of log rows to return.")


@mcp.tool(
    name="get_system_logs",
    annotations={"title": "Get System Logs", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True},
)
async def get_system_logs(params: GetLogsInput) -> str:
    """Fetch recent system logs, optionally filtered by server or severity level.
    Used by the Monitor Agent to detect anomalies.
    """
    conn = _db_connect()
    query = "SELECT * FROM logs WHERE 1=1"
    args = []
    if params.server_id:
        query += " AND server_id = ?"
        args.append(params.server_id)
    if params.log_level:
        query += " AND log_level = ?"
        args.append(params.log_level.upper())
    query += " ORDER BY timestamp DESC LIMIT ?"
    args.append(params.limit)

    rows = conn.execute(query, args).fetchall()
    conn.close()
    return json.dumps([dict(r) for r in rows], indent=2)


# ---------------------------------------------------------------------------
# Tool 2: execute_system_command (SIMULATED - never actually executes anything)
# ---------------------------------------------------------------------------

class ExecuteCommandInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    server_id: str = Field(..., description="Target server_id, e.g. 'srv-005'.")
    command: str = Field(..., description="Command name to simulate, e.g. 'restart_service', 'clear_cache', 'system_reboot'.")


@mcp.tool(
    name="execute_system_command",
    annotations={"title": "Execute System Command (Simulated)", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": False},
)
async def execute_system_command(params: ExecuteCommandInput) -> str:
    """SIMULATED command execution -- never actually touches any real system.
    Used by the Remediation Agent. Blocks high-risk commands whenever any
    server is in CRITICAL status (safety guardrail).
    """
    if params.command.lower() in HIGH_RISK_COMMANDS and _is_load_critical():
        return json.dumps({
            "status": "BLOCKED",
            "reason": f"'{params.command}' is high-risk and at least one server is currently CRITICAL. "
                      f"Refusing to execute until load stabilizes.",
        })

    return json.dumps({
        "status": "SIMULATED_SUCCESS",
        "server_id": params.server_id,
        "command": params.command,
        "note": "This is a simulated action. No real command was executed.",
    })


# ---------------------------------------------------------------------------
# Tool 3: query_knowledge_base (RAG)
# ---------------------------------------------------------------------------

class QueryKBInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(..., description="Natural language description of the symptom/anomaly to look up root causes for.")
    top_k: int = Field(default=2, ge=1, le=5, description="Number of matching knowledge base entries to return.")


@mcp.tool(
    name="query_knowledge_base",
    annotations={"title": "Query Knowledge Base", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True},
)
async def query_knowledge_base(params: QueryKBInput) -> str:
    """Searches the root-cause knowledge base for entries relevant to a symptom.
    Used by the Diagnostician Agent. This is a simple keyword-overlap search --
    swap in a real embedding/vector search (FAISS/Chroma) later if you want.
    """
    if not os.path.isdir(KB_PATH):
        return json.dumps({"error": f"Knowledge base folder not found at {KB_PATH}"})

    query_words = set(params.query.lower().split())
    scored = []
    for fname in os.listdir(KB_PATH):
        if not fname.endswith(".md"):
            continue
        with open(os.path.join(KB_PATH, fname), "r") as f:
            content = f.read()
        content_words = set(content.lower().split())
        overlap = len(query_words & content_words)
        if overlap > 0:
            scored.append((overlap, fname, content))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[: params.top_k]

    if not top:
        return json.dumps({"result": "No matching knowledge base entries found."})

    return json.dumps([{"file": f, "content": c} for _, f, c in top], indent=2)


# ---------------------------------------------------------------------------
# Tool 4: query_database (NL2SQL) - the Data Intelligence Agent's core tool
# ---------------------------------------------------------------------------

class QueryDatabaseInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nl_query: str = Field(..., description="A natural language question about servers, logs, or incidents.")
    generated_sql: Optional[str] = Field(
        default=None,
        description="The SQL your NL2SQL LLM step generated for this question. "
                    "If omitted, this tool just returns the schema for you to generate SQL against.",
    )


READ_ONLY_KEYWORDS_BLOCKED = ["drop", "delete", "update", "insert", "alter", "attach", "pragma"]


@mcp.tool(
    name="query_database",
    annotations={"title": "Query Database (NL2SQL)", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True},
)
async def query_database(params: QueryDatabaseInput) -> str:
    """Runs a natural-language question against system_telemetry.db.

    Workflow expected from the Data Intelligence Agent:
      1. Call this tool with only `nl_query` to get the schema.
      2. Have your LLM translate `nl_query` + schema into a SELECT statement.
      3. Call this tool again passing that SQL in `generated_sql` to execute it.

    Graceful degradation: if the question is clearly outside the schema
    (e.g. "what's the CEO's favorite color?"), do NOT force a query --
    the agent should just say it doesn't have that information.
    """
    if params.generated_sql is None:
        return json.dumps({
            "schema": SCHEMA_DESCRIPTION,
            "instructions": "Translate nl_query into a single read-only SELECT statement "
                            "using only the tables/columns above, then call this tool again "
                            "with generated_sql set.",
        })

    sql = params.generated_sql.strip()
    sql_lower = sql.lower()

    if not sql_lower.startswith("select"):
        return json.dumps({"error": "Only SELECT statements are allowed.", "rejected_sql": sql})

    if any(word in sql_lower for word in READ_ONLY_KEYWORDS_BLOCKED):
        return json.dumps({"error": "Query contains a disallowed keyword.", "rejected_sql": sql})

    try:
        conn = _db_connect()
        rows = conn.execute(sql).fetchall()
        conn.close()
        return json.dumps({
            "sql_executed": sql,
            "results": [dict(r) for r in rows],
        }, indent=2)
    except sqlite3.Error as e:
        return json.dumps({
            "error": f"SQL execution failed: {str(e)}",
            "rejected_sql": sql,
            "hint": "This likely means the question is outside the schema. "
                    "Respond gracefully instead of retrying blindly.",
        })


if __name__ == "__main__":
    mcp.run()
