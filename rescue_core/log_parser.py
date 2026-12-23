"""Bounded, privacy-preserving parsing for Apache and Nginx access logs."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
import re
from typing import Iterable, Iterator
from urllib.parse import urlsplit, urlunsplit

_LOG = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<date>[^]]+)\] "(?P<method>\S+) (?P<uri>[^ ]+)(?: HTTP/[^\"]+)?" (?P<status>\d{3}) (?P<size>\S+)'
)
_DATE = "%d/%b/%Y:%H:%M:%S %z"


@dataclass(frozen=True)
class LogEvent:
    path: str
    status: int
    occurred_at: datetime
    source: str


class LogLimitError(ValueError):
    """Raised when input exceeds the parser's resource limits."""


def redact_ip(value: str) -> str:
    """Replace an address with a stable, non-reversible digest."""
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]
    return f"ip:{digest}"


def _safe_path(uri: str) -> str:
    parts = urlsplit(uri)
    # Query strings can contain credentials and personal data; discard them.
    path = parts.path or "/"
    return urlunsplit(("", "", path, "", ""))


def parse_lines(
    lines: Iterable[str], *, max_lines: int = 100_000, max_line_bytes: int = 16_384,
    max_total_bytes: int = 16 * 1024 * 1024,
) -> Iterator[LogEvent]:
    """Yield valid Apache combined/Nginx-compatible records, skipping malformed ones."""
    if max_lines < 0 or max_line_bytes < 1 or max_total_bytes < 1:
        raise ValueError("limits must be positive")
    total = 0
    for number, raw in enumerate(lines):
        if number >= max_lines:
            raise LogLimitError("maximum log line count exceeded")
        line = raw.rstrip("\r\n")
        size = len(line.encode("utf-8"))
        total += size
        if size > max_line_bytes:
            raise LogLimitError("maximum log line length exceeded")
        if total > max_total_bytes:
            raise LogLimitError("maximum log size exceeded")
        match = _LOG.match(line)
        if not match:
            continue
        try:
            occurred_at = datetime.strptime(match["date"], _DATE)
            status = int(match["status"])
        except (ValueError, OverflowError):
            continue
        # Parse and validate the address but never return the raw value.
        source = redact_ip(match["ip"])
        yield LogEvent(_safe_path(match["uri"]), status, occurred_at, source)


def aggregate_not_found(events: Iterable[LogEvent]) -> list[dict[str, object]]:
    """Aggregate 404/410 requests by path and calendar date."""
    counts: dict[tuple[str, str, int], int] = {}
    for event in events:
        if event.status not in (404, 410):
            continue
        key = (event.occurred_at.date().isoformat(), event.path, event.status)
        counts[key] = counts.get(key, 0) + 1
    return [
        {"date": date, "path": path, "status": status, "count": count}
        for (date, path, status), count in sorted(counts.items())
    ]
