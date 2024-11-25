from zoneinfo import ZoneInfo
from datetime import date, timedelta
from pathlib import Path
import io, random, unittest
from diary.timeline import records, local_days, instant
from diary.summary import report, month_grid

BERLIN = ZoneInfo("Europe/Berlin")


def logs():
    events = []
    for path in Path("examples").glob("*.csv"):
        with path.open() as f:
            events.extend(records(f))
    return events


class Calendar(unittest.TestCase):
    def test_tied(self):
        r = report(logs(), BERLIN, 300)
        self.assertEqual((r["seconds"], r["current"]), (3175, 3))
        self.assertEqual(len(r["longest"]), 2)
        self.assertIn("28+", month_grid(r, 2024, 10))

    def test_quiet_today(self):
        r = report(logs(), BERLIN, 300, date(2024, 11, 1))
        self.assertEqual(r["current"], 0)

    def test_midnight(self):
        r = local_days(
            [(instant("2024-02-28T23:59:30Z"), instant("2024-02-29T00:00:15Z"))],
            ZoneInfo("UTC"),
        )
        self.assertEqual(list(r.values()), [30, 15])

    def test_short_day(self):
        a = instant("2024-03-31T00:00:00+01:00")
        r = local_days([(a, a + timedelta(days=1))], BERLIN)
        self.assertEqual(list(r.values()), [23 * 3600, 3600])

    def test_long_day(self):
        a = instant("2024-10-27T00:00:00+02:00")
        r = local_days([(a, a + timedelta(hours=25))], BERLIN)
        self.assertEqual(list(r.values()), [25 * 3600])

    def test_same_wall_time(self):
        r = report(logs(), BERLIN, 300)
        self.assertEqual(r["daily"]["2024-10-27"], 540)

    def test_reject(self):
        for row in [
            "2024-01-01T10:00:00,15",
            "2024-01-01T10:00:00Z,0",
            "2024-01-01T10:00:00.5Z,30",
        ]:
            with self.assertRaises(ValueError):
                list(records(io.StringIO("start,seconds\n" + row)))

    def test_no_qualifying_days(self):
        self.assertFalse(report(logs(), BERLIN, 3600)["longest"])

    def test_second_by_second(self):
        rng = random.Random(12)
        t = instant("2024-10-26T21:59:00Z")
        for _ in range(40):
            events = []
            truth = set()
            for _ in range(12):
                a = rng.randrange(200)
                b = a + rng.randrange(1, 80)
                events.append((t + timedelta(seconds=a), t + timedelta(seconds=b)))
                truth.update(range(a, b))
            result = local_days(events, BERLIN)
            self.assertEqual(sum(result.values()), len(truth))
            self.assertEqual(result[date(2024, 10, 26)], sum(i < 60 for i in truth))


class MidnightRollback(unittest.TestCase):
    def test_newfoundland(self):
        start = instant("2006-10-29T02:00:00Z")
        zone = ZoneInfo("America/St_Johns")
        days = local_days([(start, start + timedelta(hours=1))], zone)
        self.assertEqual(days, {date(2006, 10, 28): 3540, date(2006, 10, 29): 60})

    def test_repeated_hour_as_wall_times(self):
        a = instant("2024-10-27T00:30:00Z")
        b = instant("2024-10-27T01:30:00Z")
        days = local_days([(a.astimezone(BERLIN), b.astimezone(BERLIN))], BERLIN)
        self.assertEqual(sum(days.values()), 3600)
