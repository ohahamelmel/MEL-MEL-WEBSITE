from __future__ import annotations

from flask import Flask, render_template, request, redirect, url_for, session, flash
from .db import (
    get_connection,
    authenticate_user,
    authenticate_user_by_email,
    create_user,
    get_user_by_id,
    get_all_bookings,
    update_booking_status,
    delete_booking,
    add_hike,
    delete_hike,
    validate_password_strength,
    check_password_uniqueness,
    update_user_password,
)

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Add secret key for sessions


@app.context_processor
def inject_global_data():
    user_authenticated = "user_id" in session
    user_role = None
    if user_authenticated:
        user = get_user_by_id(session["user_id"])
        user_role = user["role"] if user else None
    return dict(user_authenticated=user_authenticated, user_role=user_role)


@app.route("/")
def index():
    return render_template("index.html", active_page="index")


@app.route("/hikes")
def hikes():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id, slug, name, location, difficulty, duration_hours_min AS durationMin,
                   duration_hours_max AS durationMax, price, description, image_url
            FROM hikes
            ORDER BY name
            """
        )
        hikes = cur.fetchall()
    return render_template("hikes.html", active_page="hikes", hikes=hikes)


@app.route("/about")
def about():
    return render_template("about.html", active_page="about")


@app.route("/book", methods=["GET", "POST"])
def book():
    # Require login to book
    if "user_id" not in session:
        flash("Please log in to make a booking.", "error")
        return redirect(url_for("login"))

    user = get_user_by_id(session["user_id"])

    message = None
    status = None
    selected_slug = request.args.get("hike")

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, slug, name, price, image_url FROM hikes ORDER BY name"
        )
        all_hikes = cur.fetchall()
    form_data = {
        "hike_slug": request.form.get("hike_slug", selected_slug or ""),
        "name": (request.form.get("name") or (user["username"] if user else "")).strip() if request.method == "POST" else (user["username"] if user else ""),
        "email": (request.form.get("email") or (user["email"] if user else "")).strip().lower() if request.method == "POST" else (user["email"] if user else ""),
        "date": request.form.get("date", ""),
        "guests": request.form.get("guests", "1"),
    }

    selected_slug = form_data["hike_slug"] or selected_slug
    selected_hike = None
    if selected_slug:
        for h in all_hikes:
            if h["slug"] == selected_slug:
                selected_hike = h
                break

    if request.method == "POST":
        hike_slug = form_data["hike_slug"]
        name = form_data["name"].strip()
        email = form_data["email"].strip().lower()
        date = form_data["date"]
        guests = form_data["guests"]

        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, slug, name, price, image_url FROM hikes WHERE slug=?", (hike_slug,))
            selected_hike = cur.fetchone()

        if not all([hike_slug, name, email, date, guests]):
            message = "Please fill in all booking details."
            status = "error"
        elif not selected_hike:
            message = "Error: Please select a valid hike."
            status = "error"
        else:
            try:
                guests_count = int(guests)
                if guests_count < 1:
                    raise ValueError
                total_price = selected_hike["price"] * guests_count

                with get_connection() as conn:
                    cur = conn.cursor()
                    cur.execute(
                        """
                        INSERT INTO bookings (hike_id, customer_name, customer_email, date, guests, total_price)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            selected_hike["id"],
                            name,
                            email,
                            date,
                            guests_count,
                            total_price,
                        ),
                    )
                    conn.commit()

                message = (
                    f"Booking Submitted! You have successfully booked {selected_hike['name']} for {guests} guests on {date}. "
                    f"Total estimated fee: PHP {total_price}. Your booking is pending admin confirmation."
                )
                status = "success"
                selected_slug = None
                form_data.update(
                    {"name": user["username"] if user else "", "email": user["email"] if user else "", "date": "", "guests": "1", "hike_slug": ""}
                )
            except ValueError:
                message = "Error: Invalid number of guests."
                status = "error"

    return render_template(
        "book.html",
        active_page="book",
        hikes=all_hikes,
        message=message,
        status=status,
        selected_slug=selected_slug,
        selected_hike=selected_hike,
        form_data=form_data,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        flash("You are already logged in.", "success")
        return redirect(url_for("profile"))

    message = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()

        if not email or not password:
            message = "Please enter both email and password."
        else:
            user = authenticate_user_by_email(email, password)
            if user:
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                session["user_role"] = user["role"]
                session.permanent = True
                flash(f"Welcome back, {user['username']}!", "success")
                return redirect(url_for("profile"))
            else:
                message = "Invalid email or password."

    return render_template("login.html", active_page="login", message=message)


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        flash("You are already logged in.", "success")
        return redirect(url_for("profile"))

    message = None
    form_data = {
        "username": request.form.get("username", "").strip(),
        "email": request.form.get("email", "").strip().lower(),
    }
    if request.method == "POST":
        username = form_data["username"]
        email = form_data["email"]
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()

        # Debug logging
        print(f"[REGISTER] Attempting to register user: username={username}, email={email}")

        if not all([username, email, password, confirm_password]):
            message = "Please fill in all fields."
            print(f"[REGISTER] Validation failed: Missing fields")
        elif password != confirm_password:
            message = "Passwords do not match."
            print(f"[REGISTER] Validation failed: Passwords don't match")
        else:
            # Validate password strength
            is_valid, error_msg = validate_password_strength(password)
            if not is_valid:
                message = error_msg
                print(f"[REGISTER] Validation failed: {error_msg}")
            else:
                print(f"[REGISTER] Calling create_user...")
                user = create_user(username, email, password)
                print(f"[REGISTER] create_user returned: {user}")
                
                if user:
                    # User created successfully - automatically log them in
                    print(f"[REGISTER] ✅ User created successfully: ID={user['id']}, Username={user['username']}")
                    
                    # Set session variables for auto-login
                    session["user_id"] = user["id"]
                    session["username"] = user["username"]
                    session["user_role"] = user["role"]
                    session.permanent = True
                    
                    print(f"[REGISTER] ✅ User automatically logged in: {user['username']}")
                    flash(f"Account created successfully! Welcome, {user['username']}!", "success")
                    return redirect(url_for("profile"))
                else:
                    message = "Username or email already exists."
                    print(f"[REGISTER] ❌ create_user returned None (likely duplicate or error)")

    return render_template("register.html", active_page="register", message=message, form_data=form_data)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been successfully logged out.", "success")
    return redirect(url_for("index"))


@app.route("/profile")
def profile():
    if "user_id" not in session:
        flash("Please log in to view your profile.", "error")
        return redirect(url_for("login"))

    user = get_user_by_id(session["user_id"])
    if not user:
        flash("User account not found.", "error")
        return redirect(url_for("logout"))

    user_email = user["email"]

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT b.id,
                   h.name AS hike_name,
                   b.date,
                   b.guests,
                   b.total_price,
                   b.status
            FROM bookings b
            JOIN hikes h ON h.id = b.hike_id
            WHERE b.customer_email = ?
            ORDER BY b.date DESC
            """,
            (user_email,),
        )
        user_bookings = cur.fetchall()

    return render_template(
        "profile.html",
        active_page="profile",
        user_email=user_email,
        bookings=user_bookings,
    )


@app.route("/change-password", methods=["GET", "POST"])
def change_password():
    if "user_id" not in session:
        flash("Please log in to change your password.", "error")
        return redirect(url_for("login"))

    message = None
    if request.method == "POST":
        current_password = request.form.get("current_password", "").strip()
        new_password = request.form.get("new_password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()

        if not all([current_password, new_password, confirm_password]):
            message = "Please fill in all fields."
        elif new_password != confirm_password:
            message = "New passwords do not match."
        else:
            # Verify current password
            user = authenticate_user(session.get("username"), current_password)
            if not user:
                message = "Current password is incorrect."
            else:
                # Validate new password strength
                is_valid, error_msg = validate_password_strength(new_password)
                if not is_valid:
                    message = error_msg
                else:
                    # Check if new password is unique
                    if not check_password_uniqueness(session["user_id"], new_password):
                        message = "You cannot reuse a password you've used before. Please choose a different password."
                    else:
                        # Update password
                        if update_user_password(session["user_id"], new_password):
                            flash("Password changed successfully!", "success")
                            return redirect(url_for("profile"))
                        else:
                            message = "Error updating password. Please try again."

    return render_template("change_password.html", active_page="profile", message=message)


# Admin routes
@app.route("/admin")
def admin_dashboard():
    if "user_id" not in session:
        flash("Please log in to access admin panel.", "error")
        return redirect(url_for("login"))
    
    user = get_user_by_id(session["user_id"])
    if not user or user["role"] != "admin":
        flash("Access denied. Admin privileges required.", "error")
        return redirect(url_for("index"))
    
    bookings = get_all_bookings()
    return render_template("admin/dashboard.html", active_page="admin", bookings=bookings)


@app.route("/debug")
def debug_info():
    """Debug route to check session and user info"""
    debug_info = {
        "session": dict(session),
        "user_authenticated": "user_id" in session,
        "user_id": session.get("user_id"),
        "username": session.get("username"),
        "user_role": session.get("user_role")
    }
    
    if "user_id" in session:
        user = get_user_by_id(session["user_id"])
        debug_info["user_from_db"] = user
    
    return f"<pre>{debug_info}</pre>"


@app.route("/admin/hikes")
def admin_hikes():
    if "user_id" not in session:
        flash("Please log in to access admin panel.", "error")
        return redirect(url_for("login"))
    
    user = get_user_by_id(session["user_id"])
    if not user or user["role"] != "admin":
        flash("Access denied. Admin privileges required.", "error")
        return redirect(url_for("index"))
    
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM hikes ORDER BY name")
        hikes = cur.fetchall()
    
    return render_template("admin/hikes.html", active_page="admin", hikes=hikes)


@app.route("/admin/hikes/add", methods=["GET", "POST"])
def admin_add_hike():
    if "user_id" not in session:
        flash("Please log in to access admin panel.", "error")
        return redirect(url_for("login"))
    
    user = get_user_by_id(session["user_id"])
    if not user or user["role"] != "admin":
        flash("Access denied. Admin privileges required.", "error")
        return redirect(url_for("index"))
    
    if request.method == "POST":
        slug = request.form.get("slug")
        name = request.form.get("name")
        location = request.form.get("location")
        difficulty = request.form.get("difficulty")
        duration_min = int(request.form.get("duration_min"))
        duration_max = int(request.form.get("duration_max"))
        price = int(request.form.get("price"))
        description = request.form.get("description")
        image_url = request.form.get("image_url")
        
        if add_hike(slug, name, location, difficulty, duration_min, duration_max, price, description, image_url):
            flash("Hike added successfully!", "success")
            return redirect(url_for("admin_hikes"))
        else:
            flash("Error adding hike. Slug may already exist.", "error")
    
    return render_template("admin/add_hike.html", active_page="admin")


@app.route("/admin/hikes/delete/<int:hike_id>")
def admin_delete_hike(hike_id):
    if "user_id" not in session:
        flash("Please log in to access admin panel.", "error")
        return redirect(url_for("login"))
    
    user = get_user_by_id(session["user_id"])
    if not user or user["role"] != "admin":
        flash("Access denied. Admin privileges required.", "error")
        return redirect(url_for("index"))
    
    if delete_hike(hike_id):
        flash("Hike deleted successfully!", "success")
    else:
        flash("Error deleting hike.", "error")
    
    return redirect(url_for("admin_hikes"))


@app.route("/admin/bookings/update/<int:booking_id>/<status>")
def admin_update_booking_status(booking_id, status):
    if "user_id" not in session:
        flash("Please log in to access admin panel.", "error")
        return redirect(url_for("login"))
    
    user = get_user_by_id(session["user_id"])
    if not user or user["role"] != "admin":
        flash("Access denied. Admin privileges required.", "error")
        return redirect(url_for("index"))
    
    if update_booking_status(booking_id, status):
        flash(f"Booking {status} successfully!", "success")
    else:
        flash("Error updating booking status.", "error")
    
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/bookings/delete/<int:booking_id>")
def admin_delete_booking(booking_id):
    if "user_id" not in session:
        flash("Please log in to access admin panel.", "error")
        return redirect(url_for("login"))
    
    user = get_user_by_id(session["user_id"])
    if not user or user["role"] != "admin":
        flash("Access denied. Admin privileges required.", "error")
        return redirect(url_for("index"))
    
    if delete_booking(booking_id):
        flash("Booking deleted successfully!", "success")
    else:
        flash("Error deleting booking.", "error")
    
    return redirect(url_for("admin_dashboard"))


