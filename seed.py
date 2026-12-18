"""Load sample (synthetic) incident history. Run once: python seed.py"""
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv()
import memory  # noqa: E402

INCIDENTS = [
    ("INC-101", "2026-09-03", "checkout-api returned 503s. Cause: Postgres connection pool exhausted after a deploy added an unclosed session. Restarting pods FAILED (recurred in 10 min). Rolling back the deploy WORKED."),
    ("INC-108", "2026-10-11", "payments-worker lag over 40k messages. Cause: one poison message retried forever. Scaling consumers FAILED. Moving the message to the dead-letter queue WORKED."),
    ("INC-115", "2026-11-02", "checkout-api p99 latency 8s. Cause: Redis evicting keys at maxmemory. Raising maxmemory and adding TTLs WORKED."),
    ("INC-121", "2026-11-27", "auth-service 401 spike. Cause: clock drift on two nodes made tokens look expired. Rotating signing keys FAILED. Fixing NTP sync WORKED."),
]

memory.setup()
for doc_id, date, text in INCIDENTS:
    memory.retain(f"{doc_id}: {text}", doc_id,
                  datetime.fromisoformat(date).replace(tzinfo=timezone.utc))
    print("retained", doc_id)
