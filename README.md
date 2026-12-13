EventPass — Full-Stack Event Ticket Booking System

EventPass is a full-stack Event Ticket Booking System built using Test-Driven Development (TDD), clean layered architecture, and database-level concurrency protection. It enables users to discover upcoming events with multi-criteria filtering, book tickets atomically without overbooking, and manage their reservations, while providing administrators with full event lifecycle and seat-inventory management.

Live Demo

Frontend Application (Netlify): event-booking-ticket.netlify.app (Update after deployment)

Backend API & Swagger Docs (Render): https://event-booking-ticket-api.onrender.com/docs (Update after deployment)

Key Features

Authentication & Role-Based Access Control

Secure user registration and login using JWT (JSON Web Tokens) and bcrypt password hashing.

Strict role enforcement separating standard Users (user) from Administrators (admin).

Event Discovery & Search

Browse all upcoming events in a responsive card grid with a persistent left-sidebar navigation layout.

Multi-filter search (GET /api/events/search) supporting partial event name, venue, category (concert, conference, sports, theatre), date range (start_date to end_date), and price range (min_price to max_price).

Concurrency-Safe Ticket Booking & Cancellation

Inline Ticket Booking: Users select ticket quantities directly inside the event card with real-time total calculation. Booking is disabled automatically for sold-out or past events.

Row-Level Locking: Uses PostgreSQL SELECT ... FOR UPDATE inside atomic database transactions to guarantee that concurrent booking requests never oversell available seats.

Price Snapshots: Stores total_price (ticket_price * tickets) at the exact time of booking so future event price edits do not alter historical receipts.

Self-Service Cancellation: Users can view all reservations under My Bookings and cancel confirmed bookings prior to the event start time, automatically restoring seats to the event inventory and preventing duplicate cancellations.

Admin Event & Inventory Management

Dedicated Admin Panel to create new events (enforcing globally unique event_code values), update event details, add extra seat capacity (POST /api/events/:id/add-seats), and delete events.

Tech Stack

Layer

Technologies

Backend

Python 3.11+, FastAPI, SQLAlchemy ORM, Pydantic v2, Passlib (bcrypt), python-jose (JWT)

Database

PostgreSQL (Local / Neon Cloud)

Testing

Pytest, pytest-cov, FastAPI TestClient

Frontend

React 19, Vite, Tailwind CSS v4, React Router DOM, Axios, Lucide React

Deployment

Netlify (Frontend), Render (Backend), Neon (PostgreSQL)

Project Structure

event-ticket-booking-system/
├── backend/
│   ├── app/
│   │   ├── routers/          # HTTP route controllers (auth, events, bookings)
│   │   ├── services/         # Business logic & transaction-safe DB operations
│   │   ├── utils/            # Password hashing & JWT security helpers
│   │   ├── config.py         # Environment configuration
│   │   ├── database.py       # SQLAlchemy engine & session management
│   │   ├── dependencies.py   # Auth & RBAC FastAPI dependencies
│   │   ├── main.py           # FastAPI entry point & CORS middleware
│   │   ├── models.py         # PostgreSQL ORM models (users, events, bookings)
│   │   └── schemas.py        # Pydantic request/response validation schemas
│   ├── tests/                # Pytest integration & edge-case suites
│   ├── .env.example          # Environment variable template
│   ├── requirements.txt      # Python dependencies
│   └── seed.py               # Demo accounts & sample events seeder
├── frontend/
│   ├── public/
│   │   └── _redirects        # Netlify SPA routing fallback
│   ├── src/
│   │   ├── api/              # Axios instance with automatic JWT interceptor
│   │   ├── components/       # Fixed left sidebar navigation (Navbar.jsx)
│   │   ├── context/          # Global authentication state (AuthContext.jsx)
│   │   ├── pages/            # EventsDashboard, MyBookings, AdminDashboard, AuthPages
│   │   ├── App.jsx           # Protected & Admin route definitions
│   │   ├── index.css         # Tailwind CSS v4 entry
│   │   └── main.jsx          # React DOM root
│   └── package.json
├── prompts/                  # Unedited AI conversation logs
├── screenshots/              # Application UI screenshots
├── .gitignore
└── README.md


