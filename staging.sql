DROP TABLE IF EXISTS raw_trips;
CREATE UNLOGGED TABLE raw_trips (
    start_station_name TEXT,
    start_borough TEXT,
    start_station_latitude TEXT,
    start_station_longitude TEXT,
    end_station_name TEXT,
    end_borough TEXT,
    end_station_latitude TEXT,
    end_station_longitude TEXT,
    started_at TEXT,
    ended_at TEXT
);