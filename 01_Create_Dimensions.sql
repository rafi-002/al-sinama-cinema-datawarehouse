-- =============================================
-- Al Sinama Cinema Data Warehouse
-- ROLAP Schema - Dimension Tables
-- =============================================

USE master;
GO

-- Database should be created by 00_Create_New_Database.sql first
USE AlSinamaDW_v2;
GO

-- =============================================
-- 1. Date Dimension (Conformed Dimension)
-- =============================================
IF OBJECT_ID('dbo.DimDate', 'U') IS NOT NULL 
    DROP TABLE dbo.DimDate;
GO

CREATE TABLE dbo.DimDate (
    DateKey INT PRIMARY KEY,                    -- Surrogate Key (YYYYMMDD format)
    FullDate DATE NOT NULL,                     -- Actual Date
    DayOfWeek TINYINT NOT NULL,                 -- 1-7 (Monday-Sunday)
    DayName VARCHAR(10) NOT NULL,               -- Monday, Tuesday, etc.
    DayOfMonth TINYINT NOT NULL,                -- 1-31
    DayOfYear SMALLINT NOT NULL,                -- 1-366
    WeekOfYear TINYINT NOT NULL,                -- 1-53
    MonthNumber TINYINT NOT NULL,               -- 1-12
    MonthName VARCHAR(10) NOT NULL,             -- January, February, etc.
    MonthAbbr CHAR(3) NOT NULL,                 -- Jan, Feb, etc.
    Quarter TINYINT NOT NULL,                   -- 1-4
    QuarterName VARCHAR(2) NOT NULL,            -- Q1, Q2, Q3, Q4
    Year SMALLINT NOT NULL,                     -- 2020, 2021, etc.
    IsWeekend BIT NOT NULL,                     -- 1 = Weekend, 0 = Weekday
    IsHoliday BIT NOT NULL,                     -- 1 = Holiday, 0 = Regular day
    HolidayName VARCHAR(50) NULL,               -- Name of holiday if applicable
    FiscalYear SMALLINT NOT NULL,               -- Fiscal year
    FiscalQuarter TINYINT NOT NULL,             -- Fiscal quarter
    FiscalMonth TINYINT NOT NULL                -- Fiscal month
);
GO

-- =============================================
-- 2. Time Dimension
-- =============================================
IF OBJECT_ID('dbo.DimTime', 'U') IS NOT NULL 
    DROP TABLE dbo.DimTime;
GO

CREATE TABLE dbo.DimTime (
    TimeKey INT PRIMARY KEY,                    -- Surrogate Key (HHMMSS format)
    FullTime TIME NOT NULL,                     -- Actual Time
    Hour TINYINT NOT NULL,                      -- 0-23
    Minute TINYINT NOT NULL,                    -- 0-59
    Second TINYINT NOT NULL,                    -- 0-59
    Hour12 TINYINT NOT NULL,                    -- 1-12
    AMPM CHAR(2) NOT NULL,                      -- AM or PM
    TimeOfDay VARCHAR(20) NOT NULL,             -- Morning, Afternoon, Evening, Night
    HourMinute VARCHAR(5) NOT NULL              -- HH:MM format
);
GO

-- =============================================
-- 3. Movie Dimension (SCD Type 1)
-- =============================================
IF OBJECT_ID('dbo.DimMovie', 'U') IS NOT NULL 
    DROP TABLE dbo.DimMovie;
GO

CREATE TABLE dbo.DimMovie (
    MovieKey INT IDENTITY(1,1) PRIMARY KEY,     -- Surrogate Key
    MovieID VARCHAR(20) NOT NULL,               -- Natural Key from source system
    MovieTitle NVARCHAR(200) NOT NULL,
    Genre VARCHAR(50) NOT NULL,                 -- Action, Comedy, Drama, etc.
    SubGenre VARCHAR(50) NULL,
    Rating VARCHAR(10) NOT NULL,                -- G, PG, PG-13, R, etc.
    Language VARCHAR(50) NOT NULL,              -- English, Arabic, Hindi, etc.
    Subtitles VARCHAR(100) NULL,                -- Available subtitle languages
    DurationMinutes SMALLINT NOT NULL,
    ReleaseDate DATE NOT NULL,
    Director NVARCHAR(100) NOT NULL,
    ProductionCompany NVARCHAR(100) NULL,
    Country VARCHAR(50) NOT NULL,               -- Country of origin
    Is3D BIT NOT NULL,                          -- 1 = 3D, 0 = 2D
    IsIMAX BIT NOT NULL,                        -- 1 = IMAX, 0 = Regular
    CastList NVARCHAR(500) NULL,                -- Main cast members
    -- Metadata
    EffectiveDate DATE NOT NULL DEFAULT GETDATE(),
    IsCurrent BIT NOT NULL DEFAULT 1,
    CONSTRAINT UQ_Movie_MovieID UNIQUE (MovieID)
);
GO

