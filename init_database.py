"""
Script to initialize or reset the database
This ensures all tables are created with the correct schema
"""
import sqlite3
import os
import bcrypt

DB_PATH = 'hiking.db'

def init_database():
    """Initialize the database with all required tables"""
    
    # Connect to database
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    cur = conn.cursor()
    
    print("Creating tables...")
    
    # Create tables
    cur.executescript("""
        -- Drop existing tables if needed (uncomment to reset)
        -- DROP TABLE IF EXISTS password_history;
        -- DROP TABLE IF EXISTS bookings;
        -- DROP TABLE IF EXISTS users;
        -- DROP TABLE IF EXISTS hikes;
        
        CREATE TABLE IF NOT EXISTS hikes (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          slug TEXT NOT NULL UNIQUE,
          name TEXT NOT NULL,
          location TEXT NOT NULL,
          difficulty TEXT NOT NULL,
          duration_hours_min INTEGER NOT NULL,
          duration_hours_max INTEGER NOT NULL,
          price INTEGER NOT NULL,
          description TEXT NOT NULL,
          image_url TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS bookings (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          hike_id INTEGER NOT NULL,
          customer_name TEXT NOT NULL,
          customer_email TEXT NOT NULL,
          date TEXT NOT NULL,
          guests INTEGER NOT NULL,
          total_price INTEGER NOT NULL,
          created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
          status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'approved')),
          FOREIGN KEY (hike_id) REFERENCES hikes(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS users (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username VARCHAR(50) UNIQUE NOT NULL,
          email VARCHAR(100) UNIQUE NOT NULL,
          password_hash VARCHAR(255) NOT NULL,
          role VARCHAR(20) DEFAULT 'user' CHECK (role IN ('user', 'admin')),
          created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
          is_active BOOLEAN DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS password_history (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL,
          password_hash VARCHAR(255) NOT NULL,
          created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
    """)
    
    print("Tables created successfully!")
    
    # Seed hikes if empty
    cur.execute("SELECT COUNT(1) FROM hikes;")
    (count,) = cur.fetchone()
    if count == 0:
        print("Seeding hikes...")
        cur.executescript("""
            INSERT INTO hikes (slug, name, location, difficulty, duration_hours_min, duration_hours_max, price, description, image_url) VALUES
            ('op','Osmeña Peak','Dalaguete','Easy to Moderate',1,3,450,'The highest point in Cebu, offering a stunning 360-degree view of jagged hills and the coastline. Great for sunrise hikes.','/static/images/osmena_peak.jpg'),
            ('sp','Sirao Peak (Mt. Kan-Irag)','Busay, Cebu City','Moderate',3,5,550,'A famous beginner trail known for panoramic views of Metro Cebu and the nearby Sirao Flower Garden.','/static/images/sirao_peak.jpg'),
            ('mm','Mt. Mago','Carmen/Danao','Easy',2,4,600,'A tri-boundary mountain known for its gentle rolling hills and frequent sea of clouds. A perfect, relaxing hike.','/static/images/mt_mago.jpg'),
            ('cp','Casino Peak','Dalaguete','Easy',1,1,400,'A short, steep scramble offering views of the unique "Chocolate Hills"-like formations in Southern Cebu.','/static/images/casino_peak.jpg'),
            ('mn','Mt. Naupa','City of Naga','Easy',1,2,350,'The highest peak in Naga City, popular for easy day-hikes, camping, and excellent sunset watching.','/static/images/mt_naupa.jpg'),
            ('mnl','Mt. Manunggal','Balamban','Challenging',5,7,750,'Historically significant as the crash site of President Ramon Magsaysay''s plane. Features rugged, steep terrain and dense forest trails.','/static/images/mt_manunggal.jpg'),
            ('my','Mt. Babag/RCPI Towers Traverse (Cebu City)','A classic Cebu City training climb, this trek features consistently steep ascents from the jump-off (often via Napo/Guadalupe) to the ridge where the towers stand, rewarding hikers with sweeping Metro Cebu views. make it shorter','/static/images/mt.Babag.jpg'),
            ('kp','Kandungaw Peak','Dalaguete/Badian','Moderate',2,3,500,'An epic ridge hike featuring multiple thrilling viewpoints and breathtaking vistas of the Dalaguete mountain range.','/static/images/kandungaw_peak.jpg'),
            ('ml','Mt. Lanaya','Alegria','Challenging',4,6,650,'A coastal peak in Alegria known for its challenging, rocky ascent and spectacular views of the Tañon Strait. Ideal for experienced hikers.','/static/images/mt_lanaya.jpg');
        """)
        print("Hikes seeded successfully!")
    
    # Create default admin user if not exists
    cur.execute("SELECT COUNT(1) FROM users WHERE role = 'admin';")
    (admin_count,) = cur.fetchone()
    if admin_count == 0:
        print("Creating default admin user...")
        password_hash = bcrypt.hashpw(b'admin123', bcrypt.gensalt()).decode('utf-8')
        cur.execute(
            "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
            ('admin', 'admin@hikebook.com', password_hash, 'admin')
        )
        print("Admin user created! (username: admin, password: admin123)")
    
    conn.commit()
    conn.close()
    
    print("\n✅ Database initialized successfully!")
    print(f"Database file: {os.path.abspath(DB_PATH)}")

if __name__ == '__main__':
    init_database()

