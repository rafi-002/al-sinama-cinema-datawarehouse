-- =============================================
-- Al Sinama Cinema Data Warehouse
-- ROLAP Schema - Fact Tables
-- =============================================

USE AlSinamaDW_v2;
GO

-- =============================================
-- Fact Table: Ticket Sales (Main Fact Table)
-- Grain: One row per ticket sold
-- =============================================
IF OBJECT_ID('dbo.FactTicketSales', 'U') IS NOT NULL 
    DROP TABLE dbo.FactTicketSales;
GO

CREATE TABLE dbo.FactTicketSales (
    -- Surrogate Key for Fact Table
    TicketSalesKey BIGINT IDENTITY(1,1) PRIMARY KEY,
    
    -- Foreign Keys to Dimensions
    DateKey INT NOT NULL,                       -- FK to DimDate
    TimeKey INT NOT NULL,                       -- FK to DimTime
    MovieKey INT NOT NULL,                      -- FK to DimMovie
    CinemaKey INT NOT NULL,                     -- FK to DimCinema
    HallKey INT NOT NULL,                       -- FK to DimHall
    CustomerKey INT NOT NULL,                   -- FK to DimCustomer
    TicketTypeKey INT NOT NULL,                 -- FK to DimTicketType
    SalesChannelKey INT NOT NULL,               -- FK to DimSalesChannel
    PromotionKey INT NULL,                      -- FK to DimPromotion (nullable)
    ShowtimeKey INT NOT NULL,                   -- FK to DimShowtime
    
    -- Degenerate Dimensions (Transaction details stored in fact)
    TicketNumber VARCHAR(50) NOT NULL,          -- Unique ticket identifier
    TransactionID VARCHAR(50) NOT NULL,         -- Transaction identifier (multiple tickets per transaction)
    SeatNumber VARCHAR(10) NOT NULL,            -- Seat identifier (e.g., A15, B20)
    RowNumber VARCHAR(5) NOT NULL,              -- Row identifier
    BrowserType VARCHAR(50) NULL,               -- Browser used for online transactions (Chrome, Firefox, Safari, Edge, etc.)
    DeviceType VARCHAR(20) NULL,                -- Device type (Desktop, Mobile, Tablet)
    
    -- Additive Measures (can be summed)
    BasePrice DECIMAL(10,2) NOT NULL,           -- Original ticket price
    DiscountAmount DECIMAL(10,2) NOT NULL DEFAULT 0, -- Discount applied
    TaxAmount DECIMAL(10,2) NOT NULL DEFAULT 0, -- Tax amount
    ServiceCharge DECIMAL(10,2) NOT NULL DEFAULT 0, -- Service/booking fee
    FinalPrice DECIMAL(10,2) NOT NULL,          -- Final amount paid
    ConcessionAmount DECIMAL(10,2) NOT NULL DEFAULT 0, -- Food & beverage purchased
    TotalAmount DECIMAL(10,2) NOT NULL,         -- Total transaction amount
    
    -- Semi-Additive Measures
    TicketQuantity TINYINT NOT NULL DEFAULT 1,  -- Usually 1, but can be > 1 for grouped bookings
    
    -- Non-Additive Measures / Flags
    IsGroupBooking BIT NOT NULL DEFAULT 0,      -- 1 if part of group booking
    IsRefunded BIT NOT NULL DEFAULT 0,          -- 1 if ticket was refunded
    RefundAmount DECIMAL(10,2) NULL,            -- Amount refunded (if applicable)
    
    -- Audit Columns
    BookingDateTime DATETIME NOT NULL,          -- When ticket was booked
    ShowDateTime DATETIME NOT NULL,             -- When movie show is scheduled
    InsertedDate DATETIME NOT NULL DEFAULT GETDATE(),
    UpdatedDate DATETIME NULL,
    
    -- Foreign Key Constraints
    CONSTRAINT FK_TicketSales_Date FOREIGN KEY (DateKey) 
        REFERENCES dbo.DimDate(DateKey),
    CONSTRAINT FK_TicketSales_Time FOREIGN KEY (TimeKey) 
        REFERENCES dbo.DimTime(TimeKey),
    CONSTRAINT FK_TicketSales_Movie FOREIGN KEY (MovieKey) 
        REFERENCES dbo.DimMovie(MovieKey),
    CONSTRAINT FK_TicketSales_Cinema FOREIGN KEY (CinemaKey) 
        REFERENCES dbo.DimCinema(CinemaKey),
    CONSTRAINT FK_TicketSales_Hall FOREIGN KEY (HallKey) 
        REFERENCES dbo.DimHall(HallKey),
    CONSTRAINT FK_TicketSales_Customer FOREIGN KEY (CustomerKey) 
        REFERENCES dbo.DimCustomer(CustomerKey),
    CONSTRAINT FK_TicketSales_TicketType FOREIGN KEY (TicketTypeKey) 
        REFERENCES dbo.DimTicketType(TicketTypeKey),
    CONSTRAINT FK_TicketSales_SalesChannel FOREIGN KEY (SalesChannelKey) 
        REFERENCES dbo.DimSalesChannel(SalesChannelKey),
    CONSTRAINT FK_TicketSales_Promotion FOREIGN KEY (PromotionKey) 
        REFERENCES dbo.DimPromotion(PromotionKey),
    CONSTRAINT FK_TicketSales_Showtime FOREIGN KEY (ShowtimeKey) 
        REFERENCES dbo.DimShowtime(ShowtimeKey)
);
GO

