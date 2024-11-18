# Did Monday break the streak?

A desktop log shows four minutes on Monday. A phone adds another two minutes inside the same interval. At a five-minute minimum, Monday still breaks the streak.

~~~sh
python3 -m diary examples/desk.csv examples/phone.csv --zone Europe/Berlin --month 2024-10
~~~

~~~text
October 2024
Mo  Tu  We  Th  Fr  Sa  Su
     1.  2.  3.  4.  5.  6.
 7.  8.  9. 10. 11. 12. 13.
14. 15. 16. 17. 18. 19. 20.
21. 22. 23. 24. 25# 26# 27#
28+ 29# 30# 31#

Longest 3 2024-10-25 to 2024-10-27
Longest 3 2024-10-29 to 2024-10-31
~~~

A hash marks a qualifying day, a plus marks a shorter one, and a dot means there is no recorded time. With --minimum 240 the two longest runs join into one seven-day streak.

## Bring a diary

Use one or more UTF-8 CSV files for a single listener with headers start,seconds. Timestamps need ISO 8601 offsets or Z and whole seconds. A playback interval can last up to 86,400 seconds. Only the time range matters. You can leave titles and account identifiers out of the input.

The two 02:05 readings from October 27 occur an hour apart because their offsets differ. Both count. Duplicate exports and simultaneous playback count once. The program merges intervals in UTC, then splits them at changes of local date in the selected IANA zone. Calendar days can have 23 or 25 hours.

The SQL groups qualifying dates by Julian day minus row number. Consecutive days share a key. Dense ranking retains ties. By default the current streak ends at the last recorded date. Set --through 2024-11-01 to include the first silent day. The --month flag only changes the calendar display. Add --json for daily seconds and streak dates.

Run `python3 check.py` for the standalone SQL example. Run `python3 -m unittest` for midnight, both clock changes, leap day and overlapping exports. Requires Python 3.10+ with SQLite window functions and time zone data.
