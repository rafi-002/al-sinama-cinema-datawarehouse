/*
============================================================
Al Sinama Cinema Data Warehouse - Analysis Queries 11-18
============================================================
Advanced Analytics: Rankings, Moving Averages, and Window Functions
Database: AlSinamaDW_v2
*/

USE AlSinamaDW_v2;
GO

-- ============================================================
-- Query 11: Rank cinemas by city based on total sales in 2018
-- ============================================================
SELECT 
    c.City,
    c.CinemaName,
    SUM(f.FinalPrice) AS TotalSales,
    RANK() OVER (PARTITION BY c.City ORDER BY SUM(f.FinalPrice) DESC) AS CinemaRank
FROM 
    dbo.FactTicketSales f
    INNER JOIN dbo.DimCinema c ON f.CinemaKey = c.CinemaKey
    INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
WHERE 
    d.Year = 2018
    AND c.IsCurrent = 1
GROUP BY 
    c.City, c.CinemaName
ORDER BY 
    c.City, CinemaRank;
GO

-- ============================================================
-- Query 12: Rank movies by director for customers under 40
-- ============================================================
SELECT 
    m.Director,
    m.MovieTitle,
    SUM(f.FinalPrice) AS TotalSales,
    RANK() OVER (PARTITION BY m.Director ORDER BY SUM(f.FinalPrice) DESC) AS MovieRank
FROM 
    dbo.FactTicketSales f
    INNER JOIN dbo.DimMovie m ON f.MovieKey = m.MovieKey
    INNER JOIN dbo.DimCustomer cu ON f.CustomerKey = cu.CustomerKey
    INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
WHERE 
    -- Calculate age at time of purchase
    DATEDIFF(YEAR, cu.DateOfBirth, d.FullDate) < 40
    AND m.IsCurrent = 1
    AND cu.IsCurrent = 1
GROUP BY 
    m.Director, m.MovieTitle
ORDER BY 
    m.Director, MovieRank;
GO

-- ============================================================
-- Query 13: Rank browsers by city for online transactions
-- ============================================================
SELECT 
    c.City,
    f.BrowserType,
    COUNT(DISTINCT f.TransactionID) AS TotalTransactions,
    RANK() OVER (PARTITION BY c.City ORDER BY COUNT(DISTINCT f.TransactionID) DESC) AS BrowserRank
FROM 
    dbo.FactTicketSales f
    INNER JOIN dbo.DimCinema c ON f.CinemaKey = c.CinemaKey
    INNER JOIN dbo.DimSalesChannel sc ON f.SalesChannelKey = sc.SalesChannelKey
WHERE 
    sc.ChannelType = 'Online'
    AND f.BrowserType IS NOT NULL
    AND c.IsCurrent = 1
GROUP BY 
    c.City, f.BrowserType
ORDER BY 
    c.City, BrowserRank;
GO

-- ============================================================
-- Query 14: Top 10 movies in 2018 by gender
-- ============================================================
-- Top 10 for Male customers
SELECT TOP 10
    'Male' AS Gender,
    m.MovieTitle,
    COUNT(f.TicketID) AS TotalTickets,
    ROW_NUMBER() OVER (ORDER BY COUNT(f.TicketID) DESC) AS MovieRank
FROM 
    dbo.FactTicketSales f
    INNER JOIN dbo.DimMovie m ON f.MovieKey = m.MovieKey
    INNER JOIN dbo.DimCustomer cu ON f.CustomerKey = cu.CustomerKey
    INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
WHERE 
    d.Year = 2018
    AND cu.Gender = 'M'
    AND m.IsCurrent = 1
    AND cu.IsCurrent = 1
GROUP BY 
    m.MovieTitle
ORDER BY 
    TotalTickets DESC;

-- Top 10 for Female customers
SELECT TOP 10
    'Female' AS Gender,
    m.MovieTitle,
    COUNT(f.TicketID) AS TotalTickets,
    ROW_NUMBER() OVER (ORDER BY COUNT(f.TicketID) DESC) AS MovieRank
FROM 
    dbo.FactTicketSales f
    INNER JOIN dbo.DimMovie m ON f.MovieKey = m.MovieKey
    INNER JOIN dbo.DimCustomer cu ON f.CustomerKey = cu.CustomerKey
    INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
WHERE 
    d.Year = 2018
    AND cu.Gender = 'F'
    AND m.IsCurrent = 1
    AND cu.IsCurrent = 1
GROUP BY 
    m.MovieTitle
ORDER BY 
    TotalTickets DESC;
GO

