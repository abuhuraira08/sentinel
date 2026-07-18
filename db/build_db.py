"""
build_db.py
Creates a mock system_telemetry.db so you can start coding immediately.
Swap this out for the real DB later -- your code won't need to change
as long as table/column names match.

Run it with:
    python build_db.py
"""

import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = "system_telemetry.db"

SERVERS = [
    ("srv-001", "web-frontend-01", "us-east-1", "ACTIVE", 45.2, 60.1),
    ("srv-002", "web-frontend-02", "us-east-1", "ACTIVE", 38.7, 55.0),
    ("srv-003", "api-gateway-01", "us-east-1", "DEGRADED", 92.5, 88.3),
    ("srv-004", "api-gateway-02", "us-west-2", "ACTIVE", 51.0, 62.4),
    ("srv-005", "db-primary-01", "us-east-1", "CRITICAL", 97.8, 95.1),
    ("srv-006", "db-replica-01", "us-east-1", "ACTIVE", 40.3, 58.9),
    ("srv-007", "cache-redis-01", "us-west-2", "ACTIVE", 22.1, 30.5),
    ("srv-008", "worker-queue-01", "us-west-2", "DEGRADED", 88.4, 70.2),
    ("srv-009", "auth-service-01", "eu-west-1", "ACTIVE", 33.6, 44.7),
    ("srv-010", "cdn-edge-01", "eu-west-1", "ACTIVE", 15.9, 20.3),
]

LOG_LEVELS = ["INFO", "WARN", "ERROR", "CRITICAL"]
SERVICES = ["nginx", "auth-svc", "payment-svc", "order-svc", "db-conn-pool", "cache-mgr"]
MESSAGES = {
    "INFO": ["Health check passed", "Request processed", "Cache refreshed", "Connection established"],
    "WARN": ["High memory usage detected", "Slow query detected", "Connection pool nearing limit"],
    "ERROR": ["Failed to connect to database", "Timeout waiting for upstream", "Auth token validation failed"],
    "CRITICAL": ["Database connection pool exhausted", "Out of memory", "Service unresponsive"],
}

INCIDENTS = [
    ("inc-001", "srv-005", "2026-07-05 02:14:00", "Database connection pool exhaustion", "HIGH", "RESOLVED"),
    ("inc-002", "srv-003", "2026-07-06 14:32:00", "API gateway high CPU / degraded latency", "MEDIUM", "OPEN"),
    ("inc-003", "srv-008", "2026-07-06 09:05:00", "Worker queue backlog growing", "MEDIUM", "OPEN"),
    ("inc-004", "srv-005", "2026-06-29 18:47:00", "Disk I/O saturation on primary DB", "HIGH", "RESOLVED"),
]


def build():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.executescript("""
    DROP TABLE IF EXISTS servers;
    DROP TABLE IF EXISTS logs;
    DROP TABLE IF EXISTS incidents;

    CREATE TABLE servers (
        server_id TEXT PRIMARY KEY,
        hostname TEXT NOT NULL,
        region TEXT NOT NULL,
        status TEXT NOT NULL,
        cpu_usage_percent REAL NOT NULL,
        memory_usage_percent REAL NOT NULL
    );

    CREATE TABLE logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        server_id TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        log_level TEXT NOT NULL,
        service_name TEXT NOT NULL,
        message TEXT NOT NULL,
        FOREIGN KEY (server_id) REFERENCES servers(server_id)
    );

    CREATE TABLE incidents (
        incident_id TEXT PRIMARY KEY,
        server_id TEXT NOT NULL,
        started_at TEXT NOT NULL,
        description TEXT NOT NULL,
        severity TEXT NOT NULL,
        status TEXT NOT NULL,
        FOREIGN KEY (server_id) REFERENCES servers(server_id)
    );
    """)

    c.executemany(
        "INSERT INTO servers VALUES (?, ?, ?, ?, ?, ?)", SERVERS
    )

    # generate ~150 fake log rows spread over the last 3 days
    base_time = datetime(2026, 7, 4, 0, 0, 0)
    log_rows = []
    for _ in range(150):
        server_id = random.choice(SERVERS)[0]
        ts = base_time + timedelta(minutes=random.randint(0, 3 * 24 * 60))
        level = random.choices(LOG_LEVELS, weights=[60, 20, 15, 5])[0]
        service = random.choice(SERVICES)
        message = random.choice(MESSAGES[level])
        log_rows.append((server_id, ts.strftime("%Y-%m-%d %H:%M:%S"), level, service, message))

    c.executemany(
        "INSERT INTO logs (server_id, timestamp, log_level, service_name, message) VALUES (?, ?, ?, ?, ?)",
        log_rows,
    )

    c.executemany(
        "INSERT INTO incidents VALUES (?, ?, ?, ?, ?, ?)", INCIDENTS
    )

    conn.commit()
    conn.close()
    print(f"Built {DB_PATH} with {len(SERVERS)} servers, {len(log_rows)} logs, {len(INCIDENTS)} incidents.")


if __name__ == "__main__":
    build()
