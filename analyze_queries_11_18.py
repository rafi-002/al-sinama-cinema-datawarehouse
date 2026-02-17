"""
Al Sinama Cinema Data Warehouse - Python Analysis for Queries 11-18
Demonstrates SQL + Python hybrid approach for data analysis
"""

import pyodbc
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import config

def get_connection():
    """Establish database connection"""
    if config.USE_WINDOWS_AUTH:
        conn_string = (
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={config.SERVER};'
            f'DATABASE={config.DATABASE};'
            f'Trusted_Connection=yes;'
        )
    else:
        conn_string = (
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={config.SERVER};'
            f'DATABASE={config.DATABASE};'
            f'UID={config.USERNAME};'
            f'PWD={config.PASSWORD};'
        )
    
    return pyodbc.connect(conn_string)

def query_11_cinema_ranking_by_city(conn):
    """
    Query 11: For each city, rank cinemas by total sales in 2018
    """
    print("\n" + "="*80)
    print("Query 11: Cinema Rankings by City (2018)")
    print("="*80)
    
    sql = """
    WITH CinemaSales2018 AS (
        SELECT 
            c.City,
            c.CinemaName,
            SUM(f.FinalPrice) AS TotalSales,
            COUNT(*) AS TicketsSold
        FROM dbo.FactTicketSales f
        INNER JOIN dbo.DimCinema c ON f.CinemaKey = c.CinemaKey
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
        WHERE d.Year = 2018 AND c.IsCurrent = 1
        GROUP BY c.City, c.CinemaName
    )
    SELECT 
        City,
        CinemaName,
        TotalSales,
        TicketsSold,
        RANK() OVER (PARTITION BY City ORDER BY TotalSales DESC) AS SalesRank
    FROM CinemaSales2018
    ORDER BY City, SalesRank
    """
    
    df = pd.read_sql(sql, conn)
    
    # Python processing: Top 3 cinemas per city
    print("\nTop 3 Cinemas per City:")
    top_3 = df[df['SalesRank'] <= 3]
    for city in top_3['City'].unique():
        city_data = top_3[top_3['City'] == city]
        print(f"\n{city}:")
        for _, row in city_data.iterrows():
            print(f"  {row['SalesRank']}. {row['CinemaName']}: QAR {row['TotalSales']:,.2f} ({row['TicketsSold']:,} tickets)")
    
    return df

def query_12_movie_ranking_by_director(conn):
    """
    Query 12: For each director, rank movies by sales for customers under 40
    """
    print("\n" + "="*80)
    print("Query 12: Movie Rankings by Director (Customers Under 40)")
    print("="*80)
    
    sql = """
    WITH MovieSalesUnder40 AS (
        SELECT 
            m.Director,
            m.MovieTitle,
            SUM(f.FinalPrice) AS TotalSales,
            COUNT(*) AS TicketsSold,
            AVG(DATEDIFF(YEAR, c.DateOfBirth, f.ShowDateTime)) AS AvgCustomerAge
        FROM dbo.FactTicketSales f
        INNER JOIN dbo.DimMovie m ON f.MovieKey = m.MovieKey
        INNER JOIN dbo.DimCustomer c ON f.CustomerKey = c.CustomerKey
        WHERE DATEDIFF(YEAR, c.DateOfBirth, f.ShowDateTime) < 40
            AND c.IsCurrent = 1
        GROUP BY m.Director, m.MovieTitle
    )
    SELECT 
        Director,
        MovieTitle,
        TotalSales,
        TicketsSold,
        CAST(AvgCustomerAge AS DECIMAL(5,1)) AS AvgCustomerAge,
        RANK() OVER (PARTITION BY Director ORDER BY TotalSales DESC) AS MovieRank
    FROM MovieSalesUnder40
    ORDER BY Director, MovieRank
    """
    
    df = pd.read_sql(sql, conn)
    
    # Python processing: Directors with most successful movies among youth
    print("\nDirectors with Top Movies for Youth Audience:")
    top_directors = df[df['MovieRank'] == 1].nlargest(10, 'TotalSales')
    for idx, row in top_directors.iterrows():
        print(f"  {row['Director']}: {row['MovieTitle']} - QAR {row['TotalSales']:,.2f}")
    
    return df

