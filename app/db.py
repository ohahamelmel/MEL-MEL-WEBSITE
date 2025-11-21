import os
import sqlite3
from typing import Optional
from flask import Flask, g
import bcrypt
import traceback


_db_path: Optional[str] = None


def init_db(app: Flask) -> None:
    global _db_path
    # Allow overriding path via env; default to project root 'hiking.db'
    _db_path = os.getenv("SQLITE_PATH", os.path.join(os.getcwd(), "hiking.db"))

    # Ensure directory exists
    db_dir = os.path.dirname(_db_path)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)

    # Initialize schema and seed if needed
    with sqlite3.connect(_db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        cur = conn.cursor()
        # Create tables
        cur.executescript(
            """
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
            """
        )

        # Seed hikes if empty
        cur.execute("SELECT COUNT(1) FROM hikes;")
        (count,) = cur.fetchone()
        if count == 0:
            cur.executescript(
                """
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
                """
            )
        
        # Create default admin user if not exists
        cur.execute("SELECT COUNT(1) FROM users WHERE role = 'admin';")
        (admin_count,) = cur.fetchone()
        if admin_count == 0:
            # Hash password for admin (password: admin123)
            password_hash = bcrypt.hashpw(b'admin123', bcrypt.gensalt()).decode('utf-8')
            cur.execute(
                "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
                ('admin', 'admin@hikebook.com', password_hash, 'admin')
            )
        
        conn.commit()

    @app.teardown_appcontext
    def close_db(_: Optional[Exception]) -> None:
        conn = g.pop("db_conn", None)
        if conn is not None:
            conn.close()


def get_connection():
    if _db_path is None:
        raise RuntimeError("Database not initialized. Call init_db(app) first.")
    conn = sqlite3.connect(_db_path, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def _authenticate_by_field(field: str, value: str, password: str) -> Optional[dict]:
    """Authenticate a user against a specific field (username/email)."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            f"SELECT id, username, email, password_hash, role, created_at, is_active FROM users WHERE {field} = ? AND is_active = 1",
            (value,),
        )
        user = cur.fetchone()
        if user and verify_password(password, user["password_hash"]):
            user_dict = dict(user)
            user_dict.pop("password_hash", None)
            return user_dict
        return None
    finally:
        conn.close()


def authenticate_user(username: str, password: str) -> Optional[dict]:
    """Authenticate a user via username (legacy helper)."""
    return _authenticate_by_field("username", username, password)


def authenticate_user_by_email(email: str, password: str) -> Optional[dict]:
    """Authenticate a user via email."""
    return _authenticate_by_field("email", email, password)


def create_user(username: str, email: str, password: str, role: str = 'user') -> Optional[dict]:
    """Create a new user account and return user data if successful."""
    conn = None
    try:
        print(f"[DB] create_user called: username={username}, email={email}, role={role}")
        conn = get_connection()
        cur = conn.cursor()
        password_hash = hash_password(password)
        print(f"[DB] Password hashed successfully")
        normalized_email = email.strip().lower()
        
        # Create user
        print(f"[DB] Inserting user into database...")
        cur.execute(
            "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (username, normalized_email, password_hash, role)
        )
        print(f"[DB] User inserted, lastrowid: {cur.lastrowid}")
        
        # Get the new user's ID
        user_id = cur.lastrowid
        
        # Add password to history
        print(f"[DB] Adding password to history for user_id: {user_id}")
        cur.execute(
            "INSERT INTO password_history (user_id, password_hash) VALUES (?, ?)",
            (user_id, password_hash)
        )
        
        # Commit the transaction
        print(f"[DB] Committing transaction...")
        conn.commit()
        print(f"[DB] ✅ Transaction committed successfully!")
        
        # Retrieve the complete user data
        cur.execute("SELECT id, username, email, role, created_at, is_active FROM users WHERE id = ?", (user_id,))
        user = cur.fetchone()
        if user:
            user_dict = dict(user)
            print(f"[DB] ✅ Verified user in database: ID={user_dict['id']}, Username={user_dict['username']}, Email={user_dict['email']}, Role={user_dict['role']}")
            return user_dict
        else:
            print(f"[DB] ❌ WARNING: User not found after commit!")
            return None
    except sqlite3.IntegrityError as e:
        # Username or email already exists
        print(f"[DB] ❌ IntegrityError: {e}")
        return None
    except Exception as e:
        # Log other errors for debugging
        print(f"[DB] ❌ Error creating user: {e}")
        print(traceback.format_exc())
        return None
    finally:
        if conn:
            conn.close()
            print(f"[DB] Connection closed")


def validate_password_strength(password: str) -> tuple[bool, str]:
    """Validate password strength and return (is_valid, error_message)."""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter."
    
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter."
    
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one number."
    
    if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        return False, "Password must contain at least one special character."
    
    return True, ""


def check_password_uniqueness(user_id: int, password: str) -> bool:
    """Check if the password is unique for the user (not used before)."""
    with get_connection() as conn:
        cur = conn.cursor()
        # Check password history for this user
        cur.execute("SELECT password_hash FROM password_history WHERE user_id = ?", (user_id,))
        history = cur.fetchall()
        
        # Check if password matches any in history
        for record in history:
            if verify_password(password, record['password_hash']):
                return False  # Password found in history
        return True  # Password is unique


def add_password_to_history(user_id: int, password_hash: str) -> bool:
    """Add a new password to the user's password history."""
    try:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO password_history (user_id, password_hash)
                VALUES (?, ?)
            """, (user_id, password_hash))
            conn.commit()
            return True
    except Exception:
        return False


def update_user_password(user_id: int, new_password: str) -> bool:
    """Update user password and add to history."""
    try:
        with get_connection() as conn:
            cur = conn.cursor()
            new_password_hash = hash_password(new_password)
            
            # Update user's current password
            cur.execute("""
                UPDATE users SET password_hash = ? WHERE id = ?
            """, (new_password_hash, user_id))
            
            # Add to password history
            cur.execute("""
                INSERT INTO password_history (user_id, password_hash)
                VALUES (?, ?)
            """, (user_id, new_password_hash))
            
            conn.commit()
            return True
    except Exception:
        return False


def get_user_by_id(user_id: int) -> Optional[dict]:
    """Get user by ID with all details."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, username, email, role, created_at, is_active FROM users WHERE id = ?", (user_id,))
        user = cur.fetchone()
        return dict(user) if user else None
    finally:
        conn.close()


def get_all_bookings() -> list:
    """Get all bookings with hike information."""
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT b.*, h.name as hike_name, h.location, h.difficulty
            FROM bookings b
            JOIN hikes h ON b.hike_id = h.id
            ORDER BY b.created_at DESC
        """)
        return [dict(row) for row in cur.fetchall()]


def update_booking_status(booking_id: int, status: str) -> bool:
    """Update booking status to pending or approved."""
    if status not in ['pending', 'approved']:
        return False
    
    try:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE bookings SET status = ? WHERE id = ?", (status, booking_id))
            conn.commit()
            return True
    except Exception:
        return False


def delete_booking(booking_id: int) -> bool:
    """Delete a booking."""
    try:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
            conn.commit()
            return True
    except Exception:
        return False


def add_hike(slug: str, name: str, location: str, difficulty: str, 
             duration_min: int, duration_max: int, price: int, 
             description: str, image_url: str) -> bool:
    """Add a new hike."""
    try:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO hikes (slug, name, location, difficulty, duration_hours_min, 
                                 duration_hours_max, price, description, image_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (slug, name, location, difficulty, duration_min, duration_max, price, description, image_url))
            conn.commit()
            return True
    except sqlite3.IntegrityError:
        return False


def delete_hike(hike_id: int) -> bool:
    """Delete a hike."""
    try:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM hikes WHERE id = ?", (hike_id,))
            conn.commit()
            return True
    except Exception:
        return False


