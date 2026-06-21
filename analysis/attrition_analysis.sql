-- =============================================================================
-- HR Attrition Analysis in SQL
-- Mirrors the Python/Power BI analysis on the cleaned HR dataset.
-- Assumes a table `hr_data` loaded from data/HR_Attrition_clean.csv.
-- Written in standard SQL (tested logic; adjust syntax per dialect).
-- =============================================================================

-- 1. Overall attrition rate -------------------------------------------------
SELECT
    COUNT(*)                                             AS total_employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)  AS leavers,
    ROUND(100.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 1)                                 AS attrition_rate_pct
FROM hr_data;

-- 2. Attrition rate by department ------------------------------------------
SELECT
    Department,
    COUNT(*)                                             AS headcount,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)  AS leavers,
    ROUND(100.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 1)                                 AS attrition_rate_pct
FROM hr_data
GROUP BY Department
ORDER BY attrition_rate_pct DESC;

-- 3. Attrition rate by job role (highest-risk roles) -----------------------
SELECT
    JobRole,
    COUNT(*)                                             AS headcount,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)  AS leavers,
    ROUND(100.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 1)                                 AS attrition_rate_pct
FROM hr_data
GROUP BY JobRole
ORDER BY attrition_rate_pct DESC;

-- 4. The "big three" drivers -----------------------------------------------
-- 4a. Overtime
SELECT
    OverTime,
    ROUND(100.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 1)                                 AS attrition_rate_pct
FROM hr_data
GROUP BY OverTime
ORDER BY attrition_rate_pct DESC;

-- 4b. Tenure band
SELECT
    CASE
        WHEN YearsAtCompany <= 2  THEN '0-2 yrs'
        WHEN YearsAtCompany <= 5  THEN '3-5 yrs'
        WHEN YearsAtCompany <= 10 THEN '6-10 yrs'
        ELSE '10+ yrs'
    END                                                  AS tenure_band,
    ROUND(100.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 1)                                 AS attrition_rate_pct
FROM hr_data
GROUP BY 1
ORDER BY attrition_rate_pct DESC;

-- 4c. Income band
SELECT
    CASE
        WHEN MonthlyIncome <  3000  THEN '<3K'
        WHEN MonthlyIncome <  6000  THEN '3K-6K'
        WHEN MonthlyIncome < 10000  THEN '6K-10K'
        ELSE '10K+'
    END                                                  AS income_band,
    ROUND(100.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 1)                                 AS attrition_rate_pct
FROM hr_data
GROUP BY 1
ORDER BY attrition_rate_pct DESC;

-- 5. Estimated cost of attrition -------------------------------------------
-- Replacement cost = annual salary x seniority multiplier, charged only for leavers.
SELECT
    SUM(
        CASE WHEN Attrition = 'Yes'
             THEN MonthlyIncome * 12 *
                  CASE JobLevel
                      WHEN 1 THEN 0.50
                      WHEN 2 THEN 0.75
                      WHEN 3 THEN 1.00
                      WHEN 4 THEN 1.50
                      WHEN 5 THEN 2.00
                      ELSE 1.00
                  END
             ELSE 0 END
    )                                                    AS estimated_cost_of_attrition
FROM hr_data;