def query_13_browser_ranking_by_city(conn):
    """
    Query 13: For each city, rank browsers by transaction count (online only)
    """
    print("\n" + "="*80)
    print("Query 13: Browser Rankings by City (Online Transactions)")
    print("="*80)
    
    sql = """
    WITH BrowserTransactions AS (
        SELECT 
            c.City,
            f.BrowserType,
            COUNT(DISTINCT f.TransactionID) AS TransactionCount,
            COUNT(*) AS TicketCount
        FROM dbo.FactTicketSales f
        INNER JOIN dbo.DimCinema c ON f.CinemaKey = c.CinemaKey
        INNER JOIN dbo.DimSalesChannel sc ON f.SalesChannelKey = sc.SalesChannelKey
        WHERE sc.ChannelType = 'Online' 
            AND f.BrowserType IS NOT NULL
            AND c.IsCurrent = 1
        GROUP BY c.City, f.BrowserType
    )
    SELECT 
        City,
        BrowserType,
        TransactionCount,
        TicketCount,
        RANK() OVER (PARTITION BY City ORDER BY TransactionCount DESC) AS BrowserRank
    FROM BrowserTransactions
    ORDER BY City, BrowserRank
    """
    
    df = pd.read_sql(sql, conn)
    
    # Python processing: Most popular browser per city
    print("\nMost Popular Browser per City:")
    top_browsers = df[df['BrowserRank'] == 1]
    for _, row in top_browsers.iterrows():
        print(f"  {row['City']}: {row['BrowserType']} ({row['TransactionCount']:,} transactions)")
    
    return df

def query_14_top_movies_by_gender(conn):
    """
    Query 14: Top 10 movies in 2018 for male and female customers
    """
    print("\n" + "="*80)
    print("Query 14: Top 10 Movies by Gender (2018)")
    print("="*80)
    
    # Male customers
    sql_male = """
    WITH MaleMovies AS (
        SELECT 
            m.MovieTitle,
            m.Genre,
            COUNT(*) AS TicketsSold,
            SUM(f.FinalPrice) AS TotalRevenue
        FROM dbo.FactTicketSales f
        INNER JOIN dbo.DimMovie m ON f.MovieKey = m.MovieKey
        INNER JOIN dbo.DimCustomer c ON f.CustomerKey = c.CustomerKey
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
        WHERE d.Year = 2018 AND c.Gender = 'M' AND c.IsCurrent = 1
        GROUP BY m.MovieTitle, m.Genre
    )
    SELECT TOP 10
        MovieTitle,
        Genre,
        TicketsSold,
        TotalRevenue
    FROM MaleMovies
    ORDER BY TicketsSold DESC
    """
    
    # Female customers
    sql_female = """
    WITH FemaleMovies AS (
        SELECT 
            m.MovieTitle,
            m.Genre,
            COUNT(*) AS TicketsSold,
            SUM(f.FinalPrice) AS TotalRevenue
        FROM dbo.FactTicketSales f
        INNER JOIN dbo.DimMovie m ON f.MovieKey = m.MovieKey
        INNER JOIN dbo.DimCustomer c ON f.CustomerKey = c.CustomerKey
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
        WHERE d.Year = 2018 AND c.Gender = 'F' AND c.IsCurrent = 1
        GROUP BY m.MovieTitle, m.Genre
    )
    SELECT TOP 10
        MovieTitle,
        Genre,
        TicketsSold,
        TotalRevenue
    FROM FemaleMovies
    ORDER BY TicketsSold DESC
    """
    
    df_male = pd.read_sql(sql_male, conn)
    df_female = pd.read_sql(sql_female, conn)
    
    print("\nTop 10 Movies for Male Customers:")
    for idx, row in df_male.iterrows():
        print(f"  {idx+1}. {row['MovieTitle']} ({row['Genre']}): {row['TicketsSold']:,} tickets")
    
    print("\nTop 10 Movies for Female Customers:")
    for idx, row in df_female.iterrows():
        print(f"  {idx+1}. {row['MovieTitle']} ({row['Genre']}): {row['TicketsSold']:,} tickets")
    
    # Python analysis: Genre preferences by gender
    print("\nGenre Preferences:")
    male_genres = df_male.groupby('Genre')['TicketsSold'].sum().sort_values(ascending=False)
    female_genres = df_female.groupby('Genre')['TicketsSold'].sum().sort_values(ascending=False)
    
    print("  Male: ", ", ".join([f"{g} ({v:,})" for g, v in male_genres.head(3).items()]))
    print("  Female: ", ", ".join([f"{g} ({v:,})" for g, v in female_genres.head(3).items()]))
    
    return df_male, df_female

