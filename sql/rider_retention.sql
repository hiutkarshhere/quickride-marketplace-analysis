-- Lighter-touch than the ban analysis, but still worth having: does a rider
-- keep requesting trips after their first one? Repeat-rider rate, not
-- broken into weekly cohorts here since the marketplace-matching story is
-- the main event in this project -- this is a supporting metric, not the
-- headline.

WITH trip_counts AS (
  SELECT rider_id, COUNT(*) AS n_trips
  FROM trips
  WHERE status = 'completed'
  GROUP BY rider_id
)
SELECT
  COUNT(*) AS riders_with_a_completed_trip,
  SUM(CASE WHEN n_trips >= 2 THEN 1 ELSE 0 END) AS repeat_riders,
  ROUND(1.0 * SUM(CASE WHEN n_trips >= 2 THEN 1 ELSE 0 END) / COUNT(*), 4) AS repeat_rate
FROM trip_counts;

-- same cut by city tier
WITH trip_counts AS (
  SELECT t.rider_id, r.city_tier, COUNT(*) AS n_trips
  FROM trips t
  JOIN riders r ON t.rider_id = r.rider_id
  WHERE t.status = 'completed'
  GROUP BY t.rider_id, r.city_tier
)
SELECT
  city_tier,
  COUNT(*) AS riders,
  ROUND(AVG(CASE WHEN n_trips >= 2 THEN 1.0 ELSE 0.0 END), 4) AS repeat_rate
FROM trip_counts
GROUP BY city_tier
ORDER BY repeat_rate DESC;
