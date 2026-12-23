import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "redirect_rescue.settings")

from datetime import timezone

from rescue_core.log_parser import LogLimitError, aggregate_not_found, parse_lines


def test_combined_records_repeat_and_aggregate_by_date():
    lines = [
        '203.0.113.5 - - [21/Dec/2026:10:11:12 +0000] "GET /old?a=secret HTTP/1.1" 404 12 "-" "agent"',
        '203.0.113.5 - - [21/Dec/2026:10:11:13 +0000] "GET /old HTTP/1.1" 404 12 "-" "agent"',
        '198.51.100.7 - - [22/Dec/2026:10:11:13 +0000] "GET /old HTTP/1.1" 410 12 "-" "agent"',
    ]
    events = list(parse_lines(lines))
    assert events[0].path == "/old"
    assert events[0].source != "203.0.113.5"
    assert events[0].occurred_at.tzinfo == timezone.utc
    assert aggregate_not_found(events) == [
        {"date": "2026-12-21", "path": "/old", "status": 404, "count": 2},
        {"date": "2026-12-22", "path": "/old", "status": 410, "count": 1},
    ]


def test_nginx_style_and_malformed_records():
    lines = [
        'not a log record',
        '192.0.2.1 - - [21/Dec/2026:10:11:12 +0000] "GET /ok HTTP/1.1" 200 2',
        '192.0.2.1 - - [bad] "GET /bad HTTP/1.1" 404 2',
    ]
    events = list(parse_lines(lines))
    assert len(events) == 1
    assert events[0].path == "/ok"


def test_limits_reject_oversized_input():
    try:
        list(parse_lines(["xx"], max_line_bytes=1))
    except LogLimitError:
        pass
    else:
        raise AssertionError("oversized input was accepted")