def query_15_top_cinemas_by_city(conn):
    """
    Query 15: Top 5 cinemas per city (2014-2018)
    """
    print("\n" + "="*80)
    print("Query 15: Top 5 Cinemas per City (2014-2018)")
    print("="*80)
    
    sql = """
    WITH CinemaSales2014to2018 AS (
        SELECT 
            c.City,
            c.CinemaName,
            COUNT(*) AS TotalTicketsSold,
            SUM(f.FinalPrice) AS TotalRevenue
        FROM dbo.FactTicketSales f
        INNER JOIN dbo.DimCinema c ON f.CinemaKey = c.CinemaKey
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
        WHERE d.Year BETWEEN 2014 AND 2018 AND c.IsCurrent = 1
        GROUP BY c.City, c.CinemaName
    ),
    RankedCinemas AS (
        SELECT 
            City,
            CinemaName,
            TotalTicketsSold,
            TotalRevenue,
            ROW_NUMBER() OVER (PARTITION BY City ORDER BY TotalTicketsSold DESC) AS CinemaRank
        FROM CinemaSales2014to2018
    )
    SELECT * FROM RankedCinemas
    WHERE CinemaRank <= 5
    ORDER BY City, CinemaRank
    """
    
    df = pd.read_sql(sql, conn)
    
    for city in df['City'].unique():
        city_data = df[df['City'] == city]
        print(f"\n{city}:")
        for _, row in city_data.iterrows():
            print(f"  {row['CinemaRank']}. {row['CinemaName']}: {row['TotalTicketsSold']:,} tickets (QAR {row['TotalRevenue']:,.2f})")
    
    return df

def query_16_moving_average_8weeks(conn):
    """
    Query 16: 8-week moving average of total sales for 2018
    """
    print("\n" + "="*80)
    print("Query 16: 8-Week Moving Average (2018)")
    print("="*80)
    
    sql = """
    WITH WeeklySales AS (
        SELECT 
            d.Year,
            d.WeekOfYear,
            MIN(d.FullDate) AS WeekStartDate,
            SUM(f.FinalPrice) AS WeeklySales
        FROM dbo.FactTicketSales f
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
        WHERE d.Year = 2018
        GROUP BY d.Year, d.WeekOfYear
    )
    SELECT 
        Year,
        WeekOfYear,
        WeekStartDate,
        WeeklySales,
        AVG(WeeklySales) OVER (
            ORDER BY WeekOfYear 
            ROWS BETWEEN 7 PRECEDING AND CURRENT ROW
        ) AS MovingAvg_8Weeks
    FROM WeeklySales
    ORDER BY WeekOfYear
    """
    
    df = pd.read_sql(sql, conn)
    
    # Python processing: Weeks with highest moving average
    print("\nTop 5 Weeks by 8-Week Moving Average:")
    top_weeks = df.nlargest(5, 'MovingAvg_8Weeks')
    for _, row in top_weeks.iterrows():
        print(f"  Week {row['WeekOfYear']}: QAR {row['MovingAvg_8Weeks']:,.2f} avg (Weekly: QAR {row['WeeklySales']:,.2f})")
    
    return df

def query_17_largest_moving_averages(conn):
    """
    Query 17: Largest three 4-week moving averages in 2018
    """
    print("\n" + "="*80)
    print("Query 17: Top 3 Largest 4-Week Moving Averages (2018)")
    print("="*80)
    
    sql = """
    WITH WeeklySales AS (
        SELECT 
            d.Year,
            d.WeekOfYear,
            MIN(d.FullDate) AS WeekStartDate,
            SUM(f.FinalPrice) AS WeeklySales
        FROM dbo.FactTicketSales f
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
        WHERE d.Year = 2018
        GROUP BY d.Year, d.WeekOfYear
    ),
    MovingAverages AS (
        SELECT 
            Year,
            WeekOfYear,
            WeekStartDate,
            WeeklySales,
            AVG(WeeklySales) OVER (
                ORDER BY WeekOfYear 
                ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
            ) AS MovingAvg_4Weeks
        FROM WeeklySales
    )
    SELECT TOP 3
        Year,
        WeekOfYear,
        WeekStartDate,
        WeeklySales,
        MovingAvg_4Weeks
    FROM MovingAverages
    ORDER BY MovingAvg_4Weeks DESC
    """
    
    df = pd.read_sql(sql, conn)
    
    print("\nTop 3 Largest 4-Week Moving Averages:")
    for idx, row in df.iterrows():
        print(f"  {idx+1}. Week {row['WeekOfYear']} ({row['WeekStartDate'].strftime('%Y-%m-%d')}): QAR {row['MovingAvg_4Weeks']:,.2f}")
    
    return df

