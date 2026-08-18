-- Core analysis: what did removing the pre-ride "advance tip" prompt do to
-- driver-assignment rate? This is NOT a randomized experiment -- the policy
-- change applied to the whole marketplace at once, there's no held-out
-- control group. Surge level stands in as a natural control instead: the
-- tip mechanism only ever mattered when supply was tight (high surge), so
-- low-surge trips act as a placebo group that shouldn't move much if the
-- ban's effect is real and not just a seasonal/other confound.
--
-- The actual difference-in-differences regression (with robust standard
-- errors) runs in the notebook -- SQLite can produce the group means below,
-- but not fit a regression.

SELECT
  CASE WHEN surge_multiplier >= 1.6 THEN 'high_surge'
       WHEN surge_multiplier < 1.3 THEN 'low_surge'
       ELSE 'mid_surge' END AS surge_bucket,
  pre_ban,
  COUNT(*) AS n_trips,
  ROUND(AVG(driver_assigned), 4) AS assignment_rate,
  ROUND(AVG(wait_min), 2) AS avg_wait_min
FROM trips
GROUP BY surge_bucket, pre_ban
ORDER BY surge_bucket, pre_ban DESC;


-- same thing collapsed to just high vs low surge, pre vs post, for a quick
-- read of the diff-in-diff by hand:
-- (pre_high - post_high) - (pre_low - post_low) = the causal estimate
SELECT
  CASE WHEN surge_multiplier >= 1.6 THEN 'high_surge' ELSE 'low_surge' END AS surge_bucket,
  pre_ban,
  ROUND(AVG(driver_assigned), 4) AS assignment_rate
FROM trips
WHERE surge_multiplier >= 1.6 OR surge_multiplier < 1.3
GROUP BY surge_bucket, pre_ban
ORDER BY surge_bucket, pre_ban DESC;