-- =============================================
-- 4. Cinema Dimension (SCD Type 2)
-- =============================================
IF OBJECT_ID('dbo.DimCinema', 'U') IS NOT NULL 
    DROP TABLE dbo.DimCinema;
GO

CREATE TABLE dbo.DimCinema (
    CinemaKey INT IDENTITY(1,1) PRIMARY KEY,    -- Surrogate Key
    CinemaID VARCHAR(20) NOT NULL,              -- Natural Key from source system
    CinemaName NVARCHAR(100) NOT NULL,
    City VARCHAR(50) NOT NULL,
    District VARCHAR(50) NULL,
    Address NVARCHAR(200) NULL,
    Country VARCHAR(50) NOT NULL DEFAULT 'Qatar',
    Latitude DECIMAL(10,8) NULL,
    Longitude DECIMAL(11,8) NULL,
    TotalHalls TINYINT NOT NULL,
    TotalSeats SMALLINT NOT NULL,
    HasVIPHalls BIT NOT NULL,
    HasIMAX BIT NOT NULL,
    Has3D BIT NOT NULL,
    ParkingCapacity SMALLINT NULL,
    -- SCD Type 2 fields
    EffectiveStartDate DATE NOT NULL,
    EffectiveEndDate DATE NULL,
    IsCurrent BIT NOT NULL DEFAULT 1
);
GO

CREATE INDEX IDX_Cinema_IsCurrent ON dbo.DimCinema(CinemaID, IsCurrent);
GO

-- =============================================
-- 5. Hall Dimension
-- =============================================
IF OBJECT_ID('dbo.DimHall', 'U') IS NOT NULL 
    DROP TABLE dbo.DimHall;
GO

CREATE TABLE dbo.DimHall (
    HallKey INT IDENTITY(1,1) PRIMARY KEY,      -- Surrogate Key
    HallID VARCHAR(20) NOT NULL,                -- Natural Key from source system
    HallNumber VARCHAR(10) NOT NULL,            -- Hall 1, Hall 2, etc.
    CinemaKey INT NOT NULL,                     -- FK to DimCinema
    HallType VARCHAR(20) NOT NULL,              -- Standard, VIP, IMAX, 3D
    SeatingCapacity SMALLINT NOT NULL,
    [RowCount] TINYINT NOT NULL,
    SeatsPerRow TINYINT NOT NULL,
    HasWheelchairAccess BIT NOT NULL,
    SoundSystem VARCHAR(50) NOT NULL,           -- Dolby Atmos, DTS, etc.
    ScreenSize VARCHAR(20) NOT NULL,            -- Large, Extra Large, IMAX
    -- Metadata
    EffectiveDate DATE NOT NULL DEFAULT GETDATE(),
    IsCurrent BIT NOT NULL DEFAULT 1,
    CONSTRAINT FK_Hall_Cinema FOREIGN KEY (CinemaKey) 
        REFERENCES dbo.DimCinema(CinemaKey)
);
GO

-- =============================================
-- 6. Customer Dimension (SCD Type 2)
-- =============================================
IF OBJECT_ID('dbo.DimCustomer', 'U') IS NOT NULL 
    DROP TABLE dbo.DimCustomer;
GO

CREATE TABLE dbo.DimCustomer (
    CustomerKey INT IDENTITY(1,1) PRIMARY KEY,  -- Surrogate Key
    CustomerID VARCHAR(20) NOT NULL,            -- Natural Key from source system
    FirstName NVARCHAR(50) NULL,
    LastName NVARCHAR(50) NULL,
    Gender CHAR(1) NULL,                        -- M, F, O
    DateOfBirth DATE NULL,
    AgeGroup VARCHAR(20) NULL,                  -- Child, Teen, Adult, Senior
    Email VARCHAR(100) NULL,
    Phone VARCHAR(20) NULL,
    City VARCHAR(50) NULL,
    Country VARCHAR(50) NULL,
    MembershipTier VARCHAR(20) NOT NULL DEFAULT 'Regular', -- Regular, Silver, Gold, Platinum
    MembershipStartDate DATE NULL,
    PreferredLanguage VARCHAR(20) NULL,
    -- SCD Type 2 fields
    EffectiveStartDate DATE NOT NULL,
    EffectiveEndDate DATE NULL,
    IsCurrent BIT NOT NULL DEFAULT 1
);
GO

