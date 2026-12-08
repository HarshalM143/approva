# Performance testing

## Local smoke benchmark

Executed against a locally started Uvicorn API using SQLite and the `/health` endpoint.

| Metric | Result |
|---|---:|
| Concurrent workers | 10 |
| Requests | 100 |
| Successful responses | 100 |
| Failed responses | 0 |
| Throughput | 1,564.62 requests/sec |
| p50 latency | 3.71 ms |
| p95 latency | 21.42 ms |
| Maximum latency | 30.14 ms |

This is a small local smoke test of a lightweight endpoint. It is not a production capacity claim and does not measure database-heavy workflows, PostgreSQL behavior, or sustained traffic.

## Reproduce

Start the API, then run:

`python scripts/load_test.py --url http://127.0.0.1:8000 --users 10 --requests 100`

The script reports throughput, p50/p95/max latency, and errors.

## Recommended release benchmark

1. Use PostgreSQL, not SQLite.
2. Generate realistic concurrent login, list, create, decision, and audit traffic.
3. Increase concurrency gradually (10, 25, 50, 100+).
4. Record CPU, memory, database connections, query latency, and error rates.
5. Repeat tests and compare p95/p99 latency.

## Included tuning

- SQLAlchemy connection pre-ping
- Indexed foreign keys and status field
- Eager loading for request, approver, owner, and audit relationships
- Bounded list endpoint (200 records)
- PostgreSQL row-level locking for approval decisions
- Nginx login request limiting in the bundled web container
