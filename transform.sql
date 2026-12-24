TRUNCATE trips, stations RESTART IDENTITY;
INSERT INTO stations (name, borough, latitude, longitude)
WITH all_positions AS (
    -- Chaque station vue comme départ
    SELECT
        start_station_name AS name,
        NULLIF(start_borough, '') AS borough,
        NULLIF(start_station_latitude, '')::float8 AS latitude,
        NULLIF(start_station_longitude, '')::float8 AS longitude
    FROM raw_trips

    UNION ALL

    -- Chaque station vue comme arrivée
    SELECT
        end_station_name,
        NULLIF(end_borough, ''),
        NULLIF(end_station_latitude, '')::float8,
        NULLIF(end_station_longitude, '')::float8
    FROM raw_trips
),
counted AS (
    -- Combien de fois chaque position apparaît
    SELECT name, borough, latitude, longitude, COUNT(*) AS nb
    FROM all_positions
    WHERE name <> ''
    GROUP BY name, borough, latitude, longitude
)
-- Une seule ligne par nom : avec arrondissement si possible, puis la plus fréquente
SELECT DISTINCT ON (LOWER(name)) name, borough, latitude, longitude
FROM counted
ORDER BY LOWER(name), (borough IS NULL), nb DESC;

CREATE UNIQUE INDEX IF NOT EXISTS idx_stations_name_lower ON stations (LOWER(name));

INSERT INTO trips (start_station_id, end_station_id, started_at, ended_at)
SELECT
    s.station_id,
    e.station_id,
    to_timestamp(r.started_at::bigint / 1000.0),
    to_timestamp(r.ended_at::bigint / 1000.0)
FROM raw_trips r
JOIN stations s ON LOWER(s.name) = LOWER(r.start_station_name)
LEFT JOIN stations e ON LOWER(e.name) = LOWER(r.end_station_name);

CREATE INDEX IF NOT EXISTS idx_trips_started_at ON trips (started_at);
ANALYZE trips;