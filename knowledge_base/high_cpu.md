# High CPU Usage

Symptoms: cpu_usage_percent above 85%, status DEGRADED or CRITICAL, WARN/ERROR
logs mentioning "high memory usage" or "slow query".

Common root causes:
1. Unoptimized or missing database indexes causing slow queries that pile up.
2. A traffic spike without autoscaling configured.
3. A memory leak causing excessive garbage collection (CPU spent on GC).
4. A runaway background job or cron task stuck in a loop.

Suggested remediation: restart the affected service, check for slow query
logs, and verify autoscaling group limits. Avoid full server reboot unless
service restart does not resolve it.
