# Al Sinama Cinema - ROLAP Data Warehouse

## Overview
This project contains a complete ROLAP (Relational Online Analytical Processing) schema design for **Al Sinama Cinema**, a fictional cinema operator in Qatar. The data warehouse is designed to analyze ticket sales, customer behavior, movie performance, and cinema operations spanning 2014-2026 with 1,000,000+ ticket sales records.

**⭐ Features**:
- **Star Schema** with 10 dimensions and 3 fact tables
- **Advanced Analytics**: Rankings, browser analytics, and moving averages (Queries 11-18)
- **Big Data**: 1M+ synthetic records spanning 13 years (2014-2026)
- **Browser Tracking**: Online transaction analysis by browser type and device
- **Python Generator**: Automated data population with Faker library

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

### Core Database Scripts
| File | Description |
|------|-------------|
| `00_Create_New_Database.sql` | Creates fresh AlSinamaDW_v2 database |
| `01_Create_Dimensions.sql` | Creates all 10 dimension tables |
| `02_Create_Fact_Tables.sql` | Creates 3 fact tables with browser tracking |
| `Queries_11_18.sql` | **NEW**: 8 advanced analytical queries (rankings, moving averages) |

### Python Data Generation
| File | Description |
|------|-------------|
| `populate_data.py` | Generates 1M+ synthetic records (2014-2026) |
| `config.py` | Database connection configuration |
| `requirements.txt` | Python dependencies (pyodbc, Faker, pandas, etc.) |
| `analyze_queries_11_18.py` | Python+SQL hybrid analysis with Excel export |

### Documentation
| File | Description |
|------|-------------|
| `README.md` | This file - complete project documentation |
| `.gitignore` | Git ignore patterns for Python, logs, IDE files |

## Quick Start

### Prerequisites
- **SQL Server**: 2016+ with Windows Authentication or SQL Auth
- **Python**: 3.8+ with pip
- **ODBC Driver**: ODBC Driver 17 for SQL Server
- **Tools**: SSMS or Azure Data Studio

### Step 1: Create Database Schema
```sql
-- Execute in SQL Server Management Studio in order:
1. 00_Create_New_Database.sql  -- Creates AlSinamaDW_v2
2. 01_Create_Dimensions.sql    -- Creates 10 dimension tables
3. 02_Create_Fact_Tables.sql   -- Creates 3 fact tables
```

### Step 2: Setup Python Environment
```powershell
# Create virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure Database Connection
Edit `config.py`:
```python
SERVER = 'localhost\\SQLEXPRESS01'  # Your SQL Server instance
DATABASE = 'AlSinamaDW_v2'
USE_WINDOWS_AUTH = True  # or False for SQL Auth
```

### Step 4: Generate 1M+ Records (10-20 minutes)
```powershell
python populate_data.py
```

This will generate:
- **4,748 dates** (2014-2026)
- **500 movies** across multiple genres
- **10,000 customers** with demographics
- **20 cinemas** with 100 halls
- **1,000,000+ ticket sales** with browser tracking

### Step 5: Run Analysis Queries

**Option A: SQL Only**
```sql
-- Execute in SSMS:
Queries_11_18.sql  -- 8 advanced queries
```

**Option B: Python + Excel Export**
```powershell
python analyze_queries_11_18.py
# Generates query_results_11_18.xlsx with charts
```

## Installation Instructions

### Method 1: Automated Setup (Recommended)
```powershell
# 1. Clone repository
git clone https://github.com/rafi-002/al-sinama-cinema-datawarehouse.git
cd al-sinama-cinema-datawarehouse

# 2. Create database schema (in SSMS)
# Execute: 00_Create_New_Database.sql
# Execute: 01_Create_Dimensions.sql  
# Execute: 02_Create_Fact_Tables.sql

# 3. Setup Python environment
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 4. Configure connection (edit config.py)
# Set your SQL Server instance name

# 5. Generate data (10-20 minutes)
python populate_data.py

