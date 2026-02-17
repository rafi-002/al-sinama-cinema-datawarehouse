"""
Al Sinama Cinema Data Warehouse - Data Population Script
Generates synthetic data from 2014 to 2026 with 1,000,000+ ticket sales
"""

import pyodbc
import random
from datetime import datetime, timedelta
from decimal import Decimal
from faker import Faker
import config

fake = Faker()

def connect_db():
    """Establish database connection"""
    if config.USE_WINDOWS_AUTH:
        conn_str = (
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={config.SERVER};'
            f'DATABASE={config.DATABASE};'
            f'Trusted_Connection=yes;'
        )
    else:
        conn_str = (
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={config.SERVER};'
            f'DATABASE={config.DATABASE};'
            f'UID={config.USERNAME};'
            f'PWD={config.PASSWORD};'
        )
    
    try:
        conn = pyodbc.connect(conn_str)
        print("[OK] Connected to database:", config.DATABASE)
        return conn
    except Exception as e:
        print("[ERROR] Connection failed:", str(e))
        exit(1)

def clear_data(conn):
    """Clear existing data"""
    print("\n" + "="*60)
    print("Clearing existing data...")
    print("="*60)
    
    cursor = conn.cursor()
    
    try:
        cursor.execute("DELETE FROM dbo.FactMovieSchedule")
        cursor.execute("DELETE FROM dbo.FactDailyMoviePerformance")
        cursor.execute("DELETE FROM dbo.FactTicketSales")
        cursor.execute("DELETE FROM dbo.DimShowtime")
        cursor.execute("DELETE FROM dbo.DimPromotion")
        cursor.execute("DELETE FROM dbo.DimSalesChannel")
        cursor.execute("DELETE FROM dbo.DimTicketType")
        cursor.execute("DELETE FROM dbo.DimCustomer")
        cursor.execute("DELETE FROM dbo.DimHall")
        cursor.execute("DELETE FROM dbo.DimCinema")
        cursor.execute("DELETE FROM dbo.DimMovie")
        cursor.execute("DELETE FROM dbo.DimTime")
        cursor.execute("DELETE FROM dbo.DimDate")
        conn.commit()
        print("[OK] All data cleared")
    except Exception as e:
        print("[ERROR] Clear failed:", str(e))
        conn.rollback()

def populate_dim_date(conn):
    """Populate Date dimension 2014-2026"""
    print("\nPopulating DimDate...")
    cursor = conn.cursor()
    
    start_date = datetime(2014, 1, 1)
    end_date = datetime(2026, 12, 31)
    current_date = start_date
    batch = []
    
    while current_date <= end_date:
        date_key = int(current_date.strftime('%Y%m%d'))
        batch.append((
            date_key,
            current_date,
            current_date.weekday() + 1,
            current_date.strftime('%A'),
            current_date.day,
            current_date.timetuple().tm_yday,
            (current_date - datetime(current_date.year, 1, 1)).days // 7 + 1,
            current_date.month,
            current_date.strftime('%B'),
            current_date.strftime('%b'),
            (current_date.month - 1) // 3 + 1,
            f"Q{(current_date.month - 1) // 3 + 1}",
            current_date.year,
            1 if current_date.weekday() >= 5 else 0,
            0,
            None,
            current_date.year,
            (current_date.month - 1) // 3 + 1,
            current_date.month
        ))
        
        if len(batch) >= 1000:
            cursor.executemany("""
                INSERT INTO dbo.DimDate (DateKey, FullDate, DayOfWeek, DayName, DayOfMonth,
                    DayOfYear, WeekOfYear, MonthNumber, MonthName, MonthAbbr, Quarter,
                    QuarterName, Year, IsWeekend, IsHoliday, HolidayName, FiscalYear,
                    FiscalQuarter, FiscalMonth)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, batch)
            conn.commit()
            batch = []
        
        current_date += timedelta(days=1)
    
    if batch:
        cursor.executemany("""
            INSERT INTO dbo.DimDate (DateKey, FullDate, DayOfWeek, DayName, DayOfMonth,
                DayOfYear, WeekOfYear, MonthNumber, MonthName, MonthAbbr, Quarter,
                QuarterName, Year, IsWeekend, IsHoliday, HolidayName, FiscalYear,
                FiscalQuarter, FiscalMonth)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, batch)
        conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.DimDate").fetchone()[0]
    print(f"[OK] DimDate: {count:,} records")

