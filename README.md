# Sentinel — Progress So Far

## What's built and tested
- `db/build_db.py` — generates a mock `system_telemetry.db` (servers, logs, incidents tables).
  Run `python db/build_db.py` to (re)create it.
- `mcp_server/server.py` — the MCP gatekeeper with all 4 required tools:
  - `get_system_logs` — tested, returns filtered log rows
  - `execute_system_command` — tested, simulated only, blocks high-risk commands during CRITICAL load
  - `query_knowledge_base` — tested, keyword-search over `knowledge_base/*.md`
  - `query_database` — tested, two-step NL2SQL flow (get schema -> run generated SELECT), blocks
    non-SELECT / disallowed keywords, fails gracefully on bad SQL
- `knowledge_base/` — 3 starter root-cause docs (high CPU, connection pool exhaustion, auth failures)

## Important note on the database
You didn't have the real `system_telemetry.db` — the uploaded `.doc` was corrupted, not a real
SQLite file. This mock DB matches the schema from the assignment (servers, logs tables) with a
reasonable `incidents` table added. Swap in the real file later if you get it — no code changes
needed as long as table/column names match.

## Not built yet (next steps)
1. **CrewAI agents** (Monitor, Diagnostician, Remediation, Data Intelligence) — each needs to call
   into this MCP server's tools.
2. **LangGraph loop** (Monitor -> Diagnose -> Remediate -> Verify, retry on failure).
3. **NL2SQL LLM step** — right now `query_database` expects you to pass in `generated_sql` yourself;
   your Data Intelligence Agent's LLM call needs to generate that SQL from `nl_query` + the schema
   this tool returns.
4. **LangSmith tracing** — set env vars, run one NL2SQL query, screenshot the trace.
5. **Post-Mortem report + workflow diagram** (the two written deliverables).

## Running the MCP server
```
pip install -r requirements.txt
python mcp_server/server.py
```
