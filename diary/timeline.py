from datetime import datetime, timezone, timedelta
from collections import Counter
import csv


def instant(text):
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    value = datetime.fromisoformat(text)
    if value.tzinfo is None or value.microsecond:
        raise ValueError("use whole seconds with an explicit UTC offset")
    return value.astimezone(timezone.utc)


def records(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != ["start", "seconds"]:
        raise ValueError("expected start,seconds")
    for timestamp, length in rows:
        start = instant(timestamp)
        duration = int(length)
        if duration <= 0 or duration > 86400:
            raise ValueError("duration must be from 1 to 86400 seconds")
        yield start, start + timedelta(seconds=duration)


def union(intervals):
    def utc(a, b):
        if a.microsecond or b.microsecond or a.tzinfo is None or b.tzinfo is None:
            raise ValueError("use aware whole-second timestamps")
        return a.astimezone(timezone.utc), b.astimezone(timezone.utc)

    merged = []
    for a, b in sorted(utc(*pair) for pair in intervals):
        if b <= a:
            raise ValueError("invalid interval")
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    return merged


def local_days(intervals, zone):
    """Cut UTC spans at changes of local date, never assume a 24-hour day."""

    def signature(when):
        local = when.astimezone(zone)
        return local.date(), local.utcoffset()

    days = Counter()
    for a, b in union(intervals):
        while a < b:
            current = signature(a)
            day = current[0]
            span = min(int((b - a).total_seconds()), 3600)
            if signature(a + timedelta(seconds=span - 1)) != current:
                # A rollback just after midnight can return to the same date.
                # Include the offset so the intervening minutes remain visible.
                lo, hi = 0, span - 1
                while lo + 1 < hi:
                    mid = (lo + hi) // 2
                    if signature(a + timedelta(seconds=mid)) == current:
                        lo = mid
                    else:
                        hi = mid
                span = hi
            days[day] += span
            a += timedelta(seconds=span)
    return days
