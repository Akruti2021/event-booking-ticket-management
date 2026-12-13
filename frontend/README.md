# Event Ticket Booking System

A full-stack Event Ticket Booking System built using Test-Driven Development (TDD), clean layered architecture, PostgreSQL row-level locking for concurrency safety, and a responsive React + Tailwind CSS frontend.

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy, Pydantic v2, PyJWT, Passlib (bcrypt)
- **Database:** PostgreSQL
- **Testing:** Pytest, Pytest-Cov, FastAPI TestClient
- **Frontend:** React 19, Vite, Tailwind CSS, Axios, React Router DOM, Lucide Icons

---

## Local Setup & Run Instructions

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL running locally

### 1. Database Setup
Open PostgreSQL (`psql`) and create the main and test databases:
```sql
CREATE DATABASE event_booking_db;
CREATE DATABASE event_booking_test_db;

Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
app\__init__.py                       0      0   100%
app\config.py                         9      0   100%
app\database.py                       6      0   100%
app\dependencies.py                  28      7    75%   13-17, 28-29, 36
app\main.py                          17      1    94%   31
app\models.py                        40      0   100%
app\routers\__init__.py               0      0   100%
app\routers\auth.py                  12      0   100%
app\routers\bookings.py              13      1    92%   16
app\routers\events.py                31      0   100%
app\schemas.py                       62      0   100%
app\services\__init__.py              0      0   100%
app\services\auth_service.py         20      0   100%
app\services\booking_service.py      48      8    83%   10, 18, 23, 54, 71, 74, 89, 92
app\services\event_service.py        75     15    80%   12, 63, 65, 69, 71, 83, 87-98, 101, 103, 116, 124
app\utils\__init__.py                 0      0   100%
app\utils\security.py                15      0   100%
---------------------------------------------------------------
TOTAL                               376     32    91%




# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.
