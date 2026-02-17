"""
Database Configuration
Modify these settings according to your SQL Server setup
"""

# SQL Server Connection Settings
SERVER = 'localhost\SQLEXPRESS01'  # or 'YOUR_SERVER_NAME\\INSTANCE_NAME'
DATABASE = 'AlSinamaDW_v2'  # NEW CLEAN DATABASE

# Authentication Method (choose one):

# Option 1: Windows Authentication (Recommended for local development)
USE_WINDOWS_AUTH = True
USERNAME = None
PASSWORD = None

# Option 2: SQL Server Authentication
# USE_WINDOWS_AUTH = False
# USERNAME = 'your_sql_username'
# PASSWORD = 'your_sql_password'

# Data Generation Parameters
TARGET_TICKET_COUNT = 1_000_000  # Minimum 1 million tickets
START_YEAR = 2014
END_YEAR = 2026

MOVIE_COUNT = 500
CINEMA_COUNT = 20
HALLS_PER_CINEMA = 8
CUSTOMER_COUNT = 50_000
SHOWTIME_COUNT = 10_000

# Performance Settings
BATCH_SIZE = 5000  # Records per batch insert