CREATE INDEX IDX_Customer_IsCurrent ON dbo.DimCustomer(CustomerID, IsCurrent);
GO

-- =============================================
-- 7. Ticket Type Dimension
-- =============================================
IF OBJECT_ID('dbo.DimTicketType', 'U') IS NOT NULL 
    DROP TABLE dbo.DimTicketType;
GO

CREATE TABLE dbo.DimTicketType (
    TicketTypeKey INT IDENTITY(1,1) PRIMARY KEY, -- Surrogate Key
    TicketTypeID VARCHAR(20) NOT NULL,           -- Natural Key
    TicketTypeName VARCHAR(50) NOT NULL,         -- Adult, Child, Senior, Student, VIP
    TicketCategory VARCHAR(30) NOT NULL,         -- Regular, Premium, Discount
    Description NVARCHAR(200) NULL,
    MinAge TINYINT NULL,
    MaxAge TINYINT NULL,
    RequiresID BIT NOT NULL DEFAULT 0,
    IsActive BIT NOT NULL DEFAULT 1,
    CONSTRAINT UQ_TicketType UNIQUE (TicketTypeID)
);
GO

-- =============================================
-- 8. Sales Channel Dimension
-- =============================================
IF OBJECT_ID('dbo.DimSalesChannel', 'U') IS NOT NULL 
    DROP TABLE dbo.DimSalesChannel;
GO

CREATE TABLE dbo.DimSalesChannel (
    SalesChannelKey INT IDENTITY(1,1) PRIMARY KEY, -- Surrogate Key
    SalesChannelID VARCHAR(20) NOT NULL,           -- Natural Key
    ChannelName VARCHAR(50) NOT NULL,              -- Box Office, Website, Mobile App, Third Party
    ChannelType VARCHAR(30) NOT NULL,              -- Online, Offline, Partner
    CommissionRate DECIMAL(5,2) NULL,              -- Commission % for third-party channels
    IsActive BIT NOT NULL DEFAULT 1,
    CONSTRAINT UQ_SalesChannel UNIQUE (SalesChannelID)
);
GO

-- =============================================
-- 9. Promotion Dimension
-- =============================================
IF OBJECT_ID('dbo.DimPromotion', 'U') IS NOT NULL 
    DROP TABLE dbo.DimPromotion;
GO

CREATE TABLE dbo.DimPromotion (
    PromotionKey INT IDENTITY(1,1) PRIMARY KEY,  -- Surrogate Key
    PromotionID VARCHAR(20) NOT NULL,            -- Natural Key
    PromotionName NVARCHAR(100) NOT NULL,
    PromotionType VARCHAR(30) NOT NULL,          -- Percentage, Fixed Amount, BOGO, etc.
    DiscountPercent DECIMAL(5,2) NULL,
    DiscountAmount DECIMAL(10,2) NULL,
    StartDate DATE NOT NULL,
    EndDate DATE NOT NULL,
    ApplicableDays VARCHAR(50) NULL,             -- Weekdays, Weekends, All
    MinTickets TINYINT NULL,
    MaxTickets TINYINT NULL,
    IsActive BIT NOT NULL DEFAULT 1,
    CONSTRAINT UQ_Promotion UNIQUE (PromotionID)
);
GO

-- =============================================
-- 10. Showtime Dimension (Degenerate Dimension in Fact, but useful for reference)
-- =============================================
IF OBJECT_ID('dbo.DimShowtime', 'U') IS NOT NULL 
    DROP TABLE dbo.DimShowtime;
GO

CREATE TABLE dbo.DimShowtime (
    ShowtimeKey INT IDENTITY(1,1) PRIMARY KEY,   -- Surrogate Key
    ShowtimeID VARCHAR(20) NOT NULL,             -- Natural Key
    MovieKey INT NOT NULL,
    HallKey INT NOT NULL,
    ShowDate DATE NOT NULL,
    ShowTime TIME NOT NULL,
    EndTime TIME NOT NULL,
    AvailableSeats SMALLINT NOT NULL,
    BasePrice DECIMAL(10,2) NOT NULL,
    Is3DShow BIT NOT NULL,
    IsIMAXShow BIT NOT NULL,
    ShowStatus VARCHAR(20) NOT NULL,             -- Scheduled, Ongoing, Completed, Cancelled
    CONSTRAINT FK_Showtime_Movie FOREIGN KEY (MovieKey) 
        REFERENCES dbo.DimMovie(MovieKey),
    CONSTRAINT FK_Showtime_Hall FOREIGN KEY (HallKey) 
        REFERENCES dbo.DimHall(HallKey)
);
GO

PRINT 'Dimension tables created successfully!';
GO
