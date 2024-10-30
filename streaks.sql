WITH days AS (SELECT DISTINCT listener, day FROM plays),
blocks AS (
 SELECT *, julianday(day)-row_number() OVER (PARTITION BY listener ORDER BY day) AS block
 FROM days
), streaks AS (
 SELECT listener,min(day) AS start,max(day) AS finish,count(*) AS len
 FROM blocks GROUP BY listener,block
), ranked AS (
 SELECT *,dense_rank() OVER (PARTITION BY listener ORDER BY len DESC) AS place
 FROM streaks
)
SELECT listener,start,finish,len FROM ranked WHERE place=1 ORDER BY listener,start;
