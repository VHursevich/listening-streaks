# Listening streaks

Run `python3 check.py` for a tiny listening diary. The two winning streaks for listener A have the same length, so both survive.

The interesting bit is the grouping key. Subtract the row number from the Julian day number. Consecutive days get the same key, and any missed day changes it. Repeated plays on the same day must collapse before numbering.

The input uses local dates, already converted to the listener’s time zone. The query returns the listener, inclusive start, inclusive end and length, ordered by listener and start.
