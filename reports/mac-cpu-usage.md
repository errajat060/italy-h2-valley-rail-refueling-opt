# macOS app CPU usage snapshot

- **Aggregate app CPU:** 2.60% of total logical-CPU capacity.
- **Captured:** 2026-12-28 01:42 UTC.

This is a single `ps` snapshot of processes owned by the current user whose executable path contains `.app/Contents/`, including matching helpers. The sum of their per-core CPU percentages is divided by the logical CPU count. It is an approximate recent CPU-use measure, not usage time, disk space, or a per-app breakdown. Apps not running and app processes outside those bundle paths are excluded. No app names or process paths are published.

Regenerate locally with `python3 src/mac_cpu_snapshot.py`; publish the resulting file only when you want to share a new aggregate snapshot.