-- Create Indexes for Query Performance
CREATE INDEX IDX_TicketSales_Date ON dbo.FactTicketSales(DateKey);
CREATE INDEX IDX_TicketSales_Movie ON dbo.FactTicketSales(MovieKey);
CREATE INDEX IDX_TicketSales_Cinema ON dbo.FactTicketSales(CinemaKey);
CREATE INDEX IDX_TicketSales_Customer ON dbo.FactTicketSales(CustomerKey);
CREATE INDEX IDX_TicketSales_TransactionID ON dbo.FactTicketSales(TransactionID);
CREATE INDEX IDX_TicketSales_ShowDateTime ON dbo.FactTicketSales(ShowDateTime);
CREATE INDEX IDX_TicketSales_BookingDateTime ON dbo.FactTicketSales(BookingDateTime);
GO

-- =============================================
-- Aggregate Fact Table: Daily Movie Performance
-- Grain: One row per movie per cinema per day
-- Purpose: Faster queries for daily aggregations
-- =============================================
IF OBJECT_ID('dbo.FactDailyMoviePerformance', 'U') IS NOT NULL 
    DROP TABLE dbo.FactDailyMoviePerformance;
GO

CREATE TABLE dbo.FactDailyMoviePerformance (
    DailyPerformanceKey BIGINT IDENTITY(1,1) PRIMARY KEY,
    
    -- Foreign Keys to Dimensions
    DateKey INT NOT NULL,
    MovieKey INT NOT NULL,
    CinemaKey INT NOT NULL,
    
    -- Aggregated Measures
    TotalTicketsSold INT NOT NULL,
    TotalRevenue DECIMAL(12,2) NOT NULL,
    TotalDiscounts DECIMAL(12,2) NOT NULL,
    TotalRefunds DECIMAL(12,2) NOT NULL,
    TotalConcessions DECIMAL(12,2) NOT NULL,
    TotalShows INT NOT NULL,
    AvgTicketPrice DECIMAL(10,2) NOT NULL,
    AvgOccupancyRate DECIMAL(5,2) NOT NULL,       -- % of seats filled
    
    -- Derived Measures
    PeakShowTime TIME NULL,                        -- Most popular show time
    PeakShowTickets INT NULL,
    
    -- Audit
    ProcessedDate DATETIME NOT NULL DEFAULT GETDATE(),
    
    -- Foreign Key Constraints
    CONSTRAINT FK_DailyPerf_Date FOREIGN KEY (DateKey) 
        REFERENCES dbo.DimDate(DateKey),
    CONSTRAINT FK_DailyPerf_Movie FOREIGN KEY (MovieKey) 
        REFERENCES dbo.DimMovie(MovieKey),
    CONSTRAINT FK_DailyPerf_Cinema FOREIGN KEY (CinemaKey) 
        REFERENCES dbo.DimCinema(CinemaKey)
);
GO

CREATE INDEX IDX_DailyPerf_Date ON dbo.FactDailyMoviePerformance(DateKey);
CREATE INDEX IDX_DailyPerf_Movie ON dbo.FactDailyMoviePerformance(MovieKey);
CREATE INDEX IDX_DailyPerf_Cinema ON dbo.FactDailyMoviePerformance(CinemaKey);
GO

-- =============================================
-- Factless Fact Table: Movie Scheduling
-- Grain: One row per scheduled movie show
-- Purpose: Track what was scheduled vs what sold
-- =============================================
IF OBJECT_ID('dbo.FactMovieSchedule', 'U') IS NOT NULL 
    DROP TABLE dbo.FactMovieSchedule;
GO

CREATE TABLE dbo.FactMovieSchedule (
    ScheduleKey BIGINT IDENTITY(1,1) PRIMARY KEY,
    
    -- Foreign Keys to Dimensions
    DateKey INT NOT NULL,
    TimeKey INT NOT NULL,
    MovieKey INT NOT NULL,
    CinemaKey INT NOT NULL,
    HallKey INT NOT NULL,
    ShowtimeKey INT NOT NULL,
    
    -- Measures
    ScheduledSeats SMALLINT NOT NULL,
    ActualOccupancy SMALLINT NOT NULL DEFAULT 0,
    OccupancyRate AS (CAST(ActualOccupancy AS DECIMAL(5,2)) / NULLIF(ScheduledSeats, 0) * 100),
    
    -- Status
    ShowStatus VARCHAR(20) NOT NULL,               -- Scheduled, Completed, Cancelled
    CancellationReason NVARCHAR(200) NULL,
    
    -- Audit
    CreatedDate DATETIME NOT NULL DEFAULT GETDATE(),
    CompletedDate DATETIME NULL,
    
    -- Foreign Key Constraints
    CONSTRAINT FK_Schedule_Date FOREIGN KEY (DateKey) 
        REFERENCES dbo.DimDate(DateKey),
    CONSTRAINT FK_Schedule_Time FOREIGN KEY (TimeKey) 
        REFERENCES dbo.DimTime(TimeKey),
    CONSTRAINT FK_Schedule_Movie FOREIGN KEY (MovieKey) 
        REFERENCES dbo.DimMovie(MovieKey),
    CONSTRAINT FK_Schedule_Cinema FOREIGN KEY (CinemaKey) 
        REFERENCES dbo.DimCinema(CinemaKey),
    CONSTRAINT FK_Schedule_Hall FOREIGN KEY (HallKey) 
        REFERENCES dbo.DimHall(HallKey),
    CONSTRAINT FK_Schedule_Showtime FOREIGN KEY (ShowtimeKey) 
        REFERENCES dbo.DimShowtime(ShowtimeKey)
);
GO

CREATE INDEX IDX_Schedule_Date ON dbo.FactMovieSchedule(DateKey);
CREATE INDEX IDX_Schedule_Movie ON dbo.FactMovieSchedule(MovieKey);
CREATE INDEX IDX_Schedule_Status ON dbo.FactMovieSchedule(ShowStatus);
GO

PRINT 'Fact tables created successfully!';
GO