-- ============================================================
-- Query 15: Top 5 cinemas per city (2014-2018)
-- ============================================================
WITH CinemaTickets AS (
    SELECT 
        c.City,
        c.CinemaName,
        COUNT(f.TicketID) AS TotalTickets,
        ROW_NUMBER() OVER (PARTITION BY c.City ORDER BY COUNT(f.TicketID) DESC) AS CinemaRank
    FROM 
        dbo.FactTicketSales f
        INNER JOIN dbo.DimCinema c ON f.CinemaKey = c.CinemaKey
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
    WHERE 
        d.Year BETWEEN 2014 AND 2018
        AND c.IsCurrent = 1
    GROUP BY 
        c.City, c.CinemaName
)
SELECT 
    City,
    CinemaName,
    TotalTickets,
    CinemaRank
FROM 
    CinemaTickets
WHERE 
    CinemaRank <= 5
ORDER BY 
    City, CinemaRank;
GO

-- ============================================================
-- Query 16: 8-week moving average of total sales in 2018
-- ============================================================
WITH WeeklySales AS (
    SELECT 
        d.Year,
        d.WeekOfYear,
        SUM(f.FinalPrice) AS WeeklyTotal
    FROM 
        dbo.FactTicketSales f
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
    WHERE 
        d.Year = 2018
    GROUP BY 
        d.Year, d.WeekOfYear
)
SELECT 
    Year,
    WeekOfYear,
    WeeklyTotal,
    AVG(WeeklyTotal) OVER (
        ORDER BY WeekOfYear 
        ROWS BETWEEN 7 PRECEDING AND CURRENT ROW
    ) AS MovingAverage_8Weeks
FROM 
    WeeklySales
ORDER BY 
    WeekOfYear;
GO

-- ============================================================
-- Query 17: Largest 3 4-week moving averages in 2018
-- ============================================================
WITH WeeklySales AS (
    SELECT 
        d.Year,
        d.WeekOfYear,
        SUM(f.FinalPrice) AS WeeklyTotal
    FROM 
        dbo.FactTicketSales f
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
    WHERE 
        d.Year = 2018
    GROUP BY 
        d.Year, d.WeekOfYear
),
MovingAverages AS (
    SELECT 
        Year,
        WeekOfYear,
        WeeklyTotal,
        AVG(WeeklyTotal) OVER (
            ORDER BY WeekOfYear 
            ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
        ) AS MovingAverage_4Weeks
    FROM 
        WeeklySales
)
SELECT TOP 3
    Year,
    WeekOfYear,
    WeeklyTotal,
    MovingAverage_4Weeks
FROM 
    MovingAverages
WHERE
    -- Only consider weeks where we have a full 4-week window
    WeekOfYear >= 4
ORDER BY 
    MovingAverage_4Weeks DESC;
GO

-- ============================================================
-- Query 18: Largest 4-week moving average per city (2010-2018)
-- ============================================================
WITH WeeklyCitySales AS (
    SELECT 
        c.City,
        d.Year,
        d.WeekOfYear,
        SUM(f.FinalPrice) AS WeeklyTotal
    FROM 
        dbo.FactTicketSales f
        INNER JOIN dbo.DimCinema c ON f.CinemaKey = c.CinemaKey
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
    WHERE 
        d.Year BETWEEN 2010 AND 2018
        AND c.IsCurrent = 1
    GROUP BY 
        c.City, d.Year, d.WeekOfYear
),
CityMovingAverages AS (
    SELECT 
        City,
        Year,
        WeekOfYear,
        WeeklyTotal,
        AVG(WeeklyTotal) OVER (
            PARTITION BY City 
            ORDER BY Year, WeekOfYear 
            ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
        ) AS MovingAverage_4Weeks
    FROM 
        WeeklyCitySales
)
SELECT 
    City,
    MAX(MovingAverage_4Weeks) AS LargestMovingAverage_4Weeks
FROM 
    CityMovingAverages
GROUP BY 
    City
ORDER BY 
    LargestMovingAverage_4Weeks DESC;
GO

/*
============================================================
EXECUTION NOTES:
============================================================
1. All queries use window functions (RANK, ROW_NUMBER, AVG OVER)
2. Query 11: Rankings reset per city (PARTITION BY)
3. Query 12: Age calculated at purchase time using DATEDIFF
4. Query 13: Requires BrowserType column in FactTicketSales
5. Query 14: Separate results for Male and Female customers
6. Query 15: Uses CTE with ROW_NUMBER for top-N per group
7. Query 16: 8-week rolling window (current + 7 preceding)
8. Query 17: 4-week rolling window, filters to full windows only
9. Query 18: City-level partitioning for moving averages

PERFORMANCE TIPS:
- Indexes on DateKey, CinemaKey, MovieKey, CustomerKey recommended
- For Query 13, index on (SalesChannelKey, BrowserType) helps
- Moving average queries benefit from covering indexes
- Consider materialized views for frequently run queries

DATA REQUIREMENTS:
- At least 2 years of data for meaningful moving averages
- IsCurrent flags must be maintained for SCD Type 2 dimensions
- BrowserType populated for online transactions only
============================================================
*/