def populate_dim_time(conn):
    """Populate Time dimension"""
    print("\nPopulating DimTime...")
    cursor = conn.cursor()
    
    batch = []
    for hour in range(24):
        for minute in range(0, 60, 15):
            time_key = hour * 100 + minute
            time_val = f"{hour:02d}:{minute:02d}:00"
            hour12 = hour % 12
            if hour12 == 0:
                hour12 = 12
            ampm = 'AM' if hour < 12 else 'PM'
            
            if 6 <= hour < 12:
                period = 'Morning'
            elif 12 <= hour < 18:
                period = 'Afternoon'
            elif 18 <= hour < 22:
                period = 'Evening'
            else:
                period = 'Night'
            
            hour_min = f"{hour:02d}:{minute:02d}"
            batch.append((time_key, time_val, hour, minute, 0, hour12, ampm, period, hour_min))
    
    cursor.executemany("""
        INSERT INTO dbo.DimTime (TimeKey, FullTime, Hour, Minute, Second, Hour12, AMPM, TimeOfDay, HourMinute)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, batch)
    conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.DimTime").fetchone()[0]
    print(f"[OK] DimTime: {count:,} records")

def populate_dim_movie(conn):
    """Populate Movie dimension"""
    print("\nPopulating DimMovie...")
    cursor = conn.cursor()
    
    genres = ['Action', 'Comedy', 'Drama', 'Horror', 'Sci-Fi', 'Romance', 'Thriller', 'Animation']
    ratings = ['G', 'PG', 'PG-13', 'R']
    languages = ['English', 'Arabic', 'Hindi', 'French', 'Spanish']
    directors = [fake.name() for _ in range(50)]
    
    batch = []
    for i in range(500):
        genre = random.choice(genres)
        batch.append((
            f"MV{i+1:04d}",
            fake.catch_phrase()[:50],
            genre,
            genre,
            random.choice(ratings),
            random.choice(languages),
            'English',
            random.randint(80, 180),
            datetime.now(),
            random.choice(directors),
            'Production Co',
            'USA',
            random.choice([0, 0, 1]),
            random.choice([0, 0, 0, 1]),
            'Cast List',
            datetime.now(),
            1
        ))
    
    cursor.executemany("""
        INSERT INTO dbo.DimMovie (MovieID, MovieTitle, Genre, SubGenre, Rating, Language,
            Subtitles, DurationMinutes, ReleaseDate, Director, ProductionCompany, Country,
            Is3D, IsIMAX, CastList, EffectiveDate, IsCurrent)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, batch)
    conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.DimMovie").fetchone()[0]
    print(f"[OK] DimMovie: {count:,} records")

