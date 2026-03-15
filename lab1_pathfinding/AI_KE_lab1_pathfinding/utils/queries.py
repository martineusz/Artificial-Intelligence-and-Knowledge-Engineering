STOPS_QUERY = """
    SELECT stop_id, stop_name, stop_lat, stop_lon, location_type, parent_station
    FROM stops
    WHERE COALESCE(location_type, 0) = 0
"""

EDGES_QUERY = """
    WITH params AS (
        SELECT CAST(? AS TEXT) AS service_date_yyyymmdd, CAST(? AS INTEGER) AS transfer_walk_min
    ),
    service_day AS (
        SELECT
            p.service_date_yyyymmdd AS yyyymmdd,
            substr(p.service_date_yyyymmdd, 1, 4) || '-' || substr(p.service_date_yyyymmdd, 5, 2) || '-' || substr(p.service_date_yyyymmdd, 7, 2) AS iso_date,
            p.transfer_walk_min AS transfer_walk_min
        FROM params p
    ),
    base_services AS (
        SELECT c.service_id
        FROM calendar c
        JOIN service_day sd
        WHERE printf('%08d', c.start_date) <= sd.yyyymmdd
          AND printf('%08d', c.end_date) >= sd.yyyymmdd
          AND CASE strftime('%w', sd.iso_date)
                WHEN '0' THEN c.sunday
                WHEN '1' THEN c.monday
                WHEN '2' THEN c.tuesday
                WHEN '3' THEN c.wednesday
                WHEN '4' THEN c.thursday
                WHEN '5' THEN c.friday
                WHEN '6' THEN c.saturday
              END = 1
    ),
    added_services AS (
        SELECT cd.service_id
        FROM calendar_dates cd
        JOIN service_day sd
        WHERE printf('%08d', cd.date) = sd.yyyymmdd
          AND cd.exception_type = 1
    ),
    removed_services AS (
        SELECT cd.service_id
        FROM calendar_dates cd
        JOIN service_day sd
        WHERE printf('%08d', cd.date) = sd.yyyymmdd
          AND cd.exception_type = 2
    ),
    active_services AS (
        SELECT service_id FROM base_services
        UNION
        SELECT service_id FROM added_services
        EXCEPT
        SELECT service_id FROM removed_services
    ),
    ride_edges AS (
        SELECT
            st1.stop_id            AS from_stop_id,
            st2.stop_id            AS to_stop_id,
            st1.departure_time_min AS dep_time_min,
            st2.arrival_time_min   AS arr_time_min,
            st1.trip_id            AS trip_id,
            COALESCE(NULLIF(TRIM(r.route_short_name), ''), NULLIF(TRIM(r.route_long_name), ''), t.route_id) AS route_name,
            t.service_id           AS service_id,
            'RIDE'                 AS edge_type,
            MAX(0, st2.arrival_time_min - st1.departure_time_min) AS travel_time_min
        FROM stop_times st1
        JOIN stop_times st2
            ON  st1.trip_id       = st2.trip_id
            AND st2.stop_sequence = st1.stop_sequence + 1
        JOIN trips  t ON st1.trip_id = t.trip_id
        JOIN active_services a ON t.service_id = a.service_id
        JOIN routes r ON t.route_id = r.route_id
    ),
    station_transfer_edges AS (
        SELECT
            s1.stop_id             AS from_stop_id,
            s2.stop_id             AS to_stop_id,
            0                      AS dep_time_min,
            sd.transfer_walk_min   AS arr_time_min,
            'TRANSFER'             AS trip_id,
            'TRANSFER'             AS route_name,
            'TRANSFER'             AS service_id,
            'TRANSFER'             AS edge_type,
            sd.transfer_walk_min   AS travel_time_min
        FROM stops s1
        JOIN stops s2
            ON COALESCE(NULLIF(s1.parent_station, ''), s1.stop_id) = COALESCE(NULLIF(s2.parent_station, ''), s2.stop_id)
           AND s1.stop_id <> s2.stop_id
        JOIN service_day sd
        WHERE COALESCE(s1.location_type, 0) = 0
          AND COALESCE(s2.location_type, 0) = 0
    ),
    same_stop_transfer_edges AS (
        SELECT
            s.stop_id              AS from_stop_id,
            s.stop_id              AS to_stop_id,
            0                      AS dep_time_min,
            0                      AS arr_time_min,
            'TRANSFER'             AS trip_id,
            'TRANSFER'             AS route_name,
            'TRANSFER'             AS service_id,
            'TRANSFER'             AS edge_type,
            0                      AS travel_time_min
        FROM stops s
        WHERE COALESCE(s.location_type, 0) = 0
    )
    SELECT * FROM ride_edges
    UNION ALL
    SELECT * FROM station_transfer_edges
    UNION ALL
    SELECT * FROM same_stop_transfer_edges
"""