# 6. Run analysis
python analyze_queries_11_18.py
```

### Method 2: Manual SQL Execution
If you prefer SQL-only setup without Python:
1. Execute `00_Create_New_Database.sql` - Creates AlSinamaDW_v2
2. Execute `01_Create_Dimensions.sql` - Creates dimension tables
3. Execute `02_Create_Fact_Tables.sql` - Creates fact tables
4. Manually populate using INSERT statements (see SQL files for structure)
5. Execute `Queries_11_18.sql` - Run analytical queries

### Troubleshooting
**Connection Errors**:
- Verify SQL Server instance name in `config.py`
- Check Windows Authentication is enabled
- Ensure ODBC Driver 17 is installed

**Data Population Errors**:
- Run `sqlcmd` queries to verify table schema
- Check column name mappings match database
- Ensure sufficient disk space (database can grow to 2-3 GB)

**Performance Issues**:
- Add indexes after data population
- Use batch processing (already implemented)
- Consider increasing SQL Server memory allocation

## Advanced Analytical Queries (11-18)

The `Queries_11_18.sql` file contains 8 sophisticated analytical queries:

### Ranking Queries
1. **Cinema Rankings by City** - Top cinemas per city using `RANK()` window function
2. **Movie Rankings by Director** - Director performance for audiences under 40
3. **Browser Rankings by City** - Most popular browsers for online transactions
4. **Top Movies by Gender** - Separate top 10 lists for male and female customers
5. **Top Cinemas by City (2014-2018)** - 5-year performance with `ROW_NUMBER()`

### Moving Average Queries
6. **8-Week Moving Average (2018)** - Weekly sales trends with rolling window
7. **Largest 4-Week Moving Averages** - Peak performance periods identification
8. **City-Level Moving Averages** - Growth patterns by geographic location

### Window Functions Used
- `RANK() OVER (PARTITION BY ...)`
- `ROW_NUMBER() OVER (ORDER BY ...)`
- `AVG() OVER (ROWS BETWEEN n PRECEDING AND CURRENT ROW)`
- `COUNT(DISTINCT ...) with PARTITION BY`

### Browser Analytics
Query 13 leverages the `BrowserType` and `DeviceType` columns in FactTicketSales to analyze online transaction patterns:
- Chrome, Firefox, Safari, Edge, Opera usage distribution
- Desktop vs Mobile vs Tablet device preferences
- Geographic variation in browser adoption

## Technical Architecture

### Star Schema Design
```
                    FactTicketSales (1M+ rows)
                 [Central Fact Table - Grain: One Ticket]
                              |
        +---------------------+---------------------+
        |                     |                     |
    DimDate              DimMovie             DimCinema
    (4,748)              (500)                (20 SCD Type 2)
        |                     |                     |
        +---------------------+---------------------+
                              |
        +---------------------+---------------------+
        |          |          |          |          |
    DimTime    DimHall   DimCustomer DimTicketType DimSalesChannel
    (96)       (100)     (10K SCD)    (6)          (5)
                              |
                         DimPromotion  DimShowtime
                         (6)           (~1,000)