def populate_dim_cinema(conn):
    """Populate Cinema dimension"""
    print("\nPopulating DimCinema...")
    cursor = conn.cursor()
    
    cities = ['Doha', 'Al Rayyan', 'Al Wakrah', 'Al Khor', 'Dukhan']
    
    batch = []
    for i in range(20):
        city = random.choice(cities)
        batch.append((
            f"CIN{i+1:03d}",
            f"Al Sinama {city} {i+1}",
            city,
            'District 1',
            f"{city} Street, Qatar",
            'Qatar',
            25.2854 + random.uniform(-0.5, 0.5),
            51.5310 + random.uniform(-0.5, 0.5),
            random.randint(3, 8),
            random.randint(300, 1000),
            random.choice([0, 1]),
            random.choice([0, 1]),
            1,
            random.randint(50, 200),
            datetime(2010, 1, 1),
            datetime(9999, 12, 31),
            1
        ))
    
    cursor.executemany("""
        INSERT INTO dbo.DimCinema (CinemaID, CinemaName, City, District, Address, Country,
            Latitude, Longitude, TotalHalls, TotalSeats, HasVIPHalls, HasIMAX, Has3D,
            ParkingCapacity, EffectiveStartDate, EffectiveEndDate, IsCurrent)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, batch)
    conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.DimCinema").fetchone()[0]
    print(f"[OK] DimCinema: {count:,} records")

def populate_dim_hall(conn):
    """Populate Hall dimension"""
    print("\nPopulating DimHall...")
    cursor = conn.cursor()
    
    cinemas = cursor.execute("SELECT CinemaKey FROM dbo.DimCinema").fetchall()
    
    batch = []
    for cinema in cinemas:
        cinema_key = cinema[0]
        for hall_num in range(1, 6):
            capacity = random.randint(100, 300)
            rows = random.randint(10, 20)
            batch.append((
                f"HALL{cinema_key}{hall_num}",
                hall_num,
                cinema_key,
                random.choice(['Standard', 'VIP', 'IMAX', '3D']),
                capacity,
                rows,
                capacity // rows,
                1,
                'Dolby Atmos',
                'Large',
                datetime.now(),
                1
            ))
    
    cursor.executemany("""
        INSERT INTO dbo.DimHall (HallID, HallNumber, CinemaKey, HallType, SeatingCapacity,
            [RowCount], SeatsPerRow, HasWheelchairAccess, SoundSystem, ScreenSize,
            EffectiveDate, IsCurrent)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
    """, batch)
    conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.DimHall").fetchone()[0]
    print(f"[OK] DimHall: {count:,} records")

def populate_dim_customer(conn):
    """Populate Customer dimension"""
    print("\nPopulating DimCustomer...")
    cursor = conn.cursor()
    
    batch = []
    for i in range(10000):
        gender = random.choice(['M', 'F'])
        dob = fake.date_of_birth(minimum_age=15, maximum_age=70)
        age = (datetime.now().year - dob.year)
        if age < 18:
            age_group = 'Under 18'
        elif age < 30:
            age_group = '18-29'
        elif age < 50:
            age_group = '30-49'
        else:
            age_group = '50+'
        
        batch.append((
            f"CUST{i+1:06d}",
            fake.first_name_male() if gender == 'M' else fake.first_name_female(),
            fake.last_name(),
            gender,
            dob,
            age_group,
            fake.email(),
            fake.phone_number()[:20],
            random.choice(['Doha', 'Al Rayyan', 'Al Wakrah']),
            'Qatar',
            random.choice(['Bronze', 'Silver', 'Gold', 'Platinum']),
            datetime(2010, 1, 1),
            random.choice(['English', 'Arabic']),
            datetime(2010, 1, 1),
            datetime(9999, 12, 31),
            1
        ))
        
        if len(batch) >= 1000:
            cursor.executemany("""
                INSERT INTO dbo.DimCustomer (CustomerID, FirstName, LastName, Gender,
                    DateOfBirth, AgeGroup, Email, Phone, City, Country, MembershipTier,
                    MembershipStartDate, PreferredLanguage, EffectiveStartDate,
                    EffectiveEndDate, IsCurrent)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, batch)
            conn.commit()
            batch = []
    
    if batch:
        cursor.executemany("""
            INSERT INTO dbo.DimCustomer (CustomerID, FirstName, LastName, Gender,
                DateOfBirth, AgeGroup, Email, Phone, City, Country, MembershipTier,
                MembershipStartDate, PreferredLanguage, EffectiveStartDate,
                EffectiveEndDate, IsCurrent)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, batch)
        conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.DimCustomer").fetchone()[0]
    print(f"[OK] DimCustomer: {count:,} records")

def populate_dim_ticket_type(conn):
    """Populate Ticket Type dimension"""
    print("\nPopulating DimTicketType...")
    cursor = conn.cursor()
    
    types = [
        ('TT001', 'Adult', 'Regular', 'Standard adult ticket', None, None, 0, 1),
        ('TT002', 'Child', 'Discount', 'Child ticket (under 12)', 0, 12, 0, 1),
        ('TT003', 'Senior', 'Discount', 'Senior citizen ticket (60+)', 60, None, 0, 1),
        ('TT004', 'Student', 'Discount', 'Student ticket with ID', None, None, 1, 1),
        ('TT005', 'VIP', 'Premium', 'VIP lounge access', None, None, 0, 1),
        ('TT006', 'Group', 'Discount', 'Group booking (10+)', None, None, 0, 1)
    ]
    
    cursor.executemany("""
        INSERT INTO dbo.DimTicketType (TicketTypeID, TicketTypeName, TicketCategory, 
            Description, MinAge, MaxAge, RequiresID, IsActive)
        VALUES (?,?,?,?,?,?,?,?)
    """, types)
    conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.DimTicketType").fetchone()[0]
    print(f"[OK] DimTicketType: {count:,} records")

def populate_dim_sales_channel(conn):
    """Populate Sales Channel dimension"""
    print("\nPopulating DimSalesChannel...")
    cursor = conn.cursor()
    
    channels = [
        ('SC001', 'Box Office', 'Offline', None, 1),
        ('SC002', 'Online', 'Online', 5.0, 1),
        ('SC003', 'Mobile App', 'Online', 5.0, 1),
        ('SC004', 'Phone', 'Offline', None, 1),
        ('SC005', 'Kiosk', 'Offline', None, 1)
    ]
    
    cursor.executemany("""
        INSERT INTO dbo.DimSalesChannel (SalesChannelID, ChannelName, ChannelType, CommissionRate, IsActive)
        VALUES (?,?,?,?,?)
    """, channels)
    conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.DimSalesChannel").fetchone()[0]
    print(f"[OK] DimSalesChannel: {count:,} records")

def populate_dim_promotion(conn):
    """Populate Promotion dimension"""
    print("\nPopulating DimPromotion...")
    cursor = conn.cursor()
    
    start_date = datetime(2014, 1, 1)
    end_date = datetime(2026, 12, 31)
    
    promos = [
        ('PR001', 'No Promotion', 'None', None, None, start_date, end_date, 'All', None, None, 1),
        ('PR002', 'Early Bird', 'Percentage', 10.0, None, start_date, end_date, 'All', None, None, 1),
        ('PR003', 'Student Special', 'Fixed Amount', None, 10.0, start_date, end_date, 'All', None, None, 1),
        ('PR004', 'Family Pack', 'Percentage', 20.0, None, start_date, end_date, 'All', 4, None, 1),
        ('PR005', 'Weekend Deal', 'Percentage', 15.0, None, start_date, end_date, 'Weekends', None, None, 1),
        ('PR006', 'Senior Discount', 'Fixed Amount', None, 15.0, start_date, end_date, 'All', None, None, 1)
    ]
    
    cursor.executemany("""
        INSERT INTO dbo.DimPromotion (PromotionID, PromotionName, PromotionType, DiscountPercent, 
            DiscountAmount, StartDate, EndDate, ApplicableDays, MinTickets, MaxTickets, IsActive)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
    """, promos)
    conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.DimPromotion").fetchone()[0]
    print(f"[OK] DimPromotion: {count:,} records")

def populate_dim_showtime(conn):
    """Populate Showtime dimension"""
    print("\nPopulating DimShowtime...")
    cursor = conn.cursor()
    
    movies = cursor.execute("SELECT MovieKey FROM dbo.DimMovie").fetchall()
    halls = cursor.execute("SELECT HallKey, SeatingCapacity FROM dbo.DimHall").fetchall()
    dates = cursor.execute("SELECT TOP 100 DateKey FROM dbo.DimDate ORDER BY NEWID()").fetchall()
    
    batch = []
    showtime_id = 1
    
    for date in dates[:50]:
        date_key = date[0]
        date_str = str(date_key)
        show_date = datetime.strptime(date_str, '%Y%m%d').date()
        
        for _ in range(random.randint(10, 20)):
            movie = random.choice(movies)
            hall = random.choice(halls)
            hour = random.randint(10, 22)
            minute = random.choice([0, 15, 30, 45])
            
            show_time = f"{hour:02d}:{minute:02d}:00"
            end_time = f"{(hour + 2) % 24:02d}:{minute:02d}:00"
            
            batch.append((
                f"SHOW{showtime_id:06d}",
                movie[0],
                hall[0],
                show_date,
                show_time,
                end_time,
                hall[1],
                50.0,
                random.choice([0, 0, 1]),
                random.choice([0, 0, 0, 1]),
                'Scheduled'
            ))
            showtime_id += 1
    
    cursor.executemany("""
        INSERT INTO dbo.DimShowtime (ShowtimeID, MovieKey, HallKey, ShowDate, ShowTime,
            EndTime, AvailableSeats, BasePrice, Is3DShow, IsIMAXShow, ShowStatus)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
    """, batch)
    conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.DimShowtime").fetchone()[0]
    print(f"[OK] DimShowtime: {count:,} records")

def populate_fact_ticket_sales(conn):
    """Populate Fact Ticket Sales with 1,000,000+ records"""
    print("\n" + "="*60)
    print("Populating FactTicketSales (1,000,000+ records)")
    print("This will take 10-20 minutes...")
    print("="*60)
    
    cursor = conn.cursor()
    
    # Get reference data
    showtimes = cursor.execute("""
        SELECT s.ShowtimeKey, s.MovieKey, h.HallKey, h.CinemaKey, s.ShowDate, 
               s.ShowTime, s.BasePrice, s.Is3DShow, s.IsIMAXShow
        FROM dbo.DimShowtime s
        JOIN dbo.DimHall h ON s.HallKey = h.HallKey
    """).fetchall()
    
    customers = cursor.execute("SELECT CustomerKey FROM dbo.DimCustomer").fetchall()
    ticket_types = cursor.execute("SELECT TicketTypeKey FROM dbo.DimTicketType").fetchall()
    channels = cursor.execute("SELECT SalesChannelKey, ChannelName FROM dbo.DimSalesChannel").fetchall()
    promotions = cursor.execute("""
        SELECT PromotionKey, DiscountPercent, DiscountAmount 
        FROM dbo.DimPromotion
    """).fetchall()
    time_keys = cursor.execute("SELECT TimeKey FROM dbo.DimTime").fetchall()
    
    print(f"Reference data loaded: {len(showtimes)} showtimes, {len(customers)} customers")
    
    target_tickets = 1000000
    batch_size = 5000
    batch = []
    inserted = 0
    
    browsers = ['Chrome', 'Firefox', 'Safari', 'Edge', 'Opera', 'Chrome']
    devices = ['Desktop', 'Mobile', 'Mobile', 'Tablet', 'Desktop']
    
    for i in range(target_tickets):
        showtime = random.choice(showtimes)
        showtime_key, movie_key, hall_key, cinema_key, show_date, show_time, base_price, is_3d, is_imax = showtime
        
        # Date key
        if isinstance(show_date, str):
            date_key = int(show_date.replace('-', ''))
        else:
            date_key = int(show_date.strftime('%Y%m%d'))
        
        time_key = random.choice(time_keys)[0]
        customer_key = random.choice(customers)[0]
        ticket_type_key = random.choice(ticket_types)[0]
        channel_key, channel_name = random.choice(channels)
        promo_key, discount_pct, discount_amt = random.choice(promotions)
        
        # Pricing
        ticket_price = base_price
        discount = Decimal('0.0')
        if discount_pct:
            discount = ticket_price * (Decimal(str(discount_pct)) / Decimal('100'))
        elif discount_amt:
            discount = Decimal(str(discount_amt))
        
        tax = (ticket_price - discount) * Decimal('0.05')
        service_charge = Decimal('2.0') if channel_name == 'Online' else Decimal('0.0')
        final_price = ticket_price - discount + tax + service_charge
        
        concession = Decimal(str(random.choice([0, 0, 0, 10, 15, 20, 25, 30])))
        total_amount = final_price + concession
        
        # Seat
        row = random.choice('ABCDEFGHIJKLMN')
        seat_num = random.randint(1, 20)
        seat_number = f"{row}{seat_num}"
        
        # Browser data for online
        browser_type = None
        device_type = None
        if channel_name == 'Online':
            browser_type = random.choice(browsers)
            device_type = random.choice(devices)
        
        booking_dt = datetime.now()
        show_dt = datetime.combine(
            datetime.strptime(str(date_key), '%Y%m%d').date(),
            datetime.strptime(str(show_time), '%H:%M:%S').time() if isinstance(show_time, str) else show_time
        )
        
        batch.append((
            date_key, time_key, movie_key, cinema_key, hall_key, customer_key,
            ticket_type_key, channel_key, promo_key, showtime_key,
            f"TKT{i+1:010d}", f"TXN{i+1:010d}",
            seat_number, row, browser_type, device_type,
            ticket_price, discount, tax, service_charge, final_price,
            concession, total_amount, 1, 0, 0, None,
            booking_dt, show_dt
        ))
        
        if len(batch) >= batch_size:
            cursor.executemany("""
                INSERT INTO dbo.FactTicketSales (DateKey, TimeKey, MovieKey, CinemaKey,
                    HallKey, CustomerKey, TicketTypeKey, SalesChannelKey, PromotionKey,
                    ShowtimeKey, TicketNumber, TransactionID, SeatNumber, RowNumber,
                    BrowserType, DeviceType, BasePrice, DiscountAmount, TaxAmount,
                    ServiceCharge, FinalPrice, ConcessionAmount, TotalAmount, TicketQuantity,
                    IsGroupBooking, IsRefunded, RefundAmount, BookingDateTime, ShowDateTime)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, batch)
            conn.commit()
            inserted += len(batch)
            batch = []
            
            if inserted % 50000 == 0:
                progress = (inserted / target_tickets) * 100
                print(f"Progress: {inserted:,} tickets ({progress:.1f}%)")
    
    if batch:
        cursor.executemany("""
            INSERT INTO dbo.FactTicketSales (DateKey, TimeKey, MovieKey, CinemaKey,
                HallKey, CustomerKey, TicketTypeKey, SalesChannelKey, PromotionKey,
                ShowtimeKey, TicketNumber, TransactionID, SeatNumber, RowNumber,
                BrowserType, DeviceType, BasePrice, DiscountAmount, TaxAmount,
                ServiceCharge, FinalPrice, ConcessionAmount, TotalAmount, TicketQuantity,
                IsGroupBooking, IsRefunded, RefundAmount, BookingDateTime, ShowDateTime)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, batch)
        conn.commit()
        inserted += len(batch)
    
    count = cursor.execute("SELECT COUNT(*) FROM dbo.FactTicketSales").fetchone()[0]
    revenue = cursor.execute("SELECT SUM(FinalPrice) FROM dbo.FactTicketSales").fetchone()[0]
    print(f"[OK] FactTicketSales: {count:,} records")
    print(f"[OK] Total Revenue: QAR {revenue:,.2f}")

def main():
    print("="*60)
    print("Al Sinama Cinema Data Warehouse - Data Population")
    print("="*60)
    
    conn = connect_db()
    
    try:
        clear_data(conn)
        
        print("\n" + "="*60)
        print("Populating Dimensions")
        print("="*60)
        
        populate_dim_date(conn)
        populate_dim_time(conn)
        populate_dim_movie(conn)
        populate_dim_cinema(conn)
        populate_dim_hall(conn)
        populate_dim_customer(conn)
        populate_dim_ticket_type(conn)
        populate_dim_sales_channel(conn)
        populate_dim_promotion(conn)
        populate_dim_showtime(conn)
        
        populate_fact_ticket_sales(conn)
        
        print("\n" + "="*60)
        print("DATA POPULATION COMPLETE!")
        print("="*60)
        
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