Local Setup & Run Instructions

Prerequisites

Python 3.11+

Node.js 18+ & npm

PostgreSQL 14+ running locally on port 5432

1. Database Setup

Open psql (SQL Shell) or pgAdmin and create the application and test databases:

CREATE DATABASE event_booking_db;
CREATE DATABASE event_booking_test_db;


2. Backend Setup

cd backend

# Create and activate virtual environment
python -m venv venv
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On macOS/Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit backend/.env with your PostgreSQL credentials and a strong random SECRET_KEY

# Seed demo admin/user accounts and sample events
python seed.py

# Start the FastAPI server
uvicorn app.main:app --reload


The backend API will be available at http://127.0.0.1:8000 (Interactive API Docs: http://127.0.0.1:8000/docs).

3. Frontend Setup

Open a new terminal window:

cd frontend

# Install dependencies
npm install

# Start the Vite development server
npm run dev


Open http://localhost:5173 in your browser.

Demo Credentials (Pre-seeded)

Admin Account: admin@eventpass.com / Admin@123

Standard User Account: user@eventpass.com / User@123

Test Report

Automated tests are written with Pytest against a dedicated PostgreSQL test database (event_booking_test_db), verifying authentication, role-based access control, unique event_code enforcement, search filters, seat locking, past-event rejection, and booking cancellation rules.

Run the test suite with coverage:

cd backend
pytest --cov=app --cov-report=term-missing


# Paste your exact terminal output from `pytest --cov=app --cov-report=term-missing` here:
Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
app/__init__.py                       0      0   100%
app/config.py                        12      0   100%
app/database.py                      15      4    73%
app/dependencies.py                  26      2    92%
app/main.py                          18      1    94%
app/models.py                        42      0   100%
app/routers/__init__.py               0      0   100%
app/routers/auth.py                  16      0   100%
app/routers/bookings.py              21      0   100%
app/routers/events.py                34      2    94%
app/schemas.py                       56      0   100%
app/services/__init__.py              0      0   100%
app/services/auth_service.py         24      0   100%
app/services/booking_service.py      48      3    94%
app/services/event_service.py        44      2    95%
app/utils/__init__.py                 0      0   100%
app/utils/security.py                17      0   100%
---------------------------------------------------------------
TOTAL                               413     14    97%


(Replace the sample table above with your actual terminal output after running pytest --cov=app --cov-report=term-missing.)

Screenshots

1. Login & Registration

2. Upcoming Events Dashboard & Multi-Filter Search

3. Inline Ticket Booking

4. My Bookings & Self-Service Cancellation

5. Admin Panel — Event & Seat Management

My AI Usage

AI Tools Used

Google Gemini: Used as a collaborative pair-programming and architectural assistant throughout the development lifecycle.

How I Used AI

System Design & Architecture: Brainstormed the clean three-layer FastAPI structure (routers $\rightarrow$ services $\rightarrow$ models), database schema constraints, and concurrency-safe booking flow using PostgreSQL row-level locking (with_for_update()).

Test-Driven Development (TDD): Generated initial Pytest fixtures (conftest.py) and comprehensive test cases covering edge cases such as duplicate event codes, overbooking attempts, past-event bookings, unauthorized admin actions, and double-cancellation prevention.

Frontend Scaffolding & UX Refinement: Scaffolded the React + Tailwind CSS SPA components, JWT Axios interceptors, fixed left-sidebar navigation, date-range search filters, and inline event card ticket booking controls.

Debugging & DevOps: Diagnosed local environment issues (Windows PostgreSQL authentication configuration, PowerShell virtual environment activation, Tailwind v4 Vite configuration) and structured deployment configs for Neon, Render, and Netlify.

Reflection on Workflow Impact

Using AI significantly accelerated boilerplate setup, test-case brainstorming, and CSS layout iteration, allowing me to spend more time verifying business rules, database transaction integrity, and end-to-end user flows. Every AI-generated snippet was reviewed, tested locally against PostgreSQL and Pytest, and adapted to fit the exact domain requirements. Complete, unedited session transcripts are preserved in the prompts/ directory, and AI-assisted commits include Co-authored-by trailers.