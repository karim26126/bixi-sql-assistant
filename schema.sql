DROP TABLE IF EXISTS trips, stations;
CREATE TABLE stations (
    station_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    borough TEXT,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL
);

CREATE TABLE trips(
    trip_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    start_station_id INTEGER NOT NULL REFERENCES stations(station_id),
    end_station_id INTEGER REFERENCES stations(station_id),
    started_at TIMESTAMPTZ NOT NULL,
    ended_at TIMESTAMPTZ
);