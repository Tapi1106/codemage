-- One day of one room. The tables are temporary, so every run starts empty.
CREATE TEMP TABLE bookings (
    id TEXT PRIMARY KEY,
    start_minute INTEGER NOT NULL,
    end_minute INTEGER NOT NULL,
    CHECK (0 <= start_minute AND start_minute < end_minute AND end_minute <= 1440)
);

-- The command being handled, already split into its parts. It holds one row.
CREATE TEMP TABLE request (
    name TEXT,
    id TEXT,
    start_minute INTEGER,
    end_minute INTEGER,
    number INTEGER,
    skip_id TEXT,          -- this booking does not count as a conflict
    error TEXT
);

-- Bookings that collide with the time asked for.
CREATE TEMP VIEW clashes AS
SELECT other.id, other.start_minute, other.end_minute
FROM bookings AS other, request AS r
WHERE r.start_minute <= other.end_minute
  AND other.start_minute <= r.end_minute
  AND other.id IS NOT r.skip_id;

-- Free time between the bookings. Only positive gaps are valid slots.
CREATE TEMP VIEW gaps AS
WITH edges AS (
    SELECT 0 AS start_minute, COALESCE(MIN(start_minute), 1440) AS end_minute
    FROM bookings
    UNION ALL
    SELECT end_minute, COALESCE(LEAD(start_minute) OVER (ORDER BY start_minute), 1440)
    FROM bookings
)
SELECT start_minute, end_minute
FROM edges
WHERE start_minute < end_minute;
