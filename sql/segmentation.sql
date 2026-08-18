-- Driver-assignment rate and wait time, cut by city tier and trip type.
-- Post-ban data only (current state of the marketplace) -- the pre/post
-- comparison itself lives in ban_impact_analysis.sql, this file is about
-- where the marketplace stands today, segment by segment.

SELECT
  city_tier,
  COUNT(*) AS n_trips,
  ROUND(AVG(driver_assigned), 4) AS assignment_rate,
  ROUND(AVG(wait_min), 2) AS avg_wait_min
FROM trips
WHERE pre_ban = 0
GROUP BY city_tier
ORDER BY assignment_rate DESC;

SELECT
  trip_type,
  COUNT(*) AS n_trips,
  ROUND(AVG(driver_assigned), 4) AS assignment_rate
FROM trips
WHERE pre_ban = 0
GROUP BY trip_type
ORDER BY assignment_rate DESC;

SELECT
  status,
  COUNT(*) AS n_trips,
  ROUND(COUNT(*) * 1.0 / (SELECT COUNT(*) FROM trips WHERE pre_ban = 0), 4) AS share
FROM trips
WHERE pre_ban = 0
GROUP BY status
ORDER BY n_trips DESC;