```

### Key Features

**Slowly Changing Dimensions (SCD)**
- **Type 2 (Historical)**: DimCinema, DimCustomer
  - Tracks: EffectiveStartDate, EffectiveEndDate, IsCurrent flag
  - Enables historical analysis of customer/cinema changes

**Browser Tracking**
- FactTicketSales includes:
  - `BrowserType VARCHAR(50)` - Chrome, Firefox, Safari, Edge, Opera
  - `DeviceType VARCHAR(20)` - Desktop, Mobile, Tablet
  - Only populated for online transactions (ChannelType = 'Online')

**Performance Optimizations**
- Clustered indexes on surrogate keys
- Non-clustered indexes on foreign keys and date columns
- Pre-aggregated FactDailyMoviePerformance for faster reporting
- Batch insert processing (5,000 records per batch)

**Data Quality**
- Foreign key constraints for referential integrity
- Check constraints on numeric ranges
- Default values for audit columns
- NOT NULL constraints on critical business keys

## Sample Data Generated

The `populate_data.py` script generates realistic synthetic data:

### Dimensions
- **DimDate**: 4,748 dates (2014-2026) with fiscal calendar attributes
- **DimTime**: 96 time slots (15-minute intervals)
- **DimMovie**: 500 movies across 10+ genres with 3D/IMAX flags
- **DimCinema**: 20 cinema locations across Qatar cities
- **DimHall**: 100 screening halls (Standard, 3D, VIP, IMAX)
- **DimCustomer**: 10,000 customers with demographics and membership tiers
- **DimTicketType**: 6 types (Adult, Child, Senior, Student, VIP, Group)
- **DimSalesChannel**: 5 channels (Box Office, Online, Mobile, Kiosk, Call Center)
- **DimPromotion**: 6 promotional campaigns with date ranges
- **DimShowtime**: ~1,000 scheduled showtimes

### Fact Tables
- **FactTicketSales**: 1,000,000+ transactions
  - Revenue, discounts, taxes, service charges
  - BrowserType (Chrome, Firefox, Safari, Edge, Opera) for online sales
  - DeviceType (Desktop, Mobile, Tablet) for online sales
  - Concession sales
  - Seat assignments

### Data Distribution
- **Date Range**: 2014-2026 (13 years)
- **Ticket Prices**: 20-150 QAR based on type and hall
- **Browser Share**: Chrome 40%, others 15% each (online only)
- **Device Split**: Desktop 40%, Mobile 40%, Tablet 20%
- **Cinema Distribution**: Doha, Al Wakrah, Al Khor, Al Rayyan cities

## Business Assumptions

Key assumptions made in this design:

1. **Grain**: One ticket = one fact table row (no consolidation)
2. **Currency**: All amounts in QAR (Qatari Riyal)
3. **Tax Rate**: 5% tax applied to net price (after discounts)
4. **Service Charges**: 2.00 QAR for online/mobile bookings only
5. **Membership Tiers**: Regular, Silver, Gold, Platinum with benefits
6. **Hall Types**: Standard, 3D, VIP, IMAX with different pricing
7. **Fiscal Year**: Matches calendar year (Jan 1 - Dec 31)
8. **Browser Tracking**: Only captured for online transactions
9. **Date Range**: Historical data from 2014, projected to 2026
10. **SCD Type 2**: Applied to Cinema (location changes) and Customer (membership changes)

### Data Volume Targets
- **Target Fact Records**: 1,000,000+ ticket sales
- **Date Range**: 4,748 days (2014-2026)
- **Customer Base**: 10,000 unique customers
- **Movie Library**: 500 movies across multiple genres
- **Cinema Network**: 20 locations with 100 halls total

## Project Highlights

### Academic Context
- **Course**: Data Science Tools - 2nd Semester
- **Institution**: Hamad Bin Khalifa University (HBKU)
- **Assignment**: ROLAP Schema Design Midterm
- **Date**: February 2026

### Technology Stack
- **Database**: Microsoft SQL Server (AlSinamaDW_v2)
- **Python**: 3.x with pyodbc, Faker, pandas, matplotlib, seaborn, openpyxl
- **Data Volume**: 1,000,000+ synthetic records
- **Time Span**: 13 years (2014-2026)
- **Version Control**: Git/GitHub

### Key Achievements
✅ Complete star schema with 10 dimensions and 3 fact tables  
✅ Advanced window functions (RANK, ROW_NUMBER, moving averages)  
✅ Browser and device tracking for digital analytics  
✅ Automated Python data generator with Faker  
✅ SCD Type 2 implementation for historical tracking  
✅ 8 sophisticated analytical queries answering business questions  
✅ Excel export with data visualization support  

## Repository
**GitHub**: [https://github.com/rafi-002/al-sinama-cinema-datawarehouse](https://github.com/rafi-002/al-sinama-cinema-datawarehouse)

## License
This project is for educational purposes only.

---
*Last Updated: February 2026*