def query_18_moving_average_by_city(conn):
    """
    Query 18: Largest 4-week moving average per city (2014-2018)
    """
    print("\n" + "="*80)
    print("Query 18: Largest 4-Week Moving Average per City (2014-2018)")
    print("="*80)
    
    sql = """
    WITH WeeklySalesByCity AS (
        SELECT 
            c.City,
            d.Year,
            d.WeekOfYear,
            MIN(d.FullDate) AS WeekStartDate,
            SUM(f.FinalPrice) AS WeeklySales
        FROM dbo.FactTicketSales f
        INNER JOIN dbo.DimCinema c ON f.CinemaKey = c.CinemaKey
        INNER JOIN dbo.DimDate d ON f.DateKey = d.DateKey
        WHERE d.Year BETWEEN 2014 AND 2018 AND c.IsCurrent = 1
        GROUP BY c.City, d.Year, d.WeekOfYear
    ),
    MovingAveragesByCity AS (
        SELECT 
            City,
            Year,
            WeekOfYear,
            WeekStartDate,
            WeeklySales,
            AVG(WeeklySales) OVER (
                PARTITION BY City
                ORDER BY Year, WeekOfYear 
                ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
            ) AS MovingAvg_4Weeks
        FROM WeeklySalesByCity
    ),
    MaxMovingAvgPerCity AS (
        SELECT 
            City,
            MAX(MovingAvg_4Weeks) AS MaxMovingAvg_4Weeks
        FROM MovingAveragesByCity
        GROUP BY City
    )
    SELECT 
        ma.City,
        ma.Year,
        ma.WeekOfYear,
        ma.WeekStartDate,
        ma.WeeklySales,
        ma.MovingAvg_4Weeks
    FROM MovingAveragesByCity ma
    INNER JOIN MaxMovingAvgPerCity max_ma ON ma.City = max_ma.City 
        AND ma.MovingAvg_4Weeks = max_ma.MaxMovingAvg_4Weeks
    ORDER BY ma.City, ma.Year, ma.WeekOfYear
    """
    
    df = pd.read_sql(sql, conn)
    
    print("\nPeak 4-Week Moving Average per City:")
    for _, row in df.iterrows():
        print(f"  {row['City']}: QAR {row['MovingAvg_4Weeks']:,.2f} (Week {row['WeekOfYear']}, {row['Year']})")
    
    return df

def main():
    """Main execution"""
    print("="*80)
    print("Al Sinama Cinema Data Warehouse - Advanced Analysis (Queries 11-18)")
    print("="*80)
    print(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Connect to database
        print("\nConnecting to database...")
        conn = get_connection()
        print("✓ Connected successfully!")
        
        # Execute all queries
        results = {}
        
        results['q11'] = query_11_cinema_ranking_by_city(conn)
        results['q12'] = query_12_movie_ranking_by_director(conn)
        results['q13'] = query_13_browser_ranking_by_city(conn)
        results['q14_male'], results['q14_female'] = query_14_top_movies_by_gender(conn)
        results['q15'] = query_15_top_cinemas_by_city(conn)
        results['q16'] = query_16_moving_average_8weeks(conn)
        results['q17'] = query_17_largest_moving_averages(conn)
        results['q18'] = query_18_moving_average_by_city(conn)
        
        # Close connection
        conn.close()
        
        print("\n" + "="*80)
        print("✓ All analyses completed successfully!")
        print("="*80)
        
        # Optional: Export results to Excel
        export_choice = input("\nExport results to Excel? (y/n): ").strip().lower()
        if export_choice == 'y':
            with pd.ExcelWriter('query_results_11_18.xlsx') as writer:
                results['q11'].to_excel(writer, sheet_name='Q11_Cinema_Rankings', index=False)
                results['q12'].to_excel(writer, sheet_name='Q12_Director_Movies', index=False)
                results['q13'].to_excel(writer, sheet_name='Q13_Browser_Rankings', index=False)
                results['q14_male'].to_excel(writer, sheet_name='Q14_Top_Movies_Male', index=False)
                results['q14_female'].to_excel(writer, sheet_name='Q14_Top_Movies_Female', index=False)
                results['q15'].to_excel(writer, sheet_name='Q15_Top_Cinemas', index=False)
                results['q16'].to_excel(writer, sheet_name='Q16_8Week_Moving_Avg', index=False)
                results['q17'].to_excel(writer, sheet_name='Q17_Top3_4Week_Avg', index=False)
                results['q18'].to_excel(writer, sheet_name='Q18_City_Moving_Avg', index=False)
            print("✓ Results exported to query_results_11_18.xlsx")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
