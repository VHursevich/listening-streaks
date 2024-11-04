import argparse, csv, json
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from datetime import date
from .timeline import records
from .summary import report, month_grid


def main():
    p = argparse.ArgumentParser(
        description="Merge overlapping playback logs into one local calendar"
    )
    p.add_argument("files", type=Path, nargs="+")
    p.add_argument("--zone", required=True)
    p.add_argument("--through", type=date.fromisoformat)
    p.add_argument("--minimum", type=int, default=300)
    p.add_argument("--month", help="YYYY-MM")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    try:
        zone = ZoneInfo(a.zone)
        events = []
        for file in a.files:
            with file.open(newline="", encoding="utf-8-sig") as stream:
                events.extend(records(stream))
        stats = report(events, zone, a.minimum, a.through)
        if a.json:
            print(json.dumps(stats, indent=2))
        else:
            if a.month:
                start = date.fromisoformat(a.month + "-01")
                print(month_grid(stats, start.year, start.month))
                print("# qualified   + below minimum   . quiet\n")
            print("Through", stats["through"], a.zone)
            print("Total seconds", stats["seconds"])
            print("Current run", stats["current"])
            for row in stats["longest"]:
                print("Longest", row["days"], row["start"], "to", row["end"])
    except (OSError, csv.Error, ValueError, ZoneInfoNotFoundError, OverflowError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
