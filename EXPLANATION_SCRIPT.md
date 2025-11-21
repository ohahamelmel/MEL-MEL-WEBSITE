# HikeBook Cebu - System Explanation Script

## Introduction (30 seconds)

Welcome to this demonstration of HikeBook Cebu, a comprehensive hiking booking and management system designed for adventure enthusiasts exploring the beautiful mountains of Cebu, Philippines. This web application provides a seamless platform for users to discover, book, and manage hiking adventures, while giving administrators complete control over bookings and hike listings.

---

## System Overview (1 minute)

HikeBook Cebu is a full-stack web application built using Flask, a lightweight Python web framework. The system uses SQLite as its database, providing a robust and efficient data storage solution. The application features a modern, responsive user interface with beautiful imagery showcasing various hiking destinations across Cebu.

The system is designed with two primary user roles: regular users who can browse and book hikes, and administrators who manage the entire system including bookings, hike listings, and user interactions.

---

## Key Features - User Perspective (2 minutes)

### 1. Browse and Discover Hikes
Users can explore a curated list of hiking destinations, each featuring:
- Stunning images of the location
- Detailed descriptions
- Difficulty levels ranging from Easy to Challenging
- Duration estimates in hours
- Pricing information in Philippine Pesos
- Location details

The system currently features nine popular hiking destinations including Osmeña Peak, Sirao Peak, Mount Mago, Casino Peak, and several others, each with unique characteristics and challenges.

### 2. User Registration and Authentication
The system includes a secure registration process with:
- Username and email validation
- Strong password requirements including:
  - Minimum 8 characters
  - At least one uppercase letter
  - At least one lowercase letter
  - At least one number
  - At least one special character
- Password history tracking to prevent password reuse
- Secure password hashing using bcrypt

### 3. Booking System
Once logged in, users can:
- Select from available hikes
- Choose a preferred date
- Specify the number of guests
- View automatically calculated total prices
- Submit booking requests that require admin approval

### 4. Profile Management
Users have access to a personal profile page where they can:
- View all their booking history
- See booking statuses (pending or approved)
- Access booking details including dates, guest counts, and total prices
- Change their password with security validation

---

## Key Features - Admin Perspective (2 minutes)

### 1. Admin Dashboard
Administrators have access to a comprehensive dashboard featuring:
- Real-time booking statistics including:
  - Total number of bookings
  - Pending bookings count
  - Approved bookings count
  - Total revenue calculation

### 2. Booking Management
Admins can:
- View all bookings from all users
- See detailed booking information including customer details, hike information, dates, and pricing
- Approve or reject booking requests
- Delete bookings when necessary
- Filter and manage bookings by status

### 3. Hike Management
Administrators can:
- View all available hikes in the system
- Add new hiking destinations with complete details
- Delete hikes that are no longer available
- Manage hike information including images, descriptions, pricing, and difficulty levels

---

## Technical Architecture (1.5 minutes)

### Backend Technology
- **Flask Framework**: Python-based web framework providing routing, session management, and template rendering
- **SQLite Database**: Lightweight, file-based database perfect for small to medium applications
- **bcrypt**: Industry-standard password hashing library for secure authentication

### Database Structure
The system uses four main tables:

1. **Users Table**: Stores user accounts with roles (user or admin), authentication credentials, and account status
2. **Hikes Table**: Contains all hiking destination information including names, locations, difficulty, duration, pricing, descriptions, and image paths
3. **Bookings Table**: Tracks all booking requests with customer information, hike references, dates, guest counts, pricing, and approval status
4. **Password History Table**: Maintains a history of user passwords to enforce password uniqueness policies

### Security Features
- Session-based authentication with secure session management
- Password hashing using bcrypt with salt
- Role-based access control for admin functions
- Password strength validation
- Password history tracking to prevent reuse
- SQL injection protection through parameterized queries
- Foreign key constraints ensuring data integrity

---

## User Interface and Experience (1 minute)

The application features a clean, modern design with:
- Responsive navigation bar that adapts based on user authentication status
- Hero sections with stunning mountain imagery
- Card-based layouts for displaying hikes and bookings
- Color-coded status indicators for bookings
- Intuitive forms with validation feedback
- Flash messages for user notifications
- Consistent styling across all pages

---

## Workflow Demonstration Points (1 minute)

When demonstrating the system, highlight these key workflows:

1. **New User Journey**: Registration → Login → Browse Hikes → Make Booking → View Profile
2. **Admin Workflow**: Login → View Dashboard → Review Bookings → Approve/Reject → Manage Hikes
3. **Password Management**: User changes password → System validates strength → Checks history → Updates securely

---

## System Capabilities Summary (30 seconds)

HikeBook Cebu successfully provides:
- A user-friendly booking platform for hiking enthusiasts
- Complete administrative control over bookings and content
- Secure authentication and authorization
- Comprehensive data management
- Scalable architecture for future enhancements

The system demonstrates best practices in web development including secure password handling, proper database design, role-based access control, and a clean separation between user and administrative functions.

---

## Conclusion (30 seconds)

This system represents a complete solution for managing hiking bookings in Cebu, combining user convenience with administrative efficiency. The codebase is well-structured, secure, and ready for deployment or further development. Whether you're an adventure seeker looking to explore Cebu's peaks or an administrator managing bookings, HikeBook Cebu provides all the tools needed for a smooth experience.

Thank you for watching this explanation of the HikeBook Cebu system.

---

## Additional Notes for Recording

### Timing Guidelines:
- Total script duration: Approximately 8-10 minutes
- Adjust timing based on actual demonstration pace
- Pause for screen demonstrations and transitions

### Visual Demonstration Points:
1. Show the homepage with hero section
2. Navigate through the hikes listing page
3. Demonstrate user registration process
4. Show booking creation workflow
5. Display user profile with bookings
6. Switch to admin view and show dashboard
7. Demonstrate booking approval process
8. Show hike management interface

### Key Talking Points:
- Emphasize security features (password hashing, validation)
- Highlight the dual-role system (user/admin)
- Mention the comprehensive booking management
- Note the ease of adding new hikes
- Discuss the responsive design

