import sqlite3, calendar
from contextlib import closing
from datetime import timedelta, date
from pathlib import Path
from statistics import median
from .timeline import local_days


def report(events, zone, minimum, through=None):
    if type(minimum) is not int or minimum < 1:
        raise ValueError("minimum must be positive seconds")
    raw = list(events)
    if not raw:
        raise ValueError("empty diary")
    all_days = local_days(raw, zone)
    end = through or max(all_days)
    days = {d: n for d, n in sorted(all_days.items()) if d <= end}
    active = [d for d, n in days.items() if n >= minimum]
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE plays(listener,day)")
        db.executemany(
            "INSERT INTO plays VALUES ('local',?)", [(d.isoformat(),) for d in active]
        )
        sql = (Path(__file__).parent.parent / "streaks.sql").read_text()
        longest = [dict(start=a, end=b, days=n) for _, a, b, n in db.execute(sql)]
    suffix = 0
    for d in reversed(active):
        if d != end - timedelta(days=suffix):
            break
        suffix += 1
    return dict(
        timezone=zone.key,
        through=end.isoformat(),
        minimum_seconds=minimum,
        seconds=sum(days.values()),
        qualifying_days=len(active),
        median_active_seconds=median(days[d] for d in active) if active else None,
        current=suffix,
        longest=longest,
        daily={d.isoformat(): v for d, v in days.items()},
    )


def month_grid(report, year, month):
    header = calendar.month_name[month] + " " + str(year)
    end = date.fromisoformat(report["through"])

    def cell(d):
        if not d:
            return "   "
        day = date(year, month, d)
        n = report["daily"].get(day.isoformat(), 0)
        mark = (
            " "
            if day > end
            else "#"
            if n >= report["minimum_seconds"]
            else "+"
            if n
            else "."
        )
        return f"{d:2}{mark}"

    out = [header, "Mo  Tu  We  Th  Fr  Sa  Su"]
    for week in calendar.Calendar().monthdayscalendar(year, month):
        out.append(" ".join(cell(d) for d in week).rstrip())
    return "\n".join(out)
