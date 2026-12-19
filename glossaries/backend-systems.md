# Seed Glossary: Backend & Systems (`backend-systems`)

Lazy-loaded only when the active role matches `backend`, `systems`, `api`, or `infra`.

| Raw Phrase Pattern | Technical Term | Mandatory Guardrail |
| --- | --- | --- |
| double click\|double-click\|charged twice\|clicked twice\|double charge | Idempotency Keys (`Idempotency-Key` header + deduplication store) | Return original response on replay without re-executing side effects |
| duplicate webhook\|webhook sent twice\|repeat webhook\|webhook retries | Webhook Idempotency + Database Unique Constraints + Atomic Transactions | Reject or short-circuit duplicate event IDs inside a single DB transaction |
| stop api abuse\|too many requests\|block spam | Token-Bucket Rate Limiting (`HTTP 429` + `Retry-After`) | Scope rate limits per client key with clean error payloads |
| slow database\|query takes forever\|speed up reads | Indexed Query Plan + Read-Through Caching (TTL / cache invalidation) | Benchmark query latency before and after indexing |
| save offline\|local only\|no internet | Local-First Persistence (SQLite / WAL mode) | Guarantee crash-safe atomic writes |
