# Al Sinama Cinema - ROLAP Data Warehouse

## Overview
This project contains a complete ROLAP (Relational Online Analytical Processing) schema design for **Al Sinama Cinema**, a fictional cinema operator in Qatar. The data warehouse is designed to analyze ticket sales, customer behavior, movie performance, and cinema operations.

**⭐ NEW**: Now supports advanced analytics (Queries 11-18) with browser tracking and moving averages!

## Schema Type
**Star Schema** - Optimized for analytical queries with denormalized dimension tables surrounding a central fact table.

## Database Structure

### Dimension Tables (10)
1. **DimDate** - Date dimension with fiscal calendar support (2014-2026)
2. **DimTime** - Time dimension with time-of-day classifications
3. **DimMovie** - Movie information (title, genre, rating, language, etc.)
4. **DimCinema** - Cinema locations and facilities (SCD Type 2)
5. **DimHall** - Individual screening halls within cinemas
6. **DimCustomer** - Customer demographics and membership (SCD Type 2)
7. **DimTicketType** - Ticket categories (Adult, Child, Senior, VIP, etc.)
8. **DimSalesChannel** - Sales channels (Box Office, Online, Mobile, etc.)
9. **DimPromotion** - Promotional offers and discounts
10. **DimShowtime** - Scheduled movie showtimes

### Fact Tables (3)
1. **FactTicketSales** - Main transactional fact table (grain: one row per ticket)
   - Measures: revenue, discounts, taxes, concessions, occupancy
   - **NEW**: BrowserType and DeviceType for online transaction analysis
   
2. **FactDailyMoviePerformance** - Aggregated fact table (grain: movie/cinema/day)
   - Pre-aggregated metrics for faster reporting
   
3. **FactMovieSchedule** - Factless fact table for scheduled vs actual analysis
   - Tracks show schedules and occupancy rates

## Files in This Project

| File | Description |
|------|-------------|
| `ASSUMPTIONS.md` | Business and technical assumptions for the design |
| `README.md` | This file - project overview and quick start |
| `SCHEMA_DIAGRAM.md` | Visual representation of the schema |
| `QUICK_START.md` | Fast setup guide for SQL execution |
| **SQL Scripts** | |
| `00_Master_Setup.sql` | Master script execution guide |
| `01_Create_Dimensions.sql` | Creates all dimension tables |
| `02_Create_Fact_Tables.sql` | Creates fact tables with **browser tracking** |
| `03_Populate_Dimensions.sql` | Populates dimension tables with sample data |
| `04_Populate_Facts.sql` | Populates fact tables with sample ticket sales |
| `05_Sample_Queries.sql` | 12 original analytical queries |
| `06_Verify_Setup.sql` | Data verification queries |
| `07_Pivot_Sales_By_Year_Gender.sql` | Pivot table: Sales by year and gender |
| `08_Pivot_Sales_MonthYear_Channel.sql` | Pivot table: Sales by month/channel |
| `09_Analysis_Queries_11_18.sql` | **NEW**: Advanced analytics (Queries 11-18) |
| `CLEAR_DATA.sql` | Clear all data while preserving schema |
| **Python Scripts** | |
| `config.py` | Database configuration |
| `generate_synthetic_data.py` | Generate 1M+ synthetic records with **browser data** |
| `analyze_queries_11_18.py` | **NEW**: Python analysis for Queries 11-18 |
| `requirements.txt` | Python dependencies |
| **Documentation** | |
| `PYTHON_GENERATOR_GUIDE.md` | Python data generator usage guide |
| `REVISION_NOTES.md` | **NEW**: Changes for Queries 11-18 support |
| `EXECUTION_GUIDE_11_18.md` | **NEW**: Complete execution guide for advanced queries |

## Quick Start

### Option 1: SQL Only (Basic Setup)
1. Open SQL Server Management Studio
2. Execute `01_Create_Dimensions.sql`
3. Execute `02_Create_Fact_Tables.sql`
4. Execute `03_Populate_Dimensions.sql` (sample data)
5. Execute `04_Populate_Facts.sql` (sample data)
6. Execute `05_Sample_Queries.sql` (view results)

### Option 2: Python + SQL (Full 1M+ Records) 🔥 RECOMMENDED
1. **Setup Database Schema** (SSMS)
   ```sql
   -- Execute in order:
   01_Create_Dimensions.sql
   02_Create_Fact_Tables.sql
   ```

2. **Install Python Requirements**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Configure Database** (edit `config.py`)
   ```python
   SERVER = "your_server"
   DATABASE = "AlSinamaDW"
   USERNAME = "your_username"  # if SQL Auth
   PASSWORD = "your_password"  # if SQL Auth
   ```

4. **Generate 1M+ Records** (10-20 minutes)
   ```powershell
   python generate_synthetic_data.py
   ```

5. **Run Advanced Analysis**
   ```powershell
   python analyze_queries_11_18.py
   # or execute 09_Analysis_Queries_11_18.sql in SSMS
   ```

