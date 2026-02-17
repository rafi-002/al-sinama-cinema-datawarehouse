-- =============================================
-- Create Fresh Database for Al Sinama Cinema DW
-- Database Name: AlSinamaDW_v2
-- =============================================

USE master;
GO

-- Drop database if it exists (clean start)
IF EXISTS (SELECT name FROM sys.databases WHERE name = 'AlSinamaDW_v2')
BEGIN
    PRINT 'Dropping existing AlSinamaDW_v2 database...';
    
    -- Set to single user mode to force disconnect
    ALTER DATABASE AlSinamaDW_v2 SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    
    DROP DATABASE AlSinamaDW_v2;
    PRINT '✓ Old database dropped.';
END
GO

-- Create new database
PRINT 'Creating new AlSinamaDW_v2 database...';
CREATE DATABASE AlSinamaDW_v2;
GO

PRINT '✓ Database AlSinamaDW_v2 created successfully!';
PRINT '';
PRINT 'Next steps:';
PRINT '1. Execute: 01_Create_Dimensions.sql';
PRINT '2. Execute: 02_Create_Fact_Tables.sql';
PRINT '3. Run: python generate_synthetic_data.py';
PRINT '';
GO

USE AlSinamaDW_v2;
GO

PRINT 'Ready to create tables!';
GO
