# Database Connection Pool Exhaustion

Symptoms: CRITICAL logs mentioning "connection pool exhausted", server status
CRITICAL, memory_usage_percent very high, service_name db-conn-pool.

Common root causes:
1. Connections not being released properly after use (connection leak).
2. Traffic spike exceeding configured pool size.
3. Long-running queries holding connections open.

Suggested remediation: increase pool size temporarily, restart the
connection pool manager, and identify long-running queries to kill.
system_reboot should be blocked while this incident is active since the
database is under critical load.
