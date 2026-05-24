-- Enhanced Earthquake Analytics Dataset
-- PRODUCTION VERSION: Risk classification includes depth constraints for accurate assessment

SELECT
  *,
  -- Magnitude classification with ordering
  CASE
    WHEN mag < 2.5 THEN 'Micro'
    WHEN mag >= 2.5 AND mag < 4.0 THEN 'Minor'
    WHEN mag >= 4.0 AND mag < 5.0 THEN 'Light'
    WHEN mag >= 5.0 AND mag < 6.0 THEN 'Moderate'
    WHEN mag >= 6.0 AND mag < 7.0 THEN 'Strong'
    WHEN mag >= 7.0 AND mag < 8.0 THEN 'Major'
    WHEN mag >= 8.0 THEN 'Great'
    ELSE 'Unknown'
  END AS magnitude_class,
  CASE
    WHEN mag < 2.5 THEN 1
    WHEN mag >= 2.5 AND mag < 4.0 THEN 2
    WHEN mag >= 4.0 AND mag < 5.0 THEN 3
    WHEN mag >= 5.0 AND mag < 6.0 THEN 4
    WHEN mag >= 6.0 AND mag < 7.0 THEN 5
    WHEN mag >= 7.0 AND mag < 8.0 THEN 6
    WHEN mag >= 8.0 THEN 7
    ELSE 0
  END AS magnitude_order,
  -- Depth classification with ordering
  CASE
    WHEN depth <= 70 THEN 'Shallow (0-70km)'
    WHEN depth > 70 AND depth <= 300 THEN 'Intermediate (70-300km)'
    WHEN depth > 300 THEN 'Deep (>300km)'
    ELSE 'Unknown'
  END AS depth_class,
  CASE
    WHEN depth <= 70 THEN 1
    WHEN depth > 70 AND depth <= 300 THEN 2
    WHEN depth > 300 THEN 3
    ELSE 0
  END AS depth_order,
  -- Risk level assessment with ordering
  -- PRODUCTION FIX: All risk categories now include depth constraints
  CASE
    WHEN mag >= 6.0 AND depth <= 70 THEN 'High Risk'
    WHEN mag >= 5.0 AND depth <= 70 THEN 'Moderate Risk'
    WHEN mag >= 4.0 AND depth <= 70 THEN 'Low Risk'  -- ✅ FIXED: Added depth constraint
    ELSE 'Minimal Risk'
  END AS risk_level,
  CASE
    WHEN mag >= 6.0 AND depth <= 70 THEN 1
    WHEN mag >= 5.0 AND depth <= 70 THEN 2
    WHEN mag >= 4.0 AND depth <= 70 THEN 3
    ELSE 4
  END AS risk_order,
  -- Geographic region extraction
  CASE
    WHEN place LIKE '%Alaska%' THEN 'Alaska'
    WHEN place LIKE '%California%' THEN 'California'
    WHEN place LIKE '%Hawaii%' THEN 'Hawaii'
    WHEN place LIKE '%Japan%' THEN 'Japan'
    WHEN place LIKE '%Mexico%' THEN 'Mexico'
    WHEN place LIKE '%Chile%' THEN 'Chile'
    WHEN place LIKE '%Indonesia%' THEN 'Indonesia'
    WHEN place LIKE '%Philippines%' THEN 'Philippines'
    WHEN place LIKE '%New Zealand%' THEN 'New Zealand'
    WHEN place LIKE '%Pacific%' THEN 'Pacific Ocean'
    WHEN place LIKE '%Atlantic%' THEN 'Atlantic Ocean'
    ELSE 'Other Region'
  END AS region,
  -- Time components
  DATE(time) AS event_date,
  HOUR(time) AS event_hour,
  DAYOFWEEK(time) AS day_of_week,
  -- Additional metrics
  CASE
    WHEN tsunami = 1 THEN 'Tsunami Risk'
    ELSE 'No Tsunami'
  END AS tsunami_risk,
  ABS(depth) AS depth_km,
  CASE
    WHEN alert = 'red' THEN 1
    WHEN alert = 'orange' THEN 2
    WHEN alert = 'yellow' THEN 3
    WHEN alert = 'green' THEN 4
    ELSE 5
  END AS alert_priority
FROM
  earthquake_data