## Installation Instructions

### Prerequisites
- Microsoft SQL Server 2016 or later
- Python 3.8+ (for synthetic data generation)
- ODBC Driver 17 for SQL Server
- SQL Server Management Studio (SSMS) or Azure Data Studio
- Sufficient permissions to create databases

### Option 1: Execute Individual Scripts
1. Open SQL Server Management Studio
2. Execute scripts in order:
   ```sql
   -- Step 1: Create dimensions
   :r "01_Create_Dimensions.sql"
   
   -- Step 2: Create fact tables
   :r "02_Create_Fact_Tables.sql"
   
   -- Step 3: Populate dimensions
   :r "03_Populate_Dimensions.sql"
   
   -- Step 4: Populate facts
   :r "04_Populate_Facts.sql"
   
   -- Step 5: Run sample queries
   :r "05_Sample_Queries.sql"
   ```

### Option 2: Execute Master Script
1. Open SQL Server Management Studio
2. Enable SQLCMD Mode: `Query > SQLCMD Mode`
3. Open and execute `00_Master_Setup.sql`
4. This will create and populate the entire data warehouse

## Sample Analytical Queries

The `05_Sample_Queries.sql` file contains 12 ready-to-run analytical queries:

1. **Top 10 Movies by Revenue** - Best performing movies
2. **Revenue by Cinema Location** - Geographic performance analysis
3. **Sales by Day of Week** - Weekday vs weekend patterns
4. **Sales by Time of Day** - Peak hours analysis
5. **Customer Segmentation** - Revenue by membership tier
6. **Promotion Effectiveness** - ROI of promotional campaigns
7. **Genre Performance by Cinema** - Genre preferences by location
8. **Hall Type Performance** - IMAX, 3D, VIP vs Standard
9. **Sales Channel Performance** - Online vs offline channels
10. **Monthly Revenue Trend** - Time series analysis
11. **Occupancy Rate Analysis** - Capacity utilization
12. **Age Group Preferences** - Genre preferences by demographics

## Key Features

### Slowly Changing Dimensions (SCD)
- **Type 1 (Overwrite)**: DimMovie, DimHall, DimTicketType
- **Type 2 (Historical Tracking)**: DimCinema, DimCustomer
  - Tracks historical changes with EffectiveStartDate, EffectiveEndDate, IsCurrent

### Business Metrics Supported
- Revenue analysis by multiple dimensions
- Customer lifetime value and segmentation
- Movie and genre performance
- Cinema and hall utilization (occupancy rates)
- Promotion ROI and effectiveness
- Sales channel performance
- Time-based trends and patterns
- Concession sales analysis

### Data Quality Features
- Foreign key constraints for referential integrity
- Check constraints for data validation
- Default values for common fields
- Indexes on frequently queried columns
- Audit columns (InsertedDate, UpdatedDate)

## Sample Data

The populated database includes:
- **Date Dimension**: 2020-2030 (all dates)
- **Time Dimension**: Every minute of the day (1,440 rows)
- **Movies**: 10 sample movies across various genres
- **Cinemas**: 5 locations across Qatar
- **Halls**: 33 screening halls total
- **Customers**: 11 sample customers (including "Unknown")
- **Ticket Sales**: ~2,500 sample transactions

## Business Assumptions

Key assumptions made in this design:

1. **Grain**: One ticket = one fact table row
2. **Currency**: All amounts in QAR (Qatari Riyal)
3. **Tax Rate**: 5% tax applied to all tickets
4. **Service Charges**: 2.00 QAR for online bookings
5. **Membership Tiers**: Regular, Silver, Gold, Platinum
6. **Hall Types**: Standard, 3D, VIP, IMAX
7. **Fiscal Year**: Matches calendar year (simplified)

See [ASSUMPTIONS.md](ASSUMPTIONS.md) for complete list of assumptions.

## Future Enhancements

Potential additions to the schema:
- Employee dimension for staff performance analysis
- Movie cast and crew as separate dimensions
- Reviews and ratings dimension
- Concession items as a separate fact table
- Online booking session analysis
- Marketing campaign tracking
- External data (weather, holidays, events)

## Schema Diagram

```
                           FactTicketSales
                        (Central Fact Table)
                                 |
        +------------------------+------------------------+
        |           |            |            |           |
    DimDate     DimTime     DimMovie    DimCinema    DimHall
        |           |            |            |           |
        +------------------------+------------------------+
                                 |
        +------------------------+------------------------+
        |           |            |            |           |
  DimCustomer  DimTicketType DimSalesChannel DimPromotion DimShowtime
```

## Contact & Support

This is an academic project created for Data Science Tools course at HBKU.

**Author**: [Your Name]  
**Course**: Data Science Tools - 2nd Semester  
**Institution**: Hamad Bin Khalifa University (HBKU)  
**Date**: January 2026

## License

This project is for educational purposes only.
