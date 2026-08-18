-- signup -> app opened -> first trip requested -> first trip completed,
-- cut by acquisition source. Run against data/quickride_sim.db

SELECT
  r.app_source,
  COUNT(DISTINCT r.rider_id) AS total_riders,
  COUNT(DISTINCT CASE WHEN e.event_type = 'first_trip_requested' THEN e.rider_id END) AS requested_trip,
  COUNT(DISTINCT CASE WHEN e.event_type = 'first_trip_completed' THEN e.rider_id END) AS completed_trip,
  ROUND(1.0 * COUNT(DISTINCT CASE WHEN e.event_type = 'first_trip_completed' THEN e.rider_id END)
        / COUNT(DISTINCT r.rider_id), 4) AS activation_rate
FROM riders r
LEFT JOIN events e ON r.rider_id = e.rider_id
GROUP BY r.app_source
ORDER BY activation_rate DESC;